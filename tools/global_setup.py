#!/usr/bin/env python3
"""Preview or install one shared agent setup for a user account.

One catalog directory (default ~/.agents) holds the user's instructions file and
locked skill packages. Each host is pointed at it: Claude Code imports the
instructions and gets a symlink per skill, while Codex and Copilot CLI get a
symlinked instructions file and read the catalog's skills directory.

Nothing is written without --apply. The tool records what it creates in a state
file and changes or removes only those entries, and only while they still look
the way it left them. Anything else that occupies a path it needs is reported
as a conflict.
"""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile


HERE = Path(__file__).resolve().parent
BOOTSTRAP = Path("skills/bootstrap-repo/scripts/bootstrap.py")
STARTER = HERE / "global-AGENTS.md"
STATE = ".local/state/engineering-skills/global-setup.json"
LOCK, LEGACY_LOCK = "skills.lock.json", "skill-repo.lock.json"
NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
INSTRUCTION_LINKS, SKILL_LINKS = ("symlink", "import"), ("per-skill", "directory")
DONE = ("ok", "keep", "skip")


def expand(text, home):
    """Resolve a manifest path against the chosen user home without following symlinks."""
    if not isinstance(text, str) or not text:
        raise ValueError(f"Manifest path must be a non-empty string: {text!r}")
    if text == "~" or text.startswith("~/"):
        return home / text[2:]
    path = Path(text)
    if not path.is_absolute():
        raise ValueError(f"Manifest paths must be absolute or start with ~/: {text}")
    return path


def located(path):
    """Where an entry at `path` really lives: its parent resolved, its own name kept."""
    return Path(os.path.realpath(path.parent)) / path.name


def inside(path, folder):
    return path == folder or folder in path.parents


def link_target(path):
    named = Path(os.readlink(path))
    return named if named.is_absolute() else path.parent / named


def links_to(path, target):
    """True when `path` is a symlink naming `target`, lexically or after resolution."""
    if not path.is_symlink():
        return False
    named = link_target(path)
    return os.path.normpath(named) == os.path.normpath(target) or (
        os.path.exists(named) and os.path.exists(target) and os.path.realpath(named) == os.path.realpath(target))


def blocked_parent(path):
    """Return the nearest existing ancestor when it is not a directory, else None."""
    for parent in path.parents:
        if os.path.lexists(parent):
            return None if parent.is_dir() else parent
    return None


def active_import(text, line):
    """True when `line` stands alone outside a fenced code block."""
    fence = None
    for candidate in text.splitlines():
        marker = re.match(r"\s{0,3}(`{3,}|~{3,})", candidate)
        if marker and fence is None:
            fence = marker.group(1)[0]
        elif marker and marker.group(1)[0] == fence:
            fence = None
        elif fence is None and candidate.strip() == line:
            return True
    return False


def package_hashes(folder):
    return {p.relative_to(folder).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(folder.rglob("*")) if p.is_file() or p.is_symlink()}


def read_lock(catalog):
    for name in (LOCK, LEGACY_LOCK):
        path = catalog / name
        if path.is_file():
            return path, json.loads(path.read_text(encoding="utf-8"))
    return None, {"schema_version": 1, "skills": {}}


