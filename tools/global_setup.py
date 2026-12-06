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


def bootstrap(source, catalog, skills, prune, apply, expect=None):
    """Run bootstrap.py against one catalog. Returns its actions by skill, conflicts, whether writes are pending, plan, and notes."""
    outcome = {"skills": {}, "conflicts": [], "pending": False, "plan": None, "notes": []}
    if not skills and not prune:
        return outcome  # An instructions-only setup installs nothing, and bootstrap.py refuses an empty selection.
    with tempfile.TemporaryDirectory() as empty:
        # bootstrap.py needs an existing directory; a catalog that does not exist yet previews as an empty one.
        empty = os.path.realpath(empty)
        fresh = not os.path.lexists(catalog)
        command = [sys.executable, "-B", str(source / BOOTSTRAP), "--source", str(source),
                   "--host", empty if fresh else str(catalog)]
        for name in skills:
            command += ["--skill", name]
        command += (["--prune"] if prune else []) + (["--apply"] if apply else [])
        command += ["--expect-plan", expect] if expect else []
        result = subprocess.run(command, capture_output=True, text=True)
    try:
        report = json.loads(result.stdout)
    except ValueError:
        # bootstrap.py refused before planning: a symlinked catalog or an unknown skill, for example.
        outcome["conflicts"] = [f"{catalog}: {result.stderr.strip().replace(empty, str(catalog)) or 'bootstrap.py produced no report'}"]
        return outcome
    outcome["conflicts"] = [f"{catalog}: {conflict.replace(empty, str(catalog))}" for conflict in report["conflicts"]]
    if apply and not outcome["conflicts"] and not report.get("verified"):
        outcome["conflicts"].append(f"{catalog}: bootstrap.py did not verify the install")
    outcome["skills"] = {action["skill"]: action["action"] for action in report["actions"]}
    # A plan made against the stand-in names the stand-in, so only a real catalog's plan can be held.
    outcome["pending"], outcome["plan"] = report["pending"], None if fresh else report["plan"]
    # With a report on stdout, stderr carries what the installer kept for the user, such as a late edit.
    outcome["notes"] = [line for line in result.stderr.splitlines() if line.strip()]
    return outcome


def leads_to(path, target):
    """Whether path already resolves to target, including a link made before target exists."""
    try:
        return os.path.samefile(path, target)
    except OSError:
        return path.is_symlink() and os.readlink(path) == str(target)


def imports(text, line):
    """Whether text holds line as an active import: alone on a line, outside code fences, code spans, and comments."""
    fence, before = None, ""
    for current in text.splitlines():
        marker = current.lstrip()[:3]
        if fence:
            fence = None if marker == fence else fence
        elif marker in ("```", "~~~"):
            fence = marker
        elif current == line and before.count("`") % 2 == 0 and before.count("<!--") == before.count("-->"):
            return True
        else:
            before += current + "\n"
    return False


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
             if name in requested or os.path.lexists(home / HOSTS[name][0])]
    plan = {"hosts": hosts, "skipped_hosts": [name for name in setup["hosts"] if name not in hosts and not requested],
            "catalogs": [], "entries": [], "conflicts": [], "notes": [], "line": line, "instructions": str(instructions)}

    def entry(path, kind, status, note=None):
        if status == "create" and cannot_create(path):
            plan["conflicts"].append(f"{path}: cannot be created: {cannot_create(path)}")
        plan["entries"].append({"path": str(path), "kind": kind, "status": status, **({"note": note} if note else {})})

    # One rule for every directory the setup writes into: a link there could send new files into another profile.
    folders = [shared] + [home / HOSTS[host][0] for host in hosts]
    for folder in folders:
        if folder.is_symlink() or (os.path.lexists(folder) and not folder.is_dir()):
            plan["conflicts"].append(f"{folder}: expected a real directory, not a link or a file")
        elif not folder.exists() and folder != shared:
            entry(folder, "directory", "create")
    if plan["conflicts"]:
        return plan
    # The shared catalog's packages serve the hosts that read it; a Claude-only run leaves them alone.
    native = [host for host in hosts if not HOSTS[host][2]]
    for catalog in ([shared] if native else []) + [home / HOSTS[host][0] for host in hosts if HOSTS[host][2]]:
        outcome = bootstrap(source, catalog, setup["skills"], prune, apply=False)
        if outcome["pending"]:
            outcome["conflicts"] += [f"{folder}: is not writable" for folder in (catalog, catalog / "skills")
                                     if folder.is_dir() and not os.access(folder, os.W_OK | os.X_OK)]
        extra = []
        if not prune and not outcome["conflicts"]:
            # What a --prune run would remove. That preview's conflicts concern only the removal, so they are dropped.
            pruned = bootstrap(source, catalog, setup["skills"], True, apply=False)["skills"]
            extra = sorted(name for name, action in pruned.items() if action == "remove")
        plan["catalogs"].append({"path": str(catalog), "skills": outcome["skills"], "pending": outcome["pending"],
                                 "plan": outcome["plan"], "not_in_manifest": extra})
        plan["conflicts"] += outcome["conflicts"]

    if not os.path.lexists(instructions):
        entry(instructions, "starter", "create", f"copied once from {STARTER.name}, then yours to edit")
    elif not instructions.is_file() or not os.access(instructions, os.R_OK):
        plan["conflicts"].append(f"{instructions}: exists and is not a readable file")
    elif any(folder / "skills" in Path(os.path.realpath(instructions)).parents for folder in folders):
        # An update or a prune replaces package folders, and the instructions would go with one.
        plan["conflicts"].append(f"{instructions}: resolves into a skills directory; keep the instructions outside it")
    else:
        entry(instructions, "instructions", "ok")
    for host in hosts:
        path = home / HOSTS[host][0] / HOSTS[host][1]
        claude = host == "claude"
        if not os.path.lexists(path):
            entry(path, "import" if claude else "link", "create",
                  f"a file holding the line {line}" if claude else f"a symlink to {instructions}")
        elif leads_to(path, instructions):
            entry(path, "link", "ok")
        elif claude and path.is_file() and os.access(path, os.R_OK) and \
                imports(path.read_text(encoding="utf-8", errors="replace"), line):
            entry(path, "import", "ok")
        elif claude:
            entry(path, "yours", "kept", f"not changed; to share the instructions, add {line} on a line of its own, outside any code block")
        else:
            entry(path, "yours", "kept", f"not changed; merge by hand, or replace it with a symlink to {instructions}")
    return plan


