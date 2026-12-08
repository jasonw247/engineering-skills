#!/usr/bin/env python3
"""Preview or install a curated selection into a repository or host catalog."""

import argparse
import contextlib
import decimal
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile


REGISTRY = Path("skills/bootstrap-repo/references/registry.json")
NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
# Lock format version 1 (references/lock-format.md). Writers use the generic
# name and replace a lock still stored under the original name.
LOCK, LEGACY_LOCK = "skills.lock.json", "skill-repo.lock.json"
MAX_LOCK_BYTES = 1024 * 1024
# Held for the duration of one apply; a leftover file means an install was killed.
WRITER_LOCK = ".engineering-skills.lock"
INTERRUPTED = ("Another install is writing this catalog, or one was killed: {}; "
               "follow the recovery steps before changing anything")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def exact_float(token):
    value = float(token)
    if not math.isfinite(value) or decimal.Decimal(str(value)) != decimal.Decimal(token):
        raise ValueError(f"Lock number cannot be preserved exactly: {token}")
    return value


def reject_constant(token):
    raise ValueError(f"Unsupported JSON constant in installation lock: {token}")


def package_name(path):
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        raise ValueError(f"Missing skill frontmatter: {path}")
    frontmatter = text.split("---", 2)[1]
    match = re.search(r"^name:\s*(['\"]?)([a-z0-9-]+)\1\s*$", frontmatter, re.M)
    if not match:
        raise ValueError(f"Missing or invalid skill name: {path}")
    return match[2]


def snapshot(root, ignore_caches=True):
    """Read packages without symlinks; exclude source caches when packaging."""
    if root.is_symlink() or not root.is_dir():
        raise ValueError(f"Expected a real skill directory: {root}")
    files = {}

    def fail(error):
        # os.walk skips unreadable directories by default, which would hash an incomplete package.
        raise error

    for directory, dirs, names in os.walk(root, followlinks=False, onerror=fail):
        here = Path(directory)
        for name in dirs:
            if (here / name).is_symlink():
                raise ValueError(f"Symlink in skill package: {here / name}")
        dirs[:] = sorted(name for name in dirs if not ignore_caches or name != "__pycache__")
        for name in sorted(names):
            path = here / name
            if path.is_symlink() or not path.is_file():
                raise ValueError(f"Expected a regular skill file: {path}")
            if not ignore_caches or path.suffix != ".pyc":
                files[path.relative_to(root).as_posix()] = (
                    path.read_bytes(), path.stat().st_mode & 0o777
                )
    return files


def hashes(files):
    return {name: hashlib.sha256(data).hexdigest() for name, (data, _) in files.items()}


def unwritable(agents, destination, actions):
    """Directories this plan writes into that the account cannot, so a clean preview does not end in a partial apply."""
    needed = [agents]  # the writer marker, staging, and the lock
    if any(action["action"] in ("install", "update") for action in actions):
        needed.append(destination)  # Adopting a folder as it stands publishes only the lock.
    for action in actions:
        package = Path(action["path"])
        if action["action"] == "update" and package.is_dir() and not package.is_symlink():
            # The folder is moved into staging and deleted there, which writes to every directory in it.
            needed += [Path(folder) for folder, _, _ in os.walk(package)]
    blocked = []
    for folder in needed:
        while not os.path.lexists(folder):
            folder = folder.parent
        if not os.access(folder, os.W_OK | os.X_OK) and str(folder) not in blocked:
            blocked.append(str(folder))
    return blocked


def still(path, expected):
    """Whether a package folder still holds exactly the expected file hashes."""
    try:
        return hashes(snapshot(path, ignore_caches=False)) == expected
    except (OSError, ValueError):
        return False


def dir_identity(path):
    """Nearest existing ancestor's path and (st_dev, st_ino), refusing symlinks at path itself."""
    if path.is_symlink():
        raise ValueError(f"Refusing symlinked installation path: {path}")
    current = path
    while not os.path.lexists(current):
        current = current.parent
    if current.is_symlink():
        raise ValueError(f"Refusing symlinked installation path: {current}")
    stat = os.lstat(current)
    return [str(current), stat.st_dev, stat.st_ino]


