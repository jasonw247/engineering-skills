#!/usr/bin/env python3
"""Preview or install one shared agent setup for a user account.

One catalog directory (default ~/.agents) holds the user's instructions file and
locked skill packages. Each host is pointed at it: Claude Code imports the
instructions and gets a symlink per skill, while Codex and Copilot CLI get a
symlinked instructions file and read the catalog's skills directory.

Nothing is written without --apply. The tool records what it creates in a state
file and changes or removes only those entries, and only while they still look
the way it left them. Anything else that occupies a path it needs is reported
as a conflict. Packages are installed and locked by bootstrap.py; this tool
never removes a package.
"""

import argparse
import contextlib
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile


HERE = Path(__file__).resolve().parent
BOOTSTRAP = Path("skills/bootstrap-repo/scripts/bootstrap.py")
REGISTRY = Path("skills/bootstrap-repo/references/registry.json")
STARTER = HERE / "global-AGENTS.md"
STATE, WRITER = ".local/state/engineering-skills/global-setup.json", "global-setup.lock"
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


def links_to(path, target):
    """True when `path` is a symlink that leads to `target`.

    Compare what the filesystem reaches, because a link through a symlinked directory and `..`
    can spell the right path and open another file. Only a target that does not exist yet is
    compared as text; the check after apply then sees the real file.
    """
    if not path.is_symlink():
        return False
    if os.path.lexists(target):
        return os.path.exists(path) and os.path.exists(target) and os.path.samefile(path, target)
    return os.readlink(path) == str(target)


def blocked_parent(path):
    """Return the nearest existing ancestor when it is not a directory, else None."""
    for parent in path.parents:
        if os.path.lexists(parent):
            return None if parent.is_dir() else parent
    return None


def active_import(text, line):
    """True when `line` stands alone outside fenced and indented code."""
    fence = None
    for candidate in text.splitlines():
        marker = re.match(r" {0,3}(`{3,}|~{3,})", candidate)
        if fence is None and marker:
            fence = marker.group(1)
        elif fence is not None:
            # A fence closes only on the same character, at least as long, with nothing after it.
            closing = re.fullmatch(r" {0,3}(`{3,}|~{3,})\s*", candidate)
            if closing and closing.group(1)[0] == fence[0] and len(closing.group(1)) >= len(fence):
                fence = None
        elif re.fullmatch(r" {0,3}" + re.escape(line) + r"\s*", candidate):
            return True
    return False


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
    if relative.parts[0] == "skills" or str(relative) in (LOCK, LEGACY_LOCK):
        raise ValueError("Manifest instructions.path cannot be the catalog's lock or inside its skills directory")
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
            if skills_spec["link"] == "per-skill" and (inside(real_folder, real_catalog) or inside(real_catalog, real_folder)):
                raise ValueError(f"Host {host}: per-skill links cannot live inside the catalog: {folder}")
            if skills_spec["link"] == "directory" and real_folder != real_skills and inside(real_folder, real_catalog):
                raise ValueError(f"Host {host}: {folder} is inside the catalog but is not its skills directory")
            entry["skills"] = {"path": folder, "link": skills_spec["link"]}
        setup["hosts"][host] = entry
    return setup


# State: what this tool created, and for which hosts.

def state_conflict(setup, holding_lock=False):
    """Why the state file cannot be used, or None. Never follows a symlink at the state path."""
    path = setup["state"]
    blocker = blocked_parent(path)
    if blocker:
        return f"{blocker} is not a directory"
    if os.path.lexists(path) and (path.is_symlink() or not path.is_file()):
        return "exists and is not a regular file; this tool keeps its own record there"
    if not holding_lock and os.path.lexists(path.with_name(WRITER)):
        return f"another setup is running, or one was killed: remove {path.with_name(WRITER)} if none is running"
    return None


def load_state(setup):
    path = setup["state"]
    if not os.path.lexists(path):
        return {"schema_version": 1, "entries": []}
    state = json.loads(path.read_text(encoding="utf-8"))
    if state.get("schema_version") != 1 or not isinstance(state.get("entries"), list):
        raise ValueError(f"Unsupported state file: {path}")
    return state