def load_manifest(path, home):
    """Validate the manifest and return it with every path expanded."""
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict) or raw.get("schema_version") != 1:
        raise ValueError("Unsupported manifest schema")
    catalog = expand(raw.get("catalog"), home)
    instructions = raw.get("instructions")
    if not isinstance(instructions, dict) or not isinstance(instructions.get("path"), str):
        raise ValueError("Manifest instructions.path must be a string")
    relative = Path(instructions["path"])
    if relative.is_absolute() or ".." in relative.parts or not relative.parts:
        raise ValueError("Manifest instructions.path must stay inside the catalog")
    starter = instructions.get("starter")
    if starter is not None and not isinstance(starter, str):
        raise ValueError("Manifest instructions.starter must be a string")
    starter = STARTER if starter is None else (path.resolve().parent / starter)
    skills = raw.get("skills")
    if not isinstance(skills, list) or not all(isinstance(s, str) and NAME.fullmatch(s) for s in skills):
        raise ValueError("Manifest skills must be a list of skill names")
    if not isinstance(raw.get("hosts"), dict):
        raise ValueError("Manifest hosts must be an object")
    if not all(isinstance(step, str) for step in raw.get("manual_steps", [])):
        raise ValueError("Manifest manual_steps must be strings")
    setup = {
        "catalog": catalog, "instructions": catalog / relative, "starter": starter, "skills": list(skills),
        "catalog_skills": catalog / "skills", "manual_steps": raw.get("manual_steps", []),
        "state": home / STATE, "hosts": {},
    }
    text = raw["catalog"].rstrip("/") + "/" + instructions["path"]
    setup["import_line"] = "@" + (text if text.startswith("~/") else str(setup["instructions"]))

    owned = [located(setup["instructions"]), located(catalog / LOCK), located(catalog / LEGACY_LOCK)]
    real_catalog, real_skills = located(catalog), located(setup["catalog_skills"])
    claimed = {}
    for host, spec in raw["hosts"].items():
        link = spec.get("instructions") if isinstance(spec, dict) else None
        if not isinstance(link, dict) or link.get("link") not in INSTRUCTION_LINKS:
            raise ValueError(f"Host {host}: instructions.link must be one of {', '.join(INSTRUCTION_LINKS)}")
        target = expand(link.get("path"), home)
        where = located(target)
        if where in owned or inside(where, real_skills):
            raise ValueError(f"Host {host}: {target} is a catalog file; a host path cannot be the catalog's own file")
        if where in claimed:
            raise ValueError(f"Hosts {claimed[where]} and {host} name the same instructions file: {target}")
        claimed[where] = host
        entry = {"instructions": {"path": target, "link": link["link"]}}
        if "skills" in spec:
            skills_spec = spec["skills"]
            if not isinstance(skills_spec, dict) or skills_spec.get("link") not in SKILL_LINKS:
                raise ValueError(f"Host {host}: skills.link must be one of {', '.join(SKILL_LINKS)}")
            folder = expand(skills_spec.get("path"), home)
            real_folder = located(folder)
            aliases_skills = real_folder == real_skills
            if skills_spec["link"] == "per-skill" and (inside(real_folder, real_catalog) or inside(real_catalog, real_folder)):
                raise ValueError(f"Host {host}: per-skill links cannot live inside the catalog: {folder}")
            if skills_spec["link"] == "directory" and not aliases_skills and inside(real_folder, real_catalog):
                raise ValueError(f"Host {host}: {folder} is inside the catalog but is not its skills directory")
            entry["skills"] = {"path": folder, "link": skills_spec["link"]}
        setup["hosts"][host] = entry
    return setup


def load_state(setup):
    path = setup["state"]
    if not path.is_file():
        return {"schema_version": 1, "entries": [], "skills": []}
    state = json.loads(path.read_text(encoding="utf-8"))
    if state.get("schema_version") != 1:
        raise ValueError(f"Unsupported state file: {path}")
    return state


def save_state(setup, state):
    path = setup["state"]
    if not state["entries"] and not state["skills"]:
        if path.is_file():
            path.unlink()
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    write_bytes(path, (json.dumps(state, indent=2, sort_keys=True) + "\n").encode("utf-8"))


def write_bytes(path, data):
    """Replace a file's content atomically, keeping its permissions when it exists."""
    descriptor, name = tempfile.mkstemp(dir=path.parent, prefix=".global-setup-")
    with os.fdopen(descriptor, "wb") as handle:
        handle.write(data)
    if path.exists():
        os.chmod(name, path.stat().st_mode & 0o777)
    os.replace(name, path)


def create_exclusive(path, data):
    """Create a file that must not exist yet; refuse instead of overwriting one that appeared."""
    try:
        descriptor = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
    except FileExistsError:
        raise ValueError(f"{path} appeared during setup; preview again") from None
    with os.fdopen(descriptor, "wb") as handle:
        handle.write(data)


