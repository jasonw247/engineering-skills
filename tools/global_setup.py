#!/usr/bin/env python3
"""Preview or install one shared agent setup for a user account.

One catalog directory (default ~/.agents) holds the user's instructions file and
locked skill packages. Each host is pointed at it: Claude Code imports the
instructions and gets a symlink per skill, while Codex and Copilot CLI get a
symlinked instructions file and read the catalog's skills natively.

Nothing is written without --apply, and an existing file or folder that this
tool does not manage is never overwritten: it is reported as a conflict.
"""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile


HERE = Path(__file__).resolve().parent
BOOTSTRAP = Path("skills/bootstrap-repo/scripts/bootstrap.py")
DONE = ("ok", "keep", "skip")


def expand(text, home):
    """Resolve a manifest path against the chosen user home without following symlinks."""
    if text == "~" or text.startswith("~/"):
        return home / text[2:]
    path = Path(text)
    if not path.is_absolute():
        raise ValueError(f"Manifest paths must be absolute or start with ~/: {text}")
    return path


def same_file(link, target):
    """True when `link` is a symlink that names `target`, lexically or after resolution."""
    if not link.is_symlink():
        return False
    named = Path(os.readlink(link))
    named = named if named.is_absolute() else link.parent / named
    return os.path.normpath(named) == os.path.normpath(target) or (
        target.exists() and named.exists() and named.resolve() == target.resolve())


def bootstrap(source, catalog, skills, apply):
    """Run the locked installer against the catalog; preview against an empty stand-in if it is absent."""
    with tempfile.TemporaryDirectory(prefix="global-setup-") as empty:
        host = catalog if catalog.is_dir() else Path(empty)
        command = [sys.executable, str(source / BOOTSTRAP), "--source", str(source), "--host", str(host.resolve())]
        for name in skills:
            command += ["--skill", name]
        result = subprocess.run(command + (["--apply"] if apply else []), capture_output=True, text=True)
        if not result.stdout:
            raise ValueError(result.stderr.strip() or "bootstrap.py produced no report")
        report = json.loads(result.stdout)
    return report


def plan_instruction_link(host, spec, instructions, import_line, requested):
    path, mode = spec["path"], spec["link"]
    item = {"host": host, "kind": "instructions", "path": str(path)}
    if not path.parent.is_dir() and not requested:
        return dict(item, action="skip", detail=f"{path.parent} does not exist; pass --host {host} to create it")
    if mode == "symlink":
        if same_file(path, instructions):
            return dict(item, action="ok")
        if path.exists() or path.is_symlink():
            return dict(item, action="conflict",
                        detail=f"exists and is not a link to {instructions}; move its content there and remove it")
        return dict(item, action="link", target=str(instructions))
    if path.is_symlink():
        return dict(item, action="conflict", detail=f"is a symlink; add the line {import_line} to its target yourself")
    if not path.exists():
        return dict(item, action="create", line=import_line)
    if import_line in path.read_text(encoding="utf-8").splitlines():
        return dict(item, action="ok")
    return dict(item, action="add-import", line=import_line)


def plan_skill_links(host, folder, catalog_skills, names, requested):
    items = []
    if not folder.parent.is_dir() and not requested:
        return [{"host": host, "kind": "skills", "path": str(folder), "action": "skip",
                 "detail": f"{folder.parent} does not exist; pass --host {host} to create it"}]
    for name in sorted(names):
        path, target = folder / name, catalog_skills / name
        item = {"host": host, "kind": "skill-link", "path": str(path)}
        if same_file(path, target):
            items.append(dict(item, action="ok"))
        elif path.exists() or path.is_symlink():
            items.append(dict(item, action="conflict",
                              detail=f"exists and is not a link to {target}; rename or remove it, or drop the skill"))
        else:
            items.append(dict(item, action="link", target=str(target)))
    if folder.is_dir():
        for path in sorted(folder.iterdir()):
            # A link into this catalog whose package is gone was made by an earlier run.
            if path.is_symlink() and path.name not in names:
                named = Path(os.readlink(path))
                named = named if named.is_absolute() else path.parent / named
                if os.path.normpath(named.parent) == os.path.normpath(catalog_skills) and not named.exists():
                    items.append({"host": host, "kind": "skill-link", "path": str(path), "action": "unlink-stale"})
    return items


def build_plan(manifest, manifest_dir, home, source, hosts, requested):
    catalog = expand(manifest["catalog"], home)
    instructions = catalog / manifest["instructions"]["path"]
    starter = manifest_dir / manifest["instructions"]["starter"]
    plan = [{"kind": "catalog", "path": str(catalog), "action": "ok" if catalog.is_dir() else "create"}]
    if catalog.exists() and not catalog.is_dir():
        plan[0].update(action="conflict", detail="exists and is not a directory")
    if instructions.exists():
        plan.append({"kind": "instructions", "path": str(instructions), "action": "keep",
                     "detail": "hand-written; never changed by this tool"})
    elif not starter.is_file():
        raise ValueError(f"Starter instructions file is missing: {starter}")
    else:
        plan.append({"kind": "instructions", "path": str(instructions), "action": "create", "starter": str(starter)})

    report = bootstrap(source, catalog, manifest["skills"], apply=False)
    for action in report["actions"]:
        done = action["action"] == "unchanged"
        plan.append({"kind": "skill", "path": str(catalog / "skills" / action["skill"]),
                     "action": "ok" if done else action["action"]})
    for conflict in report["conflicts"]:
        plan.append({"kind": "skill", "path": str(catalog / "skills"), "action": "conflict", "detail": conflict})

    catalog_skills = catalog / "skills"
    names = set(manifest["skills"]) | {a["skill"] for a in report["actions"]}
    if catalog_skills.is_dir():
        names |= {p.name for p in catalog_skills.iterdir() if (p / "SKILL.md").is_file()}
    text = manifest["catalog"].rstrip("/") + "/" + manifest["instructions"]["path"]
    import_line = "@" + (text if text.startswith("~/") else str(instructions))
    for host in hosts:
        spec = manifest["hosts"][host]
        link = dict(spec["instructions"], path=expand(spec["instructions"]["path"], home))
        plan.append(plan_instruction_link(host, link, instructions, import_line, host in requested))
        if "skills" in spec:
            plan += plan_skill_links(host, expand(spec["skills"], home), catalog_skills, names, host in requested)
    return plan, catalog


