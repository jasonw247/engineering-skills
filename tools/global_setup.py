#!/usr/bin/env python3
"""Preview or install one shared agent setup for a user account.

The setup is an instructions file you write (~/.agents/AGENTS.md) and locked
skill packages. Codex and Copilot CLI read ~/.agents/skills. Claude Code reads
only ~/.claude/skills, so it gets its own locked copy of the same packages.
bootstrap.py installs, updates, and (with --prune) removes the packages, under
its lock in each catalog.

Apart from those packages this tool only creates entries that are missing: the
starter instructions, a link to them for Codex and Copilot CLI, and a one-line
CLAUDE.md that imports them. It never edits, replaces, or deletes an entry, and
it keeps no state of its own. Nothing is written without --apply.
"""

import argparse
import contextlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile


HERE = Path(__file__).resolve().parent
BOOTSTRAP = Path("skills/bootstrap-repo/scripts/bootstrap.py")
STARTER = HERE / "global-AGENTS.md"
NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
SHARED = ".agents"  # Codex and Copilot CLI read <home>/.agents/skills themselves.
# host: (directory, instructions file, whether it needs its own copy of the skills)
HOSTS = {
    "claude": (".claude", "CLAUDE.md", True),
    "codex": (".codex", "AGENTS.md", False),
    "copilot": (".copilot", "copilot-instructions.md", False),
}


def load_manifest(path):
    setup = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(setup, dict) or setup.get("schema_version") != 2 or set(setup) != {"schema_version", "skills", "hosts"}:
        raise ValueError(f"{path}: expected schema_version 2 with exactly the keys skills and hosts")
    for key, valid in (("skills", NAME.fullmatch), ("hosts", HOSTS.__contains__)):
        values = setup[key]
        if not isinstance(values, list) or not all(isinstance(value, str) for value in values):
            raise ValueError(f"{path}: {key} must be a list of names")
        if len(set(values)) != len(values) or not all(valid(value) for value in values):
            raise ValueError(f"{path}: {key} has a repeated, unknown, or invalid name")
    if not setup["hosts"]:
        raise ValueError(f"{path}: name at least one host")
    return setup


def bootstrap(source, catalog, skills, prune, apply):
    """Run bootstrap.py against one catalog and return (action by skill, conflicts)."""
    if not skills and not prune:
        return {}, []  # An instructions-only setup installs nothing, and bootstrap.py refuses an empty selection.
    with tempfile.TemporaryDirectory() as empty:
        # bootstrap.py needs an existing directory; a catalog that does not exist yet previews as an empty one.
        empty = os.path.realpath(empty)
        command = [sys.executable, "-B", str(source / BOOTSTRAP), "--source", str(source),
                   "--host", str(catalog) if os.path.lexists(catalog) else empty]
        for name in skills:
            command += ["--skill", name]
        command += (["--prune"] if prune else []) + (["--apply"] if apply else [])
        result = subprocess.run(command, capture_output=True, text=True)
        text = (result.stdout or result.stderr).replace(empty, str(catalog))
    try:
        report = json.loads(text)
    except ValueError:
        # bootstrap.py refused before planning: a symlinked catalog, an unknown skill, an empty selection.
        return {}, [f"{catalog}: {text.strip() or 'bootstrap.py produced no report'}"]
    conflicts = [f"{catalog}: {conflict}" for conflict in report["conflicts"]]
    if apply and not conflicts and not report.get("verified"):
        conflicts.append(f"{catalog}: bootstrap.py did not verify the install")
    return {action["skill"]: action["action"] for action in report["actions"]}, conflicts


def leads_to(path, target):
    """Whether path already resolves to target, including a link made before target exists."""
    try:
        return os.path.samefile(path, target)
    except OSError:
        return path.is_symlink() and os.readlink(path) == str(target)


def cannot_create(path):
    """Why an entry cannot be created at path, judged from its nearest existing ancestor."""
    parent = path.parent
    while not os.path.lexists(parent):
        parent = parent.parent
    if not parent.is_dir():
        return f"{parent} is not a directory"
    if not os.access(parent, os.W_OK | os.X_OK):
        return f"{parent} is not writable"
    return None


