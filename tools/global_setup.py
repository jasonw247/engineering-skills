#!/usr/bin/env python3
"""Preview or install one shared agent setup for a user account.

The setup is an instructions file you write (~/.agents/AGENTS.md) and locked
skill packages. Codex and Copilot CLI read ~/.agents/skills. Claude Code reads
only ~/.claude/skills, so it gets its own locked copy of the same packages.
bootstrap.py installs and updates the packages, under its lock in each catalog.
Nothing here removes a package.

Apart from those packages this tool only creates entries that are missing: the
starter instructions, a link to them for Codex and Copilot CLI, and a one-line
CLAUDE.md that imports them. It never edits, replaces, or deletes an entry, and
it keeps no state of its own. Nothing is written without --apply.
"""

import argparse
import contextlib
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import secrets
import subprocess
import sys


HERE = Path(__file__).resolve().parent
BOOTSTRAP = Path("skills/bootstrap-repo/scripts/bootstrap.py")
INSTALLER = HERE.parent / BOOTSTRAP
STARTER = HERE / "global-AGENTS.md"
NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
SHARED = ".agents"  # Codex and Copilot CLI read <home>/.agents/skills themselves.
_INSTALLER_MODULE = None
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


def installer_module():
    """Load the bootstrap.py that ships beside this tool so lock rules stay in one place."""
    global _INSTALLER_MODULE
    if _INSTALLER_MODULE is None:
        spec = importlib.util.spec_from_file_location("engineering_skills_bootstrap", INSTALLER)
        if spec is None or spec.loader is None:
            raise ValueError(f"Cannot load installer: {INSTALLER}")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        _INSTALLER_MODULE = module
    return _INSTALLER_MODULE


def bootstrap(source, catalog, skills, apply, expect=None):
    """Run bootstrap.py against one catalog and return what it reported."""
    outcome = {"skills": {}, "conflicts": [], "pending": False, "plan": None, "not_selected": [], "notes": []}
    if not skills:
        return outcome  # An instructions-only setup installs nothing, and bootstrap.py refuses an empty selection.
    command = [sys.executable, "-B", str(INSTALLER), "--source", str(source), "--host", str(catalog)]
    for name in skills:
        command += ["--skill", name]
    command += ["--apply"] if apply else []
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
        outcome["conflicts"].append(f"{catalog}: {report.get('cleanup_error') or 'bootstrap.py did not verify the install'}")
    outcome["skills"] = {action["skill"]: action["action"] for action in report["actions"]}
    outcome.update({key: report[key] for key in ("pending", "plan", "not_selected")})
    # With a report on stdout, stderr carries what the installer kept for the user, such as a late edit.
    outcome["notes"] = [line for line in result.stderr.splitlines() if line.strip()]
    return outcome


def read_lock_inventory(catalog):
    """Read lock-recorded skill names using bootstrap.py's shared lock loader."""
    mod = installer_module()
    skills_dir = catalog / "skills"
    if skills_dir.is_symlink():
        raise ValueError(f"Refusing symlinked installation path: {skills_dir}")
    if skills_dir.exists() and not skills_dir.is_dir():
        raise ValueError(f"Expected a directory: {skills_dir}")
    _, _, lock = mod.load_lock(catalog)
    for name, record in lock["skills"].items():
        if not isinstance(name, str) or not mod.NAME.fullmatch(name) or not isinstance(record, dict):
            raise ValueError(f"Invalid catalog record: {name}")
    return sorted(lock["skills"])


def leads_to(path, target):
    """Whether path already resolves to target, including a link made before target exists."""
    try:
        return os.path.samefile(path, target)
    except OSError:
        return path.is_symlink() and os.readlink(path) == str(target)


def within(path, folder):
    """Whether resolving path enters or ends inside folder, including intermediate symlink traversal."""
    if not folder.exists():
        return False
    if any(parent.exists() and os.path.samefile(parent, folder) for parent in Path(os.path.realpath(path)).parents):
        return True
    resolved = Path("/") if path.is_absolute() else Path.cwd()
    pending = list(path.parts[1:] if path.is_absolute() else path.parts)
    hops = 0
    while pending:
        part = pending.pop(0)
        if part in ("", "."):
            continue
        if part == "..":
            resolved = resolved.parent
            continue
        candidate = resolved / part
        if candidate.exists() and os.path.samefile(candidate, folder):
            return True
        if candidate.is_symlink():
            hops += 1
            if hops > 40:
                return False
            link_target = Path(os.readlink(candidate))
            if link_target.is_absolute():
                resolved = Path("/")
                pending = list(link_target.parts[1:]) + pending
            else:
                pending = list(link_target.parts) + pending
            continue
        resolved = candidate
    return False


def overlaps_checkout(folder, source):
    """Whether folder is inside source or source is at/inside folder."""
    if any(parent.exists() and os.path.samefile(parent, source) for parent in (folder, *folder.parents)):
        return True
    if folder.exists() and any(parent.exists() and os.path.samefile(parent, folder) for parent in (source, *source.parents)):
        return True
    return False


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


