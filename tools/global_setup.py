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
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import subprocess
import sys


HERE = Path(__file__).resolve().parent
BOOTSTRAP = Path("skills/bootstrap-repo/scripts/bootstrap.py")
STARTER = HERE / "global-AGENTS.md"
NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
LOCKS = ("skills.lock.json", "skill-repo.lock.json")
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
    """Run bootstrap.py against one catalog and return what it reported."""
    outcome = {"skills": {}, "conflicts": [], "pending": False, "plan": None, "not_selected": [], "notes": []}
    if not skills and not prune:
        return outcome  # An instructions-only setup installs nothing, and bootstrap.py refuses an empty selection.
    command = [sys.executable, "-B", str(source / BOOTSTRAP), "--source", str(source), "--host", str(catalog)]
    for name in skills:
        command += ["--skill", name]
    command += (["--prune"] if prune else []) + (["--apply"] if apply else [])
    command += ["--expect-plan", expect] if expect else []
    result = subprocess.run(command, capture_output=True, text=True)
    try:
        report = json.loads(result.stdout)
    except ValueError:
        # bootstrap.py refused before planning: a symlinked catalog or an unknown skill, for example.
        outcome["conflicts"] = [f"{catalog}: {result.stderr.strip() or 'bootstrap.py produced no report'}"]
        return outcome
    outcome["conflicts"] = [f"{catalog}: {conflict}" for conflict in report["conflicts"]]
    if apply and not outcome["conflicts"] and not report.get("verified"):
        outcome["conflicts"].append(f"{catalog}: bootstrap.py did not verify the install")
    outcome["skills"] = {action["skill"]: action["action"] for action in report["actions"]}
    outcome.update({key: report[key] for key in ("pending", "plan", "not_selected")})
    # With a report on stdout, stderr carries what the installer kept for the user, such as a late edit.
    outcome["notes"] = [line for line in result.stderr.splitlines() if line.strip()]
    return outcome


def leads_to(path, target):
    """Whether path already resolves to target, including a link made before target exists."""
    try:
        return os.path.samefile(path, target)
    except OSError:
        return path.is_symlink() and os.readlink(path) == str(target)


def within(path, folder):
    """Whether path resolves to something inside folder, compared by identity and not by spelling."""
    if not folder.exists():
        return False
    return any(parent.exists() and os.path.samefile(parent, folder) for parent in Path(os.path.realpath(path)).parents)


def cannot_create(path):
    """Why an entry cannot be created at path, judged from its nearest existing ancestor."""
    parent = path.parent
    while not os.path.lexists(parent):
        parent = parent.parent
    if not parent.is_dir():
        return f"{parent} is not a directory"
    # Read access too: the entry is created through a handle on the directory.
    if not os.access(parent, os.R_OK | os.W_OK | os.X_OK):
        return f"{parent} is not readable and writable"
    return None


def build_plan(setup, source, home, requested, prune):
    """Describe every catalog and entry the setup needs. Reads only."""
    shared, instructions = home / SHARED, home / SHARED / "AGENTS.md"
    # Claude Code expands ~ to the real home; a setup under another home needs the full path.
    line = "@~/.agents/AGENTS.md" if home == Path.home().resolve() else f"@{instructions}"
    requested = list(dict.fromkeys(requested))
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
        if not setup["skills"] and not prune:
            # Nothing is selected or removed, so bootstrap.py is not run; the inventory comes from the lock.
            try:
                locks = [catalog / name for name in LOCKS if (catalog / name).is_file()]
                outcome["not_selected"] = sorted(json.loads(locks[0].read_text(encoding="utf-8"))["skills"]) if locks else []
            except (OSError, ValueError, KeyError, TypeError) as error:
                outcome["conflicts"].append(f"{catalog}: cannot read the lock: {error}")
        plan["catalogs"].append({"path": str(catalog), "skills": outcome["skills"], "pending": outcome["pending"],
                                 "plan": outcome["plan"], "not_in_manifest": [] if prune else outcome["not_selected"]})
        plan["conflicts"] += outcome["conflicts"]

    # A package folder that this run replaces or removes must not hold a file a host reads as its instructions.
    replaced = [Path(catalog["path"]) / "skills" / name for catalog in plan["catalogs"]
                for name, action in catalog["skills"].items() if action in ("update", "remove")]

    def usable(path):
        for package in replaced:
            if within(path, package):
                plan["conflicts"].append(f"{path}: resolves into {package}, which this run would replace or remove")
                return False
        return True

    if not os.path.lexists(instructions):
        entry(instructions, "starter", "create", f"copied once from {STARTER.name}, then yours to edit")
    elif not instructions.is_file() or not os.access(instructions, os.R_OK):
        plan["conflicts"].append(f"{instructions}: exists and is not a readable file")
    elif usable(instructions):
        entry(instructions, "instructions", "ok")
    # Every known host is checked, selected or not: a removal must not leave any of them without instructions.
    for host in HOSTS:
        other = home / HOSTS[host][0] / HOSTS[host][1]
        if host not in hosts and os.path.lexists(other):
            usable(other)
    for host in hosts:
        path = home / HOSTS[host][0] / HOSTS[host][1]
        claude = host == "claude"
        if not os.path.lexists(path):
            entry(path, "import" if claude else "link", "create",
                  f"a file holding the line {line}" if claude else f"a symlink to {instructions}")
        elif not usable(path):
            continue
        elif leads_to(path, instructions):
            entry(path, "link", "ok")
        elif claude and path.is_file() and os.access(path, os.R_OK) and \
                path.read_bytes() == (line + "\n").encode("utf-8"):
            entry(path, "import", "ok")  # The file as this tool creates it; anything more is yours to judge.
        elif claude:
            entry(path, "yours", "kept", f"not changed; unless it already imports the instructions, add {line} on a line of its own")
        else:
            entry(path, "yours", "kept", f"not changed; merge by hand, or replace it with a symlink to {instructions}")
    return plan