def version_conflict(name, source_version, recorded):
    """Why the source must not replace a recorded version, or None. An unusable recorded value is repaired."""
    def usable(version):
        return isinstance(version, str) and version.strip()

    if not usable(source_version):
        raise ValueError(f"Invalid version for {name} in the source registry")
    if not usable(recorded) or recorded == source_version:
        return None
    try:
        lower = tuple(map(int, source_version.split("."))) < tuple(map(int, recorded.split(".")))
    except ValueError:
        return (f"{name}: the catalog records version {recorded} and the source has {source_version}; "
                "the installer cannot order them, so it will not replace one with the other")
    if lower:
        return (f"{name}: the catalog records version {recorded}, newer than the source's {source_version}; "
                "use a source checkout at least that new")
    return None


def select(registry, profile, requested):
    entries = registry["skills"]
    if profile and profile not in registry["profiles"]:
        raise ValueError(f"Unknown profile: {profile}")
    roots = registry["profiles"][profile]["skills"] if profile else []
    selected, visiting = [], set()

    def visit(name):
        if name not in entries or not NAME.fullmatch(name):
            raise ValueError(f"Unknown or invalid skill: {name}")
        if name in visiting:
            raise ValueError(f"Cyclic skill dependency: {name}")
        if name in selected:
            return
        visiting.add(name)
        for dependency in entries[name].get("dependencies", []):
            visit(dependency)
        visiting.remove(name)
        selected.append(name)

    for name in list(roots) + requested:
        visit(name)
    if not selected:
        raise ValueError("Choose --profile or at least one --skill")
    return selected


def catalog_conflicts(records, destination, selected):
    """Validate the prospective catalog without relabeling retained packages."""
    conflicts = []
    for name, record in records.items():
        if not NAME.fullmatch(name) or not isinstance(record, dict):
            conflicts.append(f"Invalid catalog record: {name}")
            continue
        roles, cues = record.get("roles"), record.get("cues")
        use_when = record.get("use_when")
        invalid = [field for field, valid in (
            ("roles", isinstance(roles, list) and roles and all(role in ("actor", "reviewer") for role in roles)),
            ("use_when", isinstance(use_when, str) and use_when.strip()),
            ("cues", isinstance(cues, list) and cues and all(isinstance(cue, str) and cue.strip() for cue in cues)),
        ) if not valid]
        if invalid:
            remedy = (f"include --skill {name} in this upgrade"
                      if name not in selected else "fix the source registry entry")
            # Name the fields: a repair is authorized for these and no others.
            conflicts.append(f"{name}: missing or invalid {', '.join(invalid)}; {remedy}")
        if "upstream" in record and not isinstance(record["upstream"], dict):
            remedy = (f"include --skill {name} in this upgrade"
                      if name not in selected else "fix the source registry entry")
            conflicts.append(f"{name}: upstream must be an object; {remedy}")
        dependencies = record.get("dependencies", [])
        if not (isinstance(record.get("version"), str) and record["version"].strip()):
            conflicts.append(f"{name}: invalid version")
        if not (isinstance(dependencies, list)
                and all(isinstance(dep, str) and NAME.fullmatch(dep) for dep in dependencies)):
            conflicts.append(f"{name}: invalid dependencies")
        if name not in selected:
            try:
                root = destination / name
                if package_name(root / "SKILL.md") != name:
                    raise ValueError("package name/path mismatch")
                if hashes(snapshot(root, ignore_caches=False)) != record.get("files"):
                    raise ValueError("managed copy has local edits or damage")
            except (OSError, ValueError) as error:
                conflicts.append(f"{name}: retained package is invalid: {error}")
    if not conflicts:
        try:
            select({"skills": records, "profiles": {}}, None, list(records))
        except ValueError as error:
            conflicts.append(f"Invalid catalog dependency closure: {error}")
    return conflicts


@contextlib.contextmanager
def catalog_lock(agents):
    """Serialize applies to one catalog, from re-reading its lock to publishing the new one."""
    path = agents / WRITER_LOCK
    try:
        descriptor = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        raise ValueError(
            f"Another install is writing this catalog, or one was killed: remove {path} if none is running"
        ) from None
    try:
        os.write(descriptor, str(os.getpid()).encode("ascii"))
        os.close(descriptor)
        yield
    finally:
        # A marker that cannot be removed must not fail a published install; the next apply reports it.
        with contextlib.suppress(OSError):
            os.unlink(path)