def save_state(setup, state):
    """Publish the state only when it changed, without replacing anything that appeared meanwhile."""
    path = setup["state"]
    data = (json.dumps(state, indent=2, sort_keys=True) + "\n").encode("utf-8")
    existing = path.read_bytes() if path.is_file() and not path.is_symlink() else None
    if not state["entries"]:
        if existing is not None:
            path.unlink()
        return
    if existing == data:
        return
    if existing is None:
        create_exclusive(path, data)
    else:
        swap_checked(path, lambda current: current == existing, lambda current: data)


@contextlib.contextmanager
def writer_lock(setup):
    """Serialize applying processes for one state file, from reloading it to saving it."""
    marker = setup["state"].with_name(WRITER)
    marker.parent.mkdir(parents=True, exist_ok=True)
    try:
        descriptor = os.open(marker, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        raise ValueError(f"Another setup is running, or one was killed: remove {marker} if none is running") from None
    try:
        os.write(descriptor, str(os.getpid()).encode("ascii"))
        os.close(descriptor)
        yield
    finally:
        with contextlib.suppress(OSError):
            os.unlink(marker)


# Writes that never replace something they did not expect.

def create_exclusive(path, data):
    """Create a file that must not exist yet; refuse instead of overwriting one that appeared."""
    try:
        descriptor = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
    except FileExistsError:
        raise ValueError(f"{path} appeared during setup; preview again") from None
    with os.fdopen(descriptor, "wb") as handle:
        handle.write(data)


def set_aside(path):
    """Atomically take whatever is at `path` so it can be inspected without racing other writers."""
    aside = path.with_name(f".global-setup-aside-{os.getpid()}-{path.name}")
    try:
        os.rename(path, aside)
    except FileNotFoundError:
        return None
    return aside


def put_back(aside, path):
    """Return a set-aside entry, unless something new now occupies its path."""
    if os.path.lexists(path):
        raise ValueError(f"{path} was replaced during setup; its earlier version is kept at {aside}")
    os.rename(aside, path)


def swap_checked(path, expected, rewrite):
    """Rewrite a regular file with `rewrite(current)`, or delete it when `rewrite` is None, only if
    `expected(current)` holds.

    The file is taken aside first, so a version another program saved is never overwritten:
    an unexpected version goes back, and a file that appears meanwhile stays, with the earlier
    one kept beside it.
    """
    aside = set_aside(path)
    if aside is None:
        raise ValueError(f"{path} disappeared during setup; preview again")
    current = aside.read_bytes() if aside.is_file() and not aside.is_symlink() else None
    if current is None or not expected(current):
        put_back(aside, path)
        raise ValueError(f"{path} changed during setup; preview again")
    if rewrite is not None:
        descriptor, temporary = tempfile.mkstemp(dir=path.parent, prefix=".global-setup-")
        try:
            with os.fdopen(descriptor, "wb") as handle:
                handle.write(rewrite(current))
            os.chmod(temporary, aside.stat().st_mode & 0o777)
            try:
                os.link(temporary, path)  # fails, instead of replacing, if a file appeared at the path
            except FileExistsError:
                raise ValueError(f"{path} was replaced during setup; its earlier version is kept at {aside}") from None
        finally:
            os.unlink(temporary)
    os.unlink(aside)


def unlink_checked(path, target):
    """Remove a symlink only if it still names `target`; anything else is put back untouched."""
    aside = set_aside(path)
    if aside is None:
        return
    if aside.is_symlink() and os.readlink(aside) == target:
        os.unlink(aside)
    else:
        put_back(aside, path)


# Planning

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


def expected_record(registry, name):
    """The lock metadata bootstrap.py writes for a package, without its file hashes."""
    entry = registry["skills"][name]
    record = {"version": entry["version"], "dependencies": entry.get("dependencies", []),
              "roles": entry.get("roles", []), "use_when": entry.get("use_when", ""), "cues": entry.get("cues", [])}
    if "source" in entry:
        record["upstream"] = dict(registry["sources"][entry["source"]], path=entry["upstream_path"])
    return record


def plan_catalog(setup, source, holding_lock):
    catalog, instructions, skills_dir = setup["catalog"], setup["instructions"], setup["catalog_skills"]
    plan = []
    problem = state_conflict(setup, holding_lock)
    if problem:
        plan.append({"kind": "state", "path": str(setup["state"]), "action": "conflict", "detail": problem})
    if os.path.lexists(catalog) and not catalog.is_dir():
        plan.append({"kind": "catalog", "path": str(catalog), "action": "conflict", "detail": "exists and is not a directory"})
    else:
        plan.append({"kind": "catalog", "path": str(catalog), "action": "ok" if catalog.is_dir() else "mkdir"})
    if os.path.lexists(skills_dir) and not skills_dir.is_dir():
        plan.append({"kind": "catalog", "path": str(skills_dir), "action": "conflict", "detail": "exists and is not a directory"})
    elif not skills_dir.is_dir():
        plan.append({"kind": "catalog", "path": str(skills_dir), "action": "mkdir"})

    item = {"kind": "instructions", "path": str(instructions)}
    blocker = blocked_parent(instructions)
    if blocker:
        plan.append(dict(item, action="conflict", detail=f"{blocker} is not a directory"))
    elif instructions.is_file() and os.access(instructions, os.R_OK):
        plan.append(dict(item, action="keep", detail="yours to edit; this tool never changes it"))
    elif os.path.lexists(instructions):
        plan.append(dict(item, action="conflict", detail="exists and is not a readable regular file"))
    elif not setup["starter"].is_file():
        raise ValueError(f"Starter instructions file is missing: {setup['starter']}")
    else:
        plan.append(dict(item, action="create", starter=str(setup["starter"])))

    names = {p.name for p in skills_dir.iterdir() if (p / "SKILL.md").is_file()} if skills_dir.is_dir() else set()
    if setup["skills"]:
        report = bootstrap(source, catalog, setup["skills"], apply=False)
        for action in report["actions"]:
            plan.append({"kind": "skill", "path": str(skills_dir / action["skill"]),
                         "action": "ok" if action["action"] == "unchanged" else action["action"]})
            names.add(action["skill"])
        for conflict in report["conflicts"]:
            plan.append({"kind": "skill", "path": str(skills_dir), "action": "conflict", "detail": conflict})
        # bootstrap.py reports package bytes; the lock's metadata and file name can still be out of date.
        registry = json.loads((source / REGISTRY).read_text(encoding="utf-8"))
        legacy = (catalog / LEGACY_LOCK).is_file() and not (catalog / LOCK).is_file()
        lock = json.loads((catalog / (LEGACY_LOCK if legacy else LOCK)).read_text(encoding="utf-8")) if (
            legacy or (catalog / LOCK).is_file()) else {"skills": {}}
        stale = [a["skill"] for a in report["actions"] if a["skill"] in lock.get("skills", {}) and
                 {k: v for k, v in lock["skills"][a["skill"]].items() if k != "files"} != expected_record(registry, a["skill"])]
        if legacy:
            plan.append({"kind": "lock", "path": str(catalog / LOCK), "action": "migrate"})
        elif stale:
            plan.append({"kind": "lock", "path": str(catalog / LOCK), "action": "update", "detail": ", ".join(stale)})
    return plan, names


def plan_host(setup, state, host, requested, names):
    spec, items = setup["hosts"][host], []
    link, instructions, line = spec["instructions"], setup["instructions"], setup["import_line"]
    path = link["path"]
    item = {"hosts": [host], "kind": "host-instructions", "path": str(path)}
    if not os.path.lexists(path.parent) and not requested:
        return [dict(item, action="skip", detail=f"{path.parent} does not exist; pass --host {host} to create it")]
    blocker = blocked_parent(path)
    if blocker:
        items.append(dict(item, action="conflict", detail=f"{blocker} is not a directory"))
    elif link["link"] == "symlink":
        if links_to(path, instructions):
            items.append(dict(item, action="ok"))
        elif os.path.lexists(path):
            items.append(dict(item, action="conflict",
                              detail=f"exists and does not lead to {instructions}; move its content there and remove it"))
        else:
            items.append(dict(item, action="link", target=str(instructions)))
    elif os.path.exists(path) and os.path.exists(instructions) and os.path.samefile(path, instructions):
        items.append(dict(item, action="conflict", detail="is the same file as the catalog instructions; it cannot import itself"))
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
    item = {"hosts": [host], "kind": "host-skills", "path": str(folder)}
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
        item = {"hosts": [host], "kind": "skill-link", "path": str(path)}
        if links_to(path, target):
            items.append(dict(item, action="ok"))
        elif os.path.lexists(path):
            items.append(dict(item, action="conflict",
                              detail=f"exists and does not lead to {target}; rename or remove it, or drop the skill"))
        else:
            items.append(dict(item, action="link", target=str(target)))
    # Only links this tool recorded are cleaned up, and only while they still point where it left them.
    for entry in state["entries"]:
        path = Path(entry["path"])
        if (entry["kind"] == "symlink" and path.parent == folder and path.name not in names
                and path.is_symlink() and os.readlink(path) == entry["target"]):
            items.append({"hosts": [host], "kind": "skill-link", "path": str(path), "action": "unlink-stale",
                          "target": entry["target"]})
    return items


def build_plan(setup, source, state, hosts, requested, holding_lock=False):
    plan, names = plan_catalog(setup, source, holding_lock)
    by_path = {}
    for host in hosts:
        for item in plan_host(setup, state, host, host in requested, names):
            # Codex and Copilot CLI can share one skills directory; plan it once, for both.
            if item["path"] in by_path and item["kind"] == "host-skills":
                by_path[item["path"]]["hosts"] += item["hosts"]
                continue
            by_path[item["path"]] = item
            plan.append(item)
    return plan


# Applying

def record(state, entry, hosts):
    """Remember an entry this tool created, or add consumers to one it already recorded."""
    for existing in state["entries"]:
        if existing["path"] == entry["path"]:
            existing["hosts"] = sorted(set(existing["hosts"]) | set(hosts))
            return
    state["entries"].append(dict(entry, hosts=sorted(hosts)))


def apply_plan(plan, setup, source, state):
    """Carry out a conflict-free plan, rechecking each entry before changing it."""
    for item in plan:
        if item["kind"] == "catalog" and item["action"] == "mkdir":
            Path(item["path"]).mkdir(parents=True, exist_ok=True)
    for item in plan:
        if item["kind"] == "instructions" and item["action"] == "create":
            Path(item["path"]).parent.mkdir(parents=True, exist_ok=True)
            create_exclusive(Path(item["path"]), Path(item["starter"]).read_bytes())
    if any(item["kind"] in ("skill", "lock") and item["action"] not in DONE for item in plan):
        report = bootstrap(source, setup["catalog"], setup["skills"], apply=True)
        if not report.get("verified"):
            raise ValueError("bootstrap.py did not verify the catalog: " + "; ".join(report.get("conflicts", [])))
    for item in plan:
        path, action = Path(item["path"]), item["action"]
        if not item["kind"].startswith(("host-", "skill-link")):
            continue
        if action == "ok":
            # A second host starts using a link this tool made earlier.
            if any(e["path"] == str(path) for e in state["entries"]):
                record(state, {"path": str(path)}, item["hosts"])
            continue
        if action in DONE:
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        if action == "link":
            try:
                os.symlink(item["target"], path)
            except FileExistsError:
                raise ValueError(f"{path} appeared during setup; preview again") from None
            record(state, {"path": str(path), "kind": "symlink", "target": item["target"]}, item["hosts"])
        elif action == "unlink-stale":
            unlink_checked(path, item["target"])
            state["entries"] = [e for e in state["entries"] if e["path"] != str(path)]
        elif action == "create-import":
            inserted = item["line"] + "\n"
            create_exclusive(path, inserted.encode("utf-8"))
            record(state, {"path": str(path), "kind": "import", "created": True, "inserted": inserted}, item["hosts"])
        elif action == "add-import":
            inserted = (item["line"] + "\n\n").encode("utf-8")
            swap_checked(path, lambda current: hashlib.sha256(current).hexdigest() == item["observed"],
                         lambda current: inserted + current)
            record(state, {"path": str(path), "kind": "import", "created": False, "inserted": inserted.decode("utf-8")},
                   item["hosts"])


def plan_removal(state, hosts):
    """Undo only what the state file records, and only where it is still as this tool left it."""
    plan = []
    for entry in state["entries"]:
        if not set(entry["hosts"]) & set(hosts):
            continue
        path, remaining = Path(entry["path"]), sorted(set(entry["hosts"]) - set(hosts))
        item = {"kind": entry["kind"], "path": str(path), "hosts": sorted(set(entry["hosts"]) & set(hosts))}
        if remaining:
            plan.append(dict(item, action="release", detail=f"still used by {', '.join(remaining)}"))
        elif entry["kind"] == "symlink":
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
        if action == "release":
            for entry in state["entries"]:
                if entry["path"] == str(path):
                    entry["hosts"] = sorted(set(entry["hosts"]) - set(item["hosts"]))
            continue
        if action == "unlink":
            unlink_checked(path, item["target"])
        elif action in ("delete-file", "remove-import"):
            inserted = item["inserted"].encode("utf-8")
            with contextlib.suppress(ValueError):  # changed since planning: leave it and forget it
                if action == "delete-file":
                    swap_checked(path, lambda current: current == inserted, None)
                else:
                    swap_checked(path, lambda current: current.startswith(inserted),
                                 lambda current: current[len(inserted):])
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
        report = {"mode": ("remove" if args.remove else "install") + ("-apply" if args.apply else "-preview"),
                  "user_home": str(home), "state": str(setup["state"])}
        problem = state_conflict(setup)
        state = {"schema_version": 1, "entries": []} if problem else load_state(setup)
        recorded = sorted({host for entry in state["entries"] for host in entry["hosts"]})
        known = list(setup["hosts"]) + ([h for h in recorded if h not in setup["hosts"]] if args.remove else [])
        unknown = [h for h in requested if h not in known]
        if unknown:
            raise ValueError(f"Host not in manifest: {', '.join(unknown)}")

        if args.remove:
            if problem:
                raise ValueError(f"{setup['state']}: {problem}")
            hosts = requested or recorded
            plan = plan_removal(state, hosts)
            if args.apply and plan:
                with writer_lock(setup):
                    state = load_state(setup)
                    plan = plan_removal(state, hosts)
                    try:
                        apply_removal(plan, state)
                    finally:
                        save_state(setup, state)
                report["verified"] = not plan_removal(state, hosts)
            elif args.apply:
                report["verified"] = True
        else:
            hosts = requested or list(setup["hosts"])
            plan = build_plan(setup, source, state, hosts, requested)
            report["conflicts"] = [f'{i["path"]}: {i["detail"]}' for i in plan if i["action"] == "conflict"]
            report["manual_steps"] = setup["manual_steps"]
            if args.apply and not report["conflicts"]:
                with writer_lock(setup):
                    # Another setup may have finished since the preview above; plan again from its state.
                    state = load_state(setup)
                    plan = build_plan(setup, source, state, hosts, requested, holding_lock=True)
                    report["conflicts"] = [f'{i["path"]}: {i["detail"]}' for i in plan if i["action"] == "conflict"]
                    if not report["conflicts"]:
                        try:
                            apply_plan(plan, setup, source, state)
                        finally:
                            save_state(setup, state)
                if not report["conflicts"]:
                    after = build_plan(setup, source, state, hosts, requested)
                    report["verified"] = all(i["action"] in DONE for i in after)
            if report["conflicts"]:
                report["actions"] = plan
                print(json.dumps(report, indent=2))
                return 2
        report["actions"] = plan
        print(json.dumps(report, indent=2))
        return 0 if not args.apply or report["verified"] else 2
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"global-setup: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