def bootstrap(source, catalog, skills, apply):
    """Run the locked installer against the catalog; preview against an empty stand-in if it is absent."""
    with tempfile.TemporaryDirectory(prefix="global-setup-") as empty:
        host = catalog if catalog.is_dir() else Path(empty)
        command = [sys.executable, str(source / BOOTSTRAP), "--source", str(source), "--host", os.path.realpath(host)]
        for name in skills:
            command += ["--skill", name]
        result = subprocess.run(command + (["--apply"] if apply else []), capture_output=True, text=True)
        if not result.stdout:
            raise ValueError(result.stderr.strip() or "bootstrap.py produced no report")
        return json.loads(result.stdout)


def registry_of(source):
    return json.loads((source / "skills/bootstrap-repo/references/registry.json").read_text(encoding="utf-8"))


def closure(registry, names):
    seen = []

    def visit(name):
        if name in registry["skills"] and name not in seen:
            for dependency in registry["skills"][name].get("dependencies", []):
                visit(dependency)
            seen.append(name)

    for name in names:
        visit(name)
    return seen


def expected_record(registry, name):
    """The lock metadata bootstrap.py writes for a package, without its file hashes."""
    entry = registry["skills"][name]
    record = {"version": entry["version"], "dependencies": entry.get("dependencies", []),
              "roles": entry.get("roles", []), "use_when": entry.get("use_when", ""), "cues": entry.get("cues", [])}
    if "source" in entry:
        record["upstream"] = dict(registry["sources"][entry["source"]], path=entry["upstream_path"])
    return record


def plan_catalog(setup, source, state):
    catalog, instructions = setup["catalog"], setup["instructions"]
    plan = []
    if os.path.lexists(catalog) and not catalog.is_dir():
        plan.append({"kind": "catalog", "path": str(catalog), "action": "conflict", "detail": "exists and is not a directory"})
    else:
        plan.append({"kind": "catalog", "path": str(catalog), "action": "ok" if catalog.is_dir() else "mkdir"})
    item = {"kind": "instructions", "path": str(instructions)}
    blocker = blocked_parent(instructions)
    if blocker:
        plan.append(dict(item, action="conflict", detail=f"{blocker} is not a directory"))
    elif instructions.is_file():
        plan.append(dict(item, action="keep", detail="yours to edit; this tool never changes it"))
    elif os.path.lexists(instructions):
        plan.append(dict(item, action="conflict", detail="exists and is not a readable regular file"))
    elif not setup["starter"].is_file():
        raise ValueError(f"Starter instructions file is missing: {setup['starter']}")
    else:
        plan.append(dict(item, action="create", starter=str(setup["starter"])))

    registry = registry_of(source)
    wanted = closure(registry, setup["skills"])
    lock_path, lock = read_lock(catalog) if catalog.is_dir() else (None, {"schema_version": 1, "skills": {}})
    installed_after = set()
    if catalog.is_dir() and setup["catalog_skills"].is_dir():
        installed_after = {p.name for p in setup["catalog_skills"].iterdir() if (p / "SKILL.md").is_file()}
    if setup["skills"]:
        report = bootstrap(source, catalog, setup["skills"], apply=False)
        for action in report["actions"]:
            done = action["action"] == "unchanged"
            plan.append({"kind": "skill", "path": str(setup["catalog_skills"] / action["skill"]),
                         "action": "ok" if done else action["action"]})
            installed_after.add(action["skill"])
        for conflict in report["conflicts"]:
            plan.append({"kind": "skill", "path": str(setup["catalog_skills"]), "action": "conflict", "detail": conflict})
        # bootstrap.py reports package bytes; the lock's metadata and name can still be out of date.
        stale = [n for n in wanted if n in lock["skills"] and
                 {k: v for k, v in lock["skills"][n].items() if k != "files"} != expected_record(registry, n)]
        if lock_path and lock_path.name == LEGACY_LOCK:
            plan.append({"kind": "lock", "path": str(catalog / LOCK), "action": "migrate"})
        elif stale:
            plan.append({"kind": "lock", "path": str(catalog / LOCK), "action": "update", "detail": ", ".join(stale)})

    # A package this tool installed earlier and the manifest no longer selects is retired.
    for name in sorted(set(state["skills"]) - set(wanted)):
        folder, record = setup["catalog_skills"] / name, lock["skills"].get(name)
        item = {"kind": "skill", "path": str(folder)}
        dependents = [other for other, entry in lock["skills"].items()
                      if name in entry.get("dependencies", []) and (other in wanted or other not in state["skills"])]
        if record is None or not folder.is_dir():
            plan.append(dict(item, action="forget", detail="already gone from the catalog"))
        elif dependents:
            plan.append(dict(item, action="keep", detail=f"still required by {', '.join(sorted(dependents))}"))
            continue
        elif package_hashes(folder) != record.get("files"):
            plan.append(dict(item, action="conflict", detail="no longer selected, but it has local edits; resolve them first"))
            continue
        else:
            plan.append(dict(item, action="retire"))
        installed_after.discard(name)
    return plan, installed_after