def plan_id(plan):
    """Name what a reader of this preview was shown, so a later apply can be held to it."""
    shown = [plan["hosts"], plan["conflicts"], [[item["path"], item["kind"], item["status"]] for item in plan["entries"]],
             [[catalog["path"], catalog["plan"], catalog["skills"]] for catalog in plan["catalogs"]]]
    return hashlib.sha256(json.dumps(shown, sort_keys=True).encode("utf-8")).hexdigest()[:16]


def create_in(folder, name, data=None, link=None):
    """Create one entry in folder, publishing a file whole. Raises FileExistsError and leaves a name that is taken.

    The folder is opened without following a link at its own path, and the entry is made relative to that
    handle, so a directory swapped for a link after the preview does not receive the entry.
    """
    parent = os.open(folder, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        if link is not None:
            os.symlink(link, name, dir_fd=parent)
            return
        temp = f".global-setup-{os.getpid()}-{secrets.token_hex(4)}"
        descriptor = os.open(temp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o666, dir_fd=parent)
        try:
            with os.fdopen(descriptor, "wb") as handle:
                handle.write(data)
            os.link(temp, name, src_dir_fd=parent, dst_dir_fd=parent)
        finally:
            os.unlink(temp, dir_fd=parent)
    finally:
        os.close(parent)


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
            folder, name = os.path.split(item["path"])
            if item["kind"] == "starter":
                create_in(folder, name, data=STARTER.read_bytes())
            elif item["kind"] == "import":
                create_in(folder, name, data=(plan["line"] + "\n").encode("utf-8"))
            elif item["kind"] == "link":
                create_in(folder, name, link=plan["instructions"])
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
    parser.add_argument("--expect-plan", metavar="ID",
                        help="stop unless the setup matches this `plan` value from an earlier preview")
    parser.add_argument("--apply", action="store_true", help="write the previewed setup")
    args = parser.parse_args()
    try:
        setup = load_manifest(args.manifest)
        source, home = args.source.expanduser().resolve(), args.user_home.expanduser().resolve()
        if not home.is_dir():
            raise ValueError(f"Not a directory: {home}")
        # Compared by identity: on a case-insensitive filesystem another spelling reaches the same checkout.
        if any(os.path.samefile(folder, source) for folder in (home, *home.parents)):
            raise ValueError(f"The home directory is inside the engineering-skills checkout: {home}")
        plan = build_plan(setup, source, home, args.host, args.prune)
        previewed = plan_id(plan)
        if args.expect_plan and args.expect_plan != previewed:
            plan["conflicts"].append(f"The setup is no longer the previewed one ({args.expect_plan}); "
                                     "read this preview before applying")
        if args.apply and not plan["conflicts"]:
            notes = apply_plan(plan, setup, source, args.prune)
            plan = build_plan(setup, source, home, args.host, args.prune)
            plan["notes"] = notes
            plan["verified"] = not plan["conflicts"] and all(
                item["status"] != "create" for item in plan["entries"]) and not any(
                catalog["pending"] for catalog in plan["catalogs"])
        report = {"mode": "apply" if args.apply else "preview", "home": str(home), "plan": previewed}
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