def leftovers(agents, marker=True):
    """Paths left by an install that is running or was killed."""
    if not agents.is_dir():
        return []
    found = [agents / WRITER_LOCK] if marker and (agents / WRITER_LOCK).exists() else []
    return [str(path) for path in found + sorted(agents.glob(".engineering-skills-stage-*"))]


def current_lock(lock_path, legacy_path):
    path = lock_path if lock_path.exists() else legacy_path if legacy_path.exists() else None
    if path is None:
        return None, None
    with path.open("rb") as handle:
        data = handle.read(MAX_LOCK_BYTES + 1)
    if len(data) > MAX_LOCK_BYTES:
        raise ValueError(f"Installation lock exceeds 1 MiB: {path}")
    return path, data


def load_lock(agents):
    """Validate and parse the catalog lock header; returns (current_path, raw_bytes, lock_dict)."""
    lock_path, legacy_path = agents / LOCK, agents / LEGACY_LOCK
    for path in (lock_path, legacy_path):
        if path.is_symlink():
            raise ValueError(f"Refusing symlinked installation path: {path}")
    if os.path.lexists(lock_path) and os.path.lexists(legacy_path):
        raise ValueError(f"Both {LOCK} and {LEGACY_LOCK} exist in {agents}; remove the stale one")
    for path in (lock_path, legacy_path):
        if os.path.lexists(path) and not path.is_file():
            raise ValueError(f"Expected a regular lock file: {path}")
    current, lock_bytes = current_lock(lock_path, legacy_path)
    lock = (json.loads(lock_bytes.decode("utf-8"), parse_float=exact_float, parse_constant=reject_constant)
            if current else {"schema_version": 1, "skills": {}})
    # JSON true equals 1 in Python; the lock is republished as loaded, so only the integer will do.
    if (not isinstance(lock, dict) or type(lock.get("schema_version")) is not int
            or lock["schema_version"] != 1 or not isinstance(lock.get("skills"), dict)):
        raise ValueError(f"Unsupported or invalid installation lock: {current}")
    return current, lock_bytes, lock