def create_exclusive(path, data):
    """Publish a complete file at path, or raise FileExistsError and leave what is there."""
    descriptor, temp = tempfile.mkstemp(prefix=".global-setup-", dir=path.parent)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(data)
        # mkstemp makes the file private; give it the mode an ordinary new file would get under the user's umask.
        mask = os.umask(0)
        os.umask(mask)
        os.chmod(temp, 0o666 & ~mask)
        os.link(temp, path)
    finally:
        os.unlink(temp)


def apply_plan(plan, setup, source, prune):
    """Create what the plan lists. Each step is safe to repeat, so a run that fails is finished by running again."""
    creates = [item for item in plan["entries"] if item["status"] == "create"]
    for path in [item["path"] for item in creates if item["kind"] == "directory"] + [str(Path(plan["instructions"]).parent)]:
        with contextlib.suppress(FileExistsError):
            os.mkdir(path)
    notes = []
    for catalog in plan["catalogs"]:
        if catalog["pending"]:
            # Held to the previewed plan, so a catalog another install changed since then is not written.
            outcome = bootstrap(source, Path(catalog["path"]), setup["skills"], prune, apply=True, expect=catalog["plan"])
            if outcome["conflicts"]:
                raise ValueError("; ".join(outcome["conflicts"]))
            notes += outcome["notes"]
    for item in creates:
        # A creation fails if something arrived at the path since the preview; that entry is left as it is.
        with contextlib.suppress(FileExistsError):
            if item["kind"] == "starter":
                create_exclusive(Path(item["path"]), STARTER.read_bytes())
            elif item["kind"] == "import":
                create_exclusive(Path(item["path"]), (plan["line"] + "\n").encode("utf-8"))
            elif item["kind"] == "link":
                os.symlink(plan["instructions"], item["path"])
    return notes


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
        if home == source or source in home.parents:
            raise ValueError(f"The home directory is inside the engineering-skills checkout: {home}")
        plan = build_plan(setup, source, home, args.host, args.prune)
        if args.apply and not plan["conflicts"]:
            notes = apply_plan(plan, setup, source, args.prune)
            plan = build_plan(setup, source, home, args.host, args.prune)
            plan["notes"] = notes
            plan["verified"] = not plan["conflicts"] and all(
                item["status"] != "create" for item in plan["entries"]) and not any(
                catalog["pending"] for catalog in plan["catalogs"])
        report = {"mode": "apply" if args.apply else "preview", "home": str(home)}
        report.update({key: plan[key] for key in ("hosts", "skipped_hosts", "catalogs", "entries", "conflicts", "notes")})
        if "verified" in plan:
            report["verified"] = plan["verified"]
        print(json.dumps(report, indent=2))
        return 0 if not plan["conflicts"] and plan.get("verified", True) else 2
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"global-setup: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