def plan_host(setup, state, host, requested, names):
    spec, items = setup["hosts"][host], []
    link, instructions, line = spec["instructions"], setup["instructions"], setup["import_line"]
    path = link["path"]
    item = {"host": host, "kind": "host-instructions", "path": str(path)}
    if not path.parent.is_dir() and not os.path.lexists(path.parent) and not requested:
        return [dict(item, action="skip", detail=f"{path.parent} does not exist; pass --host {host} to create it")]
    blocker = blocked_parent(path)
    if blocker:
        items.append(dict(item, action="conflict", detail=f"{blocker} is not a directory"))
    elif link["link"] == "symlink":
        if links_to(path, instructions):
            items.append(dict(item, action="ok"))
        elif os.path.lexists(path):
            items.append(dict(item, action="conflict",
                              detail=f"exists and is not a link to {instructions}; move its content there and remove it"))
        else:
            items.append(dict(item, action="link", target=str(instructions)))
    elif path.is_symlink():
        satisfied = path.is_file() and active_import(path.read_text(encoding="utf-8"), line)
        items.append(dict(item, action="ok") if satisfied else dict(
            item, action="conflict", detail=f"is a symlink; add the line {line} to its target yourself"))
    elif not os.path.lexists(path):
        items.append(dict(item, action="create-import", line=line))
    elif not path.is_file():
        items.append(dict(item, action="conflict", detail="exists and is not a regular file"))
    else:
        data = path.read_bytes()
        if active_import(data.decode("utf-8"), line):
            items.append(dict(item, action="ok"))
        else:
            items.append(dict(item, action="add-import", line=line, observed=hashlib.sha256(data).hexdigest()))

    if "skills" not in spec:
        return items
    folder, catalog_skills = spec["skills"]["path"], setup["catalog_skills"]
    item = {"host": host, "kind": "host-skills", "path": str(folder)}
    blocker = blocked_parent(folder / "x")
    if blocker:
        return items + [dict(item, action="conflict", detail=f"{blocker} is not a directory")]
    if spec["skills"]["link"] == "directory":
        if located(folder) == located(catalog_skills) or links_to(folder, catalog_skills):
            items.append(dict(item, action="ok"))
        elif os.path.lexists(folder):
            items.append(dict(item, action="conflict", detail=(
                f"{host} reads skills from here, but it is not the catalog's skills directory ({catalog_skills}); "
                "move its packages into the catalog or use this directory's parent as the catalog")))
        else:
            items.append(dict(item, action="link", target=str(catalog_skills)))
        return items
    for name in sorted(names):
        path, target = folder / name, catalog_skills / name
        item = {"host": host, "kind": "skill-link", "path": str(path)}
        if links_to(path, target):
            items.append(dict(item, action="ok"))
        elif os.path.lexists(path):
            items.append(dict(item, action="conflict",
                              detail=f"exists and is not a link to {target}; rename or remove it, or drop the skill"))
        else:
            items.append(dict(item, action="link", target=str(target)))
    # Only links this tool recorded are cleaned up, and only while they still point where it left them.
    for entry in state["entries"]:
        path = Path(entry["path"])
        if (entry["kind"] == "symlink" and path.parent == folder and path.name not in names
                and path.is_symlink() and os.readlink(path) == entry["target"]):
            items.append({"host": host, "kind": "skill-link", "path": str(path), "action": "unlink-stale",
                          "target": entry["target"]})
    return items