def instructions_note(path):
    """Compare a personal file without making updates depend on the optional starter."""
    if STARTER.is_symlink() or not STARTER.is_file():
        return None
    try:
        starter = STARTER.read_bytes()
        current = path.read_bytes()
    except OSError:
        return f"could not compare with {STARTER.name}. Your instructions are preserved."
    if current == starter:
        return None
    design = next((p for p in starter.split(b"\n\n") if p.startswith(b"Before writing a test,")), None)
    if design and b" ".join(design.split()) not in b" ".join(current.split()):
        return (f'updates preserve this file. Compare the "Before writing a test" paragraph in '
                f'{STARTER.name} and merge any missing guidance by hand.')
    return f"updates preserve this file. Compare with {STARTER.name} for any guidance you want to merge."


def build_plan(setup, source, home, requested):
    """Describe every catalog and entry the setup needs. Reads only."""
    shared, instructions = home / SHARED, home / SHARED / "AGENTS.md"
    # Claude Code expands ~ to the real home; a setup under another home needs the full path.
    line = "@~/.agents/AGENTS.md" if home == Path.home().resolve() else f"@{instructions}"
    requested = list(dict.fromkeys(requested))
    hosts = [name for name in (requested or setup["hosts"])
             if name in requested or os.path.lexists(home / HOSTS[name][0])]
    home_stat = os.lstat(home)
    plan = {"hosts": hosts, "skipped_hosts": [name for name in setup["hosts"] if name not in hosts and not requested],
            "catalogs": [], "entries": [], "conflicts": [], "notes": [], "line": line,
            "instructions": str(instructions), "home": str(home), "home_id": [home_stat.st_dev, home_stat.st_ino],
            "starter_sha256": None}

    def entry(path, kind, status, note=None):
        if status == "create" and cannot_create(path):
            plan["conflicts"].append(f"{path}: cannot be created: {cannot_create(path)}")
        plan["entries"].append({"path": str(path), "kind": kind, "status": status, **({"note": note} if note else {})})

    # One rule for every directory the setup writes into: a link there could send new files into another profile.
    folders = [shared] + [home / HOSTS[host][0] for host in hosts]
    for folder in folders:
        if folder.is_symlink() or (os.path.lexists(folder) and not folder.is_dir()):
            plan["conflicts"].append(f"{folder}: expected a real directory, not a link or a file")
        elif overlaps_checkout(folder, source):
            plan["conflicts"].append(f"{folder}: overlaps the engineering-skills checkout at {source}")
        elif not folder.exists() and folder != shared:
            entry(folder, "directory", "create")
    if plan["conflicts"]:
        return plan
    # The shared catalog's packages serve the hosts that read it; a Claude-only run leaves them alone.
    native = [host for host in hosts if not HOSTS[host][2]]
    for catalog in ([shared] if native else []) + [home / HOSTS[host][0] for host in hosts if HOSTS[host][2]]:
        outcome = bootstrap(source, catalog, setup["skills"], apply=False)
        if not setup["skills"]:
            # Nothing is selected, so bootstrap.py is not run; validate the lock header and return recorded names.
            try:
                outcome["not_selected"] = read_lock_inventory(catalog)
            except (OSError, ValueError, KeyError, TypeError) as error:
                outcome["conflicts"].append(f"{catalog}: cannot read the lock: {error}")
        plan["catalogs"].append({"path": str(catalog), "skills": outcome["skills"], "pending": outcome["pending"],
                                 "plan": outcome["plan"], "not_in_manifest": outcome["not_selected"]})
        plan["conflicts"] += outcome["conflicts"]

    # A package folder that this run replaces must not hold a file a host reads as its instructions.
    replaced = [Path(catalog["path"]) / "skills" / name for catalog in plan["catalogs"]
                for name, action in catalog["skills"].items() if action == "update"]

    def usable(path):
        for package in replaced:
            if within(path, package):
                plan["conflicts"].append(f"{path}: resolves into {package}, which this run would replace")
                return False
        return True

    if not os.path.lexists(instructions):
        try:
            if STARTER.is_symlink() or not STARTER.is_file():
                raise ValueError("expected a regular starter file")
            plan["starter_sha256"] = hashlib.sha256(STARTER.read_bytes()).hexdigest()
        except (OSError, ValueError) as error:
            plan["conflicts"].append(f"{STARTER}: cannot read starter instructions: {error}")
        else:
            entry(instructions, "starter", "create", f"copied once from {STARTER.name}, then yours to edit")
    elif not instructions.is_file() or not os.access(instructions, os.R_OK):
        plan["conflicts"].append(f"{instructions}: exists and is not a readable file")
    elif usable(instructions):
        entry(instructions, "instructions", "ok", instructions_note(instructions))
    # Every known host is checked, selected or not: an update must not leave any of them without instructions.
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
    shown = [plan["home"], plan["home_id"], plan["starter_sha256"], plan["hosts"], plan["conflicts"],
             [[item["path"], item["kind"], item["status"]] for item in plan["entries"]],
             [[catalog["path"], catalog["plan"], catalog["skills"], catalog["not_in_manifest"]]
              for catalog in plan["catalogs"]]]
    return hashlib.sha256(json.dumps(shown, sort_keys=True).encode("utf-8")).hexdigest()[:16]