def write_text(path, text):
    """Replace a file's content atomically, keeping its permissions when it exists."""
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False,
                                     prefix=".global-setup-") as handle:
        handle.write(text)
    temporary = Path(handle.name)
    if path.exists():
        temporary.chmod(path.stat().st_mode & 0o777)
    os.replace(temporary, path)


def apply_plan(plan, manifest, source, catalog):
    for item in plan:
        path, action = Path(item["path"]), item["action"]
        if item["kind"] == "catalog" and action == "create":
            path.mkdir(parents=True)
        elif item["kind"] == "instructions" and action == "create" and "starter" in item:
            path.write_bytes(Path(item["starter"]).read_bytes())
    if any(i["kind"] == "skill" and i["action"] not in DONE for i in plan):
        report = bootstrap(source, catalog, manifest["skills"], apply=True)
        if not report.get("verified"):
            raise ValueError("bootstrap.py did not verify the catalog: " + "; ".join(report.get("conflicts", [])))
    for item in plan:
        path, action = Path(item["path"]), item["action"]
        if item["kind"] in ("catalog", "skill") or action in DONE or "starter" in item:
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        if action == "link":
            os.symlink(item["target"], path)
        elif action == "unlink-stale":
            path.unlink()
        elif action == "create":
            write_text(path, item["line"] + "\n")
        elif action == "add-import":
            write_text(path, item["line"] + "\n\n" + path.read_text(encoding="utf-8"))


def plan_removal(manifest, home, hosts):
    """Undo host wiring only: links into the catalog and the import line. The catalog is left alone."""
    catalog = expand(manifest["catalog"], home)
    instructions = catalog / manifest["instructions"]["path"]
    text = manifest["catalog"].rstrip("/") + "/" + manifest["instructions"]["path"]
    import_line = "@" + (text if text.startswith("~/") else str(instructions))
    plan = []
    for host in hosts:
        spec = manifest["hosts"][host]
        path = expand(spec["instructions"]["path"], home)
        item = {"host": host, "kind": "instructions", "path": str(path), "action": "ok"}
        if spec["instructions"]["link"] == "symlink":
            if same_file(path, instructions):
                item["action"] = "unlink"
        elif path.is_file() and not path.is_symlink() and import_line in path.read_text(encoding="utf-8").splitlines():
            item.update(action="remove-import", line=import_line)
        plan.append(item)
        folder = expand(spec["skills"], home) if "skills" in spec else None
        if folder and folder.is_dir():
            for link in sorted(folder.iterdir()):
                if link.is_symlink():
                    named = Path(os.readlink(link))
                    named = named if named.is_absolute() else link.parent / named
                    if os.path.normpath(named.parent) == os.path.normpath(catalog / "skills"):
                        plan.append({"host": host, "kind": "skill-link", "path": str(link), "action": "unlink"})
    return plan


def apply_removal(plan):
    for item in plan:
        path = Path(item["path"])
        if item["action"] == "unlink":
            path.unlink()
        elif item["action"] == "remove-import":
            lines = path.read_text(encoding="utf-8").splitlines()
            index = lines.index(item["line"])
            del lines[index:index + (2 if lines[index + 1:index + 2] == [""] else 1)]
            if any(line.strip() for line in lines):
                write_text(path, "\n".join(lines) + "\n")
            else:
                path.unlink()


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
        manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
        if manifest.get("schema_version") != 1:
            raise ValueError("Unsupported manifest schema")
        unknown = [h for h in args.host if h not in manifest["hosts"]]
        if unknown:
            raise ValueError(f"Host not in manifest: {', '.join(unknown)}")
        home, source = args.user_home.expanduser().resolve(), args.source.expanduser().resolve()
        hosts = args.host or list(manifest["hosts"])
        report = {"mode": ("remove" if args.remove else "install") + ("-apply" if args.apply else "-preview"),
                  "user_home": str(home)}
        if args.remove:
            plan = plan_removal(manifest, home, hosts)
            if args.apply:
                apply_removal(plan)
                report["verified"] = all(i["action"] == "ok" for i in plan_removal(manifest, home, hosts))
        else:
            plan, catalog = build_plan(manifest, args.manifest.resolve().parent, home, source, hosts, args.host)
            report["conflicts"] = [f'{i["path"]}: {i["detail"]}' for i in plan if i["action"] == "conflict"]
            report["manual_steps"] = manifest.get("manual_steps", [])
            if report["conflicts"]:
                report["actions"] = plan
                print(json.dumps(report, indent=2))
                return 2
            if args.apply:
                apply_plan(plan, manifest, source, catalog)
                after, _ = build_plan(manifest, args.manifest.resolve().parent, home, source, hosts, args.host)
                report["verified"] = all(i["action"] in DONE for i in after)
        report["actions"] = plan
        print(json.dumps(report, indent=2))
        return 0 if not args.apply or report["verified"] else 2
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"global-setup: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