def install(source, target, registry, selected, profile, apply, host=False, expect=None):
    agents = target if host else target / ".agents"
    destination = agents / "skills"
    lock_path, legacy_path = agents / LOCK, agents / LEGACY_LOCK
    for path in (agents, destination):
        if path.is_symlink():
            raise ValueError(f"Refusing symlinked installation path: {path}")
        if path.exists() and not path.is_dir():
            raise ValueError(f"Expected a directory: {path}")
    planned_agents, planned_dest = dir_identity(agents), dir_identity(destination)
    current, lock_bytes, lock = load_lock(agents)

    actions, conflicts, packages, records = [], [], {}, dict(lock["skills"])
    planned_against = {}  # hashes of each installed copy as planned, or None where no folder existed
    for name in selected:
        root = source / "skills" / name
        if root.parent.is_symlink() or package_name(root / "SKILL.md") != name:
            raise ValueError(f"Package name/path mismatch: {root}")
        packages[name] = snapshot(root)
        current_hashes = hashes(packages[name])
        dest = destination / name
        action = "install"
        planned_against[name] = None
        if dest.exists() or dest.is_symlink():
            installed_hashes = planned_against[name] = hashes(snapshot(dest, ignore_caches=False))
            prior = lock["skills"].get(name)
            if prior is not None and installed_hashes != prior.get("files"):
                conflicts.append(f"{name}: managed copy has local edits")
            elif prior is None and installed_hashes != current_hashes:
                conflicts.append(f"{name}: existing folder is not managed by engineering-skills")
            action = "unchanged" if installed_hashes == current_hashes else "update"
            if prior is None and installed_hashes == current_hashes:
                action = "adopt-identical"
        entry = registry["skills"][name]
        record = {
            "version": entry["version"], "files": current_hashes,
            "dependencies": entry.get("dependencies", []),
            "roles": entry.get("roles", []),
            "use_when": entry.get("use_when", ""),
            "cues": entry.get("cues", []),
        }
        if "source" in entry:
            record["upstream"] = dict(registry["sources"][entry["source"]])
            record["upstream"]["path"] = entry["upstream_path"]
        records[name] = record
        actions.append({"skill": name, "action": action, "path": str(dest), "files": len(current_hashes)})
        recorded = lock["skills"].get(name)
        if isinstance(recorded, dict):
            # A source older than what the catalog holds would undo another install's work, whatever the action.
            problem = version_conflict(name, entry["version"], recorded.get("version"))
            if problem:
                conflicts.append(problem)
            # Every other lock field this run would rewrite, so nothing changes unseen. Each entry holds
            # the recorded value and the new one; a side that lacks the field lacks the key. Values are
            # compared as JSON, which tells 1 from true.
            fields = {}
            for key in sorted((set(recorded) | set(record)) - {"files"}):
                sides = {side: value[key] for side, value in (("recorded", recorded), ("new", record)) if key in value}
                if len(sides) < 2 or json.dumps(sides["recorded"], sort_keys=True) != json.dumps(sides["new"], sort_keys=True):
                    fields[key] = sides
            if fields:
                actions[-1]["record"] = fields

    conflicts.extend(catalog_conflicts(records, destination, selected))

    # A differently named directory may already expose one of the selected skill names.
    if destination.exists():
        for folder in destination.iterdir():
            if folder.name in selected or folder.is_symlink() or not folder.is_dir():
                continue
            skill = folder / "SKILL.md"
            if skill.is_file() and not skill.is_symlink():
                try:
                    duplicate = package_name(skill) in selected
                except ValueError:
                    duplicate = False  # Preserve unrelated, nonstandard skill folders.
                if duplicate:
                    conflicts.append(f"Duplicate selected skill in existing folder: {folder}")

    # Size the prospective lock before reporting, so a preview cannot look clean for an impossible install.
    # Leftovers of an install that is running or was killed explain differences that would
    # otherwise look like local edits, so report them with the other conflicts.
    if leftovers(agents):
        conflicts.append(INTERRUPTED.format(", ".join(leftovers(agents))))

    # Encode once: these exact bytes are sized, published, and compared, on every platform.
    # Keep top-level fields this installer does not know: version 1 lets other tools add them.
    lock_data = (json.dumps(dict(lock, skills=records), indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")
    if len(lock_data) > MAX_LOCK_BYTES:
        raise ValueError("The catalog lock would exceed 1 MiB")
    # Names the catalog, the lock it starts from, the actions, and the lock they lead to,
    # so an apply can be held to the preview someone approved.
    steps = json.dumps([str(agents), current.name if current else None,
                        [[action["skill"], action["action"]] for action in actions]]).encode("utf-8")
    plan_id = hashlib.sha256(b"\0".join((steps, lock_bytes or b"", lock_data))).hexdigest()[:16]
    if expect is not None and expect != plan_id:
        conflicts.append(f"The plan is no longer the previewed one ({expect}); read these actions again before applying")

    profile_entry = registry["profiles"].get(profile, {})
    report = {
        "mode": "apply" if apply else "preview", "target": str(target),
        "catalog": "host" if host else "project",
        "profile": profile, "plan": plan_id, "actions": actions, "conflicts": conflicts,
        "optional_not_selected": [s for s in profile_entry.get("optional", []) if s not in selected],
        "note": profile_entry.get("note", "Custom selection; existing repository policy remains in charge."),
    }
    if current == legacy_path:
        report["replaces_lock"] = str(legacy_path)
    # Nothing is written when every action is unchanged and the lock on disk already reads as this run would publish it.
    report["pending"] = (current == legacy_path or (lock_data != lock_bytes and bool(current or records))
                         or any(action["action"] != "unchanged" for action in actions))
    # Lock-recorded packages this selection leaves out.
    report["not_selected"] = sorted(name for name in lock["skills"] if name not in selected)
    if report["pending"]:
        conflicts.extend(f"{folder}: is not writable" for folder in unwritable(agents, destination, actions))
    if conflicts:
        print(json.dumps(report, indent=2))
        return 2
    cleanup_error = None
    if apply and report["pending"]:
        if dir_identity(agents) != planned_agents:
            raise ValueError("The catalog directory changed during this install; preview and apply again")
        if not agents.exists():
            agents.mkdir()
        with catalog_lock(agents):
            for path in (agents, destination, lock_path, legacy_path):
                if path.is_symlink():
                    raise ValueError(f"Refusing symlinked installation path: {path}")
            if planned_agents[0] == str(agents):
                stat = os.lstat(agents)
                if [str(agents), stat.st_dev, stat.st_ino] != planned_agents:
                    raise ValueError("The catalog directory changed during this install; preview and apply again")
            if planned_dest[0] == str(destination):
                if not os.path.lexists(destination) or destination.is_symlink():
                    raise ValueError("The catalog skills directory changed during this install; preview and apply again")
                stat = os.lstat(destination)
                if [str(destination), stat.st_dev, stat.st_ino] != planned_dest:
                    raise ValueError("The catalog skills directory changed during this install; preview and apply again")
            destination.mkdir(exist_ok=True)
            if destination.is_symlink() or not destination.is_dir():
                raise ValueError(f"Refusing symlinked or non-directory skills path: {destination}")
            if current_lock(lock_path, legacy_path) != (current, lock_bytes):
                raise ValueError("The catalog changed during this install; preview and apply again")
            # A writer that failed since the plan was made can leave staging without changing the lock.
            if leftovers(agents, marker=False):
                raise ValueError(INTERRUPTED.format(", ".join(leftovers(agents, marker=False))))
            if current == legacy_path:
                # Migrate by an atomic rename before any other write, so the catalog
                # always has exactly one valid lock and a later failure leaves it readable.
                os.replace(legacy_path, lock_path)
            changed = [a for a in actions if a["action"] in ("install", "update")]
            # Stage on the target filesystem. Restore moved folders if publishing fails.
            stage = Path(tempfile.mkdtemp(prefix=".engineering-skills-stage-", dir=agents))
            keep = None  # why staging must survive this call, when it holds the only copy of something
            try:
                # Written before anything moves: recovery reads which folders this install created.
                (stage / "plan.json").write_text(json.dumps(actions, indent=2) + "\n", encoding="utf-8")
                for action in changed:
                    name = action["skill"]
                    for relative, (data, mode) in packages[name].items():
                        path = stage / "new" / name / relative
                        path.parent.mkdir(parents=True, exist_ok=True)
                        path.write_bytes(data)
                        path.chmod(mode)
                staged_lock = stage / "lock.json"
                staged_lock.write_bytes(lock_data)
                moved, published = [], []

                def late_edits():
                    # An editor that already had a file open can save into a copy after it was set aside
                    # and checked. Cleanup would delete that save, so look once more before it runs.
                    edited = [dest.name for backup, dest in moved if not still(backup, planned_against[dest.name])]
                    return (f"{', '.join(edited)} changed after it was set aside; the install is complete and "
                            f"that copy is kept in {stage / 'old'}") if edited else None

                # From the first move until the copies set aside have been checked, any exit that
                # does not say otherwise leaves staging in place.
                keep = f"the install was interrupted; previous packages are kept in {stage}"
                try:
                    for action in changed:
                        name = action["skill"]
                        dest = destination / name
                        if dest.exists() or dest.is_symlink():
                            if planned_against[name] is None:
                                raise ValueError(f"{name}: a folder appeared at {dest} during this install")
                            backup = stage / "old" / name
                            backup.parent.mkdir(parents=True, exist_ok=True)
                            moved.append((backup, dest))
                            dest.rename(backup)
                            # The lock does not change when someone edits a package, so compare the copy
                            # that actually moved with the one the plan was checked against.
                            if not still(backup, planned_against[name]):
                                raise ValueError(f"{name}: the installed copy changed during this install")
                        staged = stage / "new" / name
                        published.append((staged, dest))
                        staged.rename(dest)
                    for name in records:
                        if hashes(snapshot(destination / name, ignore_caches=False)) != records[name]["files"]:
                            raise ValueError(f"Installed hashes do not match: {name}")
                    os.replace(staged_lock, lock_path)
                except BaseException:
                    # Also runs on Ctrl-C. Staging holds previous packages, and during rollback it
                    # takes custody of published copies, so it is kept unless the install committed
                    # or rollback ran to the end and nothing in it is the only copy of an edit.
                    keep = f"rollback did not finish; previous and withdrawn packages are kept in {stage}"
                    if lock_path.is_file() and lock_path.read_bytes() == lock_data:
                        keep = late_edits()
                        raise
                    changed = []
                    for staged, dest in reversed(published):
                        # Take back a destination only when the staged copy really moved there;
                        # otherwise the folder belongs to someone else.
                        if not staged.exists() and dest.exists():
                            withdrawn = stage / "withdrawn" / dest.name
                            withdrawn.parent.mkdir(parents=True, exist_ok=True)
                            dest.rename(withdrawn)
                            # Someone may have saved into the new copy after it was published.
                            if not still(withdrawn, hashes(packages[dest.name])):
                                changed.append(dest.name)
                    occupied = []
                    for backup, dest in reversed(moved):
                        # lexists: a folder swapped for a link is still someone's entry, even if the
                        # link dangles from inside staging.
                        if not os.path.lexists(backup):
                            continue
                        if os.path.lexists(dest):
                            occupied.append(dest.name)
                            continue
                        try:
                            if os.path.islink(backup):
                                os.symlink(os.readlink(backup), dest)
                                os.unlink(backup)
                            elif not os.path.isdir(backup):
                                os.link(backup, dest)
                                os.unlink(backup)
                            else:
                                backup.rename(dest)
                        except FileExistsError:
                            occupied.append(dest.name)
                    notes = []
                    if changed:
                        notes.append(f"{', '.join(changed)} changed after it was published; that copy is kept in "
                                     f"{stage / 'withdrawn'}")
                    if occupied:
                        notes.append(f"{', '.join(occupied)} was not restored because its path in {destination} is "
                                     f"occupied; previous copy is kept in {stage / 'old'}")
                    keep = "; ".join(notes) or None
                    raise
                keep = late_edits()
            finally:
                if keep:
                    print(f"bootstrap: {keep}", file=sys.stderr)
                else:
                    # Recovery trusts plan.json, so withdraw it first: a cleanup that stops partway
                    # must not leave a plan beside a staging directory that no longer shows what moved.
                    try:
                        with contextlib.suppress(FileNotFoundError):
                            os.unlink(stage / "plan.json")
                        shutil.rmtree(stage)
                    except OSError as error:
                        cleanup_error = f"could not clean up {stage}; it is left as it was: {error}"
                        print(f"bootstrap: {cleanup_error}", file=sys.stderr)
    if apply:
        report["lock"] = str(lock_path)
        if cleanup_error is not None:
            report["verified"] = False
            report["cleanup_error"] = cleanup_error
            print(json.dumps(report, indent=2))
            return 2
        report["verified"] = True
    print(json.dumps(report, indent=2))
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=Path(__file__).resolve().parents[3], help="engineering-skills checkout")
    destination = parser.add_mutually_exclusive_group()
    destination.add_argument("--target", type=Path, help="existing target repository")
    destination.add_argument("--host", type=Path, help="host catalog directory; may be new when its parent exists")
    parser.add_argument("--profile", help="registry profile")
    parser.add_argument("--skill", action="append", default=[], help="select a skill; repeat to add more")
    parser.add_argument("--expect-plan", metavar="ID",
                        help="stop unless the plan matches this `plan` value from an earlier preview")
    parser.add_argument("--apply", action="store_true", help="apply the previewed selection")
    parser.add_argument("--list", action="store_true", help="list packages and profiles without writes")
    args = parser.parse_args()
    try:
        source = args.source.expanduser().resolve()
        registry = read_json(source / REGISTRY)
        if registry.get("schema_version") != 1:
            raise ValueError("Unsupported registry schema")
        if args.list:
            print(json.dumps(registry, indent=2))
            return 0
        if args.target is None and args.host is None:
            raise ValueError("--target or --host is required")
        supplied = (args.host or args.target).expanduser()
        if supplied.is_symlink():
            raise ValueError(f"Refusing symlinked destination: {supplied}")
        target = supplied.resolve()
        # A host catalog may be new: it previews as empty and is created by the apply.
        new_host = args.host is not None and not os.path.lexists(supplied) and target.parent.is_dir()
        # Compared by identity: on a case-insensitive filesystem another spelling reaches the same checkout.
        inside = any(folder.exists() and os.path.samefile(folder, source) for folder in (target, *target.parents))
        if not (target.is_dir() or new_host) or inside:
            raise ValueError("Destination must be an existing directory outside the engineering-skills checkout; "
                             "a --host directory may be new when its parent exists")
        selected = select(registry, args.profile, args.skill)
        return install(source, target, registry, selected, args.profile, args.apply, args.host is not None,
                       args.expect_plan)
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"bootstrap: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