def create_in(folder, name, data=None, link=None, dir_fd=None):
    """Create one entry in folder, publishing a file whole. Raises FileExistsError and leaves a name that is taken.

    The folder is opened without following a link at its own path (and relative to dir_fd when supplied),
    so a directory or home swapped for a link after the preview does not receive the entry.
    """
    parent = os.open(folder, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=dir_fd)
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


def apply_plan(plan, setup, source):
    """Create what the plan lists. Failures that leave no writer marker or staging directory can be finished by running again; otherwise follow skills/bootstrap-repo/references/recovery.md first."""
    starter_bytes = None
    if plan.get("starter_sha256") is not None:
        if STARTER.is_symlink() or not STARTER.is_file():
            raise ValueError(f"{STARTER}: starter instructions are no longer a regular file")
        starter_bytes = STARTER.read_bytes()
        if hashlib.sha256(starter_bytes).hexdigest() != plan["starter_sha256"]:
            raise ValueError(f"{STARTER}: starter instructions changed since the preview; preview again")

    home_path = Path(plan["home"])
    home_fd = os.open(home_path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        home_stat = os.fstat(home_fd)
        if [home_stat.st_dev, home_stat.st_ino] != plan["home_id"]:
            raise ValueError(f"Home directory changed since the preview: {home_path}")

        def verify_home_path():
            current = os.lstat(home_path)
            if [current.st_dev, current.st_ino] != plan["home_id"]:
                raise ValueError(f"Home directory changed during setup: {home_path}")

        creates = [item for item in plan["entries"] if item["status"] == "create"]
        dir_names = [Path(item["path"]).name for item in creates if item["kind"] == "directory"] + [SHARED]
        for sub in dict.fromkeys(dir_names):
            with contextlib.suppress(FileExistsError):
                os.mkdir(sub, dir_fd=home_fd)
        notes = []
        for catalog in plan["catalogs"]:
            if catalog["pending"]:
                verify_home_path()
                sub = Path(catalog["path"]).name
                if os.path.lexists(home_path / sub):
                    sub_fd = os.open(sub, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=home_fd)
                    os.close(sub_fd)
                # Held to the previewed plan, so a catalog another install changed since then is not written.
                outcome = bootstrap(source, Path(catalog["path"]), setup["skills"], apply=True, expect=catalog["plan"])
                if outcome["conflicts"]:
                    raise ValueError("; ".join(outcome["conflicts"]))
                notes += outcome["notes"]
        for item in creates:
            if item["kind"] == "directory":
                continue
            # A creation fails if something arrived at the path since the preview; that entry is left as it is.
            with contextlib.suppress(FileExistsError):
                entry_path = Path(item["path"])
                sub, name = entry_path.parent.name, entry_path.name
                if item["kind"] == "starter":
                    create_in(sub, name, data=starter_bytes, dir_fd=home_fd)
                elif item["kind"] == "import":
                    create_in(sub, name, data=(plan["line"] + "\n").encode("utf-8"), dir_fd=home_fd)
                elif item["kind"] == "link":
                    create_in(sub, name, link=plan["instructions"], dir_fd=home_fd)
        return notes
    finally:
        os.close(home_fd)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--manifest", type=Path, default=HERE / "global-setup.json", help="skills and hosts to set up")
    parser.add_argument("--source", type=Path, default=HERE.parent, help="engineering-skills checkout")
    parser.add_argument("--user-home", type=Path, default=Path.home(), help="home directory to set up")
    parser.add_argument("--host", action="append", default=[], choices=sorted(HOSTS),
                        help="set up only this host, creating its directory if missing; repeat to add more")
    parser.add_argument("--expect-plan", metavar="ID",
                        help="stop unless the setup matches this `plan` value from an earlier preview")
    parser.add_argument("--apply", action="store_true", help="write the previewed setup")
    args = parser.parse_args()
    try:
        setup = load_manifest(args.manifest)
        supplied_home = args.user_home.expanduser()
        if supplied_home.is_symlink():
            raise ValueError(f"Refusing symlinked home directory: {supplied_home}")
        source, home = args.source.expanduser().resolve(), supplied_home.resolve()
        if not home.is_dir():
            raise ValueError(f"Not a directory: {home}")
        # Compared by identity: on a case-insensitive filesystem another spelling reaches the same checkout.
        if any(os.path.samefile(folder, source) for folder in (home, *home.parents)):
            raise ValueError(f"The home directory is inside the engineering-skills checkout: {home}")
        plan = build_plan(setup, source, home, args.host)
        previewed = plan_id(plan)
        if args.expect_plan and args.expect_plan != previewed:
            plan["conflicts"].append(f"The setup is no longer the previewed one ({args.expect_plan}); "
                                     "read this preview before applying")
        if args.apply and not plan["conflicts"]:
            notes = apply_plan(plan, setup, source)
            plan = build_plan(setup, source, home, args.host)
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