def build_plan(setup, source, state, hosts, requested):
    plan, names = plan_catalog(setup, source, state)
    seen = set()
    for host in hosts:
        for item in plan_host(setup, state, host, host in requested, names):
            # Codex and Copilot CLI can share one skills directory; plan it once.
            if item["kind"] == "host-skills" and item["path"] in seen:
                continue
            seen.add(item["path"])
            plan.append(item)
    return plan


def retire(setup, name):
    """Remove one locked package and its record, restoring the folder if the lock cannot be rewritten."""
    catalog = setup["catalog"]
    lock_path, lock = read_lock(catalog)
    folder = setup["catalog_skills"] / name
    if package_hashes(folder) != lock["skills"][name].get("files"):
        raise ValueError(f"{name} changed during setup; preview again")
    staging = Path(tempfile.mkdtemp(prefix=".global-setup-retire-", dir=catalog))
    folder.rename(staging / name)
    try:
        del lock["skills"][name]
        write_bytes(lock_path, (json.dumps(lock, indent=2, sort_keys=True) + "\n").encode("utf-8"))
    except BaseException:
        (staging / name).rename(folder)
        staging.rmdir()
        raise
    shutil.rmtree(staging)


def apply_plan(plan, setup, source, state):
    """Carry out a conflict-free plan, rechecking each entry before changing it."""
    entries = state["entries"]

    def record(entry):
        entries[:] = [e for e in entries if e["path"] != entry["path"]] + [entry]

    for item in plan:
        if item["kind"] == "catalog" and item["action"] == "mkdir":
            Path(item["path"]).mkdir(parents=True, exist_ok=True)
    for item in plan:
        if item["kind"] == "instructions" and item["action"] == "create":
            Path(item["path"]).parent.mkdir(parents=True, exist_ok=True)
            create_exclusive(Path(item["path"]), Path(item["starter"]).read_bytes())
    if setup["skills"]:
        # Always apply: bootstrap.py also refreshes lock metadata and migrates a legacy lock name.
        report = bootstrap(source, setup["catalog"], setup["skills"], apply=True)
        if not report.get("verified"):
            raise ValueError("bootstrap.py did not verify the catalog: " + "; ".join(report.get("conflicts", [])))
        installed = [a["skill"] for a in report["actions"] if a["action"] == "install"]
        state["skills"] = sorted(set(state["skills"]) | set(installed))
    for item in plan:
        if item["kind"] == "skill" and item["action"] in ("retire", "forget"):
            name = Path(item["path"]).name
            if item["action"] == "retire":
                retire(setup, name)
            state["skills"] = [s for s in state["skills"] if s != name]
    for item in plan:
        path, action = Path(item["path"]), item["action"]
        if not item["kind"].startswith(("host-", "skill-link")) or action in DONE:
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        if action == "link":
            try:
                os.symlink(item["target"], path)
            except FileExistsError:
                raise ValueError(f"{path} appeared during setup; preview again") from None
            record({"path": str(path), "kind": "symlink", "target": item["target"]})
        elif action == "unlink-stale":
            if path.is_symlink() and os.readlink(path) == item["target"]:
                path.unlink()
            entries[:] = [e for e in entries if e["path"] != str(path)]
        elif action == "create-import":
            inserted = item["line"] + "\n"
            create_exclusive(path, inserted.encode("utf-8"))
            record({"path": str(path), "kind": "import", "created": True, "inserted": inserted})
        elif action == "add-import":
            data = path.read_bytes() if path.is_file() and not path.is_symlink() else None
            if data is None or hashlib.sha256(data).hexdigest() != item["observed"]:
                raise ValueError(f"{path} changed during setup; preview again")
            inserted = item["line"] + "\n\n"
            write_bytes(path, inserted.encode("utf-8") + data)
            record({"path": str(path), "kind": "import", "created": False, "inserted": inserted})