def build_plan(setup, source, home, requested, prune):
    """Describe every catalog and entry the setup needs. Reads only."""
    shared, instructions = home / SHARED, home / SHARED / "AGENTS.md"
    # Claude Code expands ~ to the real home; a setup under another home needs the full path.
    line = "@~/.agents/AGENTS.md" if home == Path.home().resolve() else f"@{instructions}"
    hosts = [name for name in (requested or setup["hosts"])
             if name in requested or (home / HOSTS[name][0]).is_dir()]
    plan = {"hosts": hosts, "skipped_hosts": [name for name in setup["hosts"] if name not in hosts and not requested],
            "catalogs": [], "entries": [], "conflicts": [], "line": line, "instructions": str(instructions)}

    def entry(path, kind, status, note=None):
        if status == "create" and cannot_create(path):
            plan["conflicts"].append(f"{path}: cannot be created: {cannot_create(path)}")
        plan["entries"].append({"path": str(path), "kind": kind, "status": status, **({"note": note} if note else {})})

    for host in hosts:
        if not os.path.lexists(home / HOSTS[host][0]):
            entry(home / HOSTS[host][0], "directory", "create")
    for catalog in [shared] + [home / HOSTS[host][0] for host in hosts if HOSTS[host][2]]:
        actions, conflicts = bootstrap(source, catalog, setup["skills"], prune, apply=False)
        if any(action != "unchanged" for action in actions.values()):
            conflicts += [f"{folder}: is not writable" for folder in (catalog, catalog / "skills")
                          if folder.is_dir() and not os.access(folder, os.W_OK | os.X_OK)]
        extra = []
        if not prune and not conflicts:
            # What a --prune run would remove. That preview's conflicts concern only the removal, so they are dropped.
            pruned = bootstrap(source, catalog, setup["skills"], True, apply=False)[0]
            extra = sorted(name for name, action in pruned.items() if action == "remove")
        plan["catalogs"].append({"path": str(catalog), "skills": actions, "not_in_manifest": extra})
        plan["conflicts"] += conflicts

    if not os.path.lexists(instructions):
        entry(instructions, "starter", "create", f"copied once from {STARTER.name}, then yours to edit")
    elif instructions.is_file():
        entry(instructions, "instructions", "ok")
    else:
        plan["conflicts"].append(f"{instructions}: exists and is not a readable file")
    for host in hosts:
        path = home / HOSTS[host][0] / HOSTS[host][1]
        imports = host == "claude"
        if not os.path.lexists(path):
            entry(path, "import" if imports else "link", "create",
                  f"a file holding the line {line}" if imports else f"a symlink to {instructions}")
        elif leads_to(path, instructions):
            entry(path, "link", "ok")
        elif imports and path.is_file() and line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            entry(path, "import", "ok")
        elif imports:
            entry(path, "yours", "kept", f"not changed; add the line {line} to share the instructions")
        else:
            entry(path, "yours", "kept", f"not changed; merge by hand, or replace it with a symlink to {instructions}")
    return plan


def create_exclusive(path, data):
    """Publish a complete file at path, or raise FileExistsError and leave what is there."""
    descriptor, temp = tempfile.mkstemp(prefix=".global-setup-", dir=path.parent)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(data)
        os.chmod(temp, 0o644)
        os.link(temp, path)
    finally:
        os.unlink(temp)


def apply_plan(plan, setup, source, prune):
    """Create what the plan lists. Each step is safe to repeat, so a run that fails is finished by running again."""
    creates = [item for item in plan["entries"] if item["status"] == "create"]
    for item in creates:
        if item["kind"] == "directory":
            with contextlib.suppress(FileExistsError):
                os.mkdir(item["path"])
    for catalog in plan["catalogs"]:
        with contextlib.suppress(FileExistsError):
            os.mkdir(catalog["path"])
        conflicts = bootstrap(source, Path(catalog["path"]), setup["skills"], prune, apply=True)[1]
        if conflicts:
            raise ValueError("; ".join(conflicts))
    for item in creates:
        # A creation fails if something arrived at the path since the preview; that entry is left as it is.
        with contextlib.suppress(FileExistsError):
            if item["kind"] == "starter":
                create_exclusive(Path(item["path"]), STARTER.read_bytes())
            elif item["kind"] == "import":
                create_exclusive(Path(item["path"]), (plan["line"] + "\n").encode("utf-8"))
            elif item["kind"] == "link":
                os.symlink(plan["instructions"], item["path"])


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--manifest", type=Path, default=HERE / "global-setup.json", help="skills and hosts to set up")
    parser.add_argument("--source", type=Path, default=HERE.parent, help="engineering-skills checkout")
    parser.add_argument("--user-home", type=Path, default=Path.home(), help="home directory to set up")
    parser.add_argument("--host", action="append", default=[], choices=sorted(HOSTS),
                        help="set up only this host, creating its directory if missing; repeat to add more")
    parser.add_argument("--prune", action="store_true",
                        help="also remove lock-managed packages that the manifest does not name")
    parser.add_argument("--apply", action="store_true", help="write the previewed setup")
    args = parser.parse_args()
    try:
        setup = load_manifest(args.manifest)
        source, home = args.source.expanduser().resolve(), args.user_home.expanduser().resolve()
        if not home.is_dir():
            raise ValueError(f"Not a directory: {home}")
        plan = build_plan(setup, source, home, args.host, args.prune)
        if args.apply and not plan["conflicts"]:
            apply_plan(plan, setup, source, args.prune)
            plan = build_plan(setup, source, home, args.host, args.prune)
            plan["verified"] = not plan["conflicts"] and all(
                item["status"] != "create" for item in plan["entries"]) and all(
                action == "unchanged" for catalog in plan["catalogs"] for action in catalog["skills"].values())
        report = {"mode": "apply" if args.apply else "preview", "home": str(home)}
        report.update({key: plan[key] for key in ("hosts", "skipped_hosts", "catalogs", "entries", "conflicts")})
        if "verified" in plan:
            report["verified"] = plan["verified"]
        print(json.dumps(report, indent=2))
        return 0 if not plan["conflicts"] and plan.get("verified", True) else 2
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"global-setup: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