def plan_removal(setup, state, hosts):
    """Undo only what the state file records, and only where it is still as this tool left it."""
    roots = [setup["hosts"][h]["instructions"]["path"] for h in hosts]
    roots += [setup["hosts"][h]["skills"]["path"] for h in hosts if "skills" in setup["hosts"][h]]
    plan = []
    for entry in state["entries"]:
        path = Path(entry["path"])
        if not any(path == root or root in path.parents for root in roots):
            continue
        item = {"kind": entry["kind"], "path": str(path)}
        if entry["kind"] == "symlink":
            intact = path.is_symlink() and os.readlink(path) == entry["target"]
            plan.append(dict(item, action="unlink" if intact else "forget", target=entry["target"],
                             **({} if intact else {"detail": "changed since setup; left as it is"})))
        else:
            inserted = entry["inserted"].encode("utf-8")
            data = path.read_bytes() if path.is_file() and not path.is_symlink() else None
            if data is not None and entry["created"] and data == inserted:
                plan.append(dict(item, action="delete-file", inserted=entry["inserted"]))
            elif data is not None and data.startswith(inserted):
                plan.append(dict(item, action="remove-import", inserted=entry["inserted"]))
            else:
                plan.append(dict(item, action="forget", detail="changed since setup; remove the import line yourself"))
    return plan


def apply_removal(plan, state):
    for item in plan:
        path, action = Path(item["path"]), item["action"]
        if action == "unlink" and path.is_symlink() and os.readlink(path) == item["target"]:
            path.unlink()
        elif action in ("delete-file", "remove-import"):
            inserted = item["inserted"].encode("utf-8")
            data = path.read_bytes() if path.is_file() and not path.is_symlink() else b""
            if action == "delete-file" and data == inserted:
                path.unlink()
            elif data.startswith(inserted):
                write_bytes(path, data[len(inserted):])
        state["entries"] = [e for e in state["entries"] if e["path"] != str(path)]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--manifest", type=Path, default=HERE / "global-setup.json", help="setup manifest (JSON)")
    parser.add_argument("--source", type=Path, default=HERE.parent, help="engineering-skills checkout")
    parser.add_argument("--user-home", type=Path, default=Path.home(), help="home directory to set up")
    parser.add_argument("--host", action="append", default=[],
                        help="limit to this host and create its directory if absent; repeat to add more")
    parser.add_argument("--remove", action="store_true", help="plan removal of host links instead of installation")
    parser.add_argument("--apply", action="store_true", help="carry out the previewed plan")
    args = parser.parse_args()
    try:
        if os.name == "nt":
            raise ValueError("Symlinked host wiring is not supported on Windows")
        home, source = args.user_home.expanduser().resolve(), args.source.expanduser().resolve()
        setup = load_manifest(args.manifest, home)
        requested = list(dict.fromkeys(args.host))
        unknown = [h for h in requested if h not in setup["hosts"]]
        if unknown:
            raise ValueError(f"Host not in manifest: {', '.join(unknown)}")
        hosts = requested or list(setup["hosts"])
        state = load_state(setup)
        report = {"mode": ("remove" if args.remove else "install") + ("-apply" if args.apply else "-preview"),
                  "user_home": str(home), "state": str(setup["state"])}
        if args.remove:
            plan = plan_removal(setup, state, hosts)
            if args.apply:
                try:
                    apply_removal(plan, state)
                finally:
                    save_state(setup, state)
                report["verified"] = not plan_removal(setup, state, hosts)
        else:
            plan = build_plan(setup, source, state, hosts, requested)
            report["conflicts"] = [f'{i["path"]}: {i["detail"]}' for i in plan if i["action"] == "conflict"]
            report["manual_steps"] = setup["manual_steps"]
            if report["conflicts"]:
                report["actions"] = plan
                print(json.dumps(report, indent=2))
                return 2
            if args.apply:
                try:
                    apply_plan(plan, setup, source, state)
                finally:
                    save_state(setup, state)
                after = build_plan(setup, source, state, hosts, requested)
                report["verified"] = all(i["action"] in DONE for i in after)
        report["actions"] = plan
        print(json.dumps(report, indent=2))
        return 0 if not args.apply or report["verified"] else 2
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"global-setup: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
