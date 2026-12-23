"""Observable installation behavior, using isolated temporary repositories."""

import contextlib
import hashlib
import io
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "skills/bootstrap-repo/scripts/bootstrap.py"


def load_installer():
    """Import the installer for the cases that need to interrupt it mid-apply."""
    spec = importlib.util.spec_from_file_location("bootstrap_under_test", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class BootstrapTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.target = Path(self.temp.name) / "target"
        self.target.mkdir()

    def run_bootstrap(self, *args, source=ROOT, expected=0, destination=None):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--source", str(source),
             *(destination or ("--target", str(self.target))), *args],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return json.loads(result.stdout) if result.stdout else result.stderr

    def test_preview_does_not_write(self):
        report = self.run_bootstrap("--profile", "agent-harness")
        self.assertEqual(report["mode"], "preview")
        self.assertEqual(list(self.target.iterdir()), [])
        self.assertIn("tdd", report["optional_not_selected"])

    def test_presentation_is_optional_and_installs_standalone(self):
        preview = self.run_bootstrap("--profile", "engineering")
        self.assertIn("presentation", preview["optional_not_selected"])
        report = self.run_bootstrap("--skill", "presentation", "--apply")
        self.assertTrue(report["verified"])
        catalog = self.target / ".agents"
        skills = json.loads((catalog / "skills.lock.json").read_text())["skills"]
        self.assertEqual(set(skills), {"presentation"})
        self.assertEqual(skills["presentation"]["roles"], ["actor", "reviewer"])
        references = catalog / "skills/presentation/references"
        for guide in ("sources", "storytelling", "design", "powerpoint"):
            with self.subTest(guide=guide):
                self.assertTrue((references / f"{guide}.md").is_file())
        repeat = self.run_bootstrap("--skill", "presentation")
        self.assertTrue(all(action["action"] == "unchanged" for action in repeat["actions"]))

    def test_review_loops_are_optional_and_independently_installable(self):
        preview = self.run_bootstrap("--profile", "engineering")
        for name in ("adversarial-review", "resolve-pr-feedback"):
            with self.subTest(name=name):
                self.assertIn(name, preview["optional_not_selected"])
                host = self.target / name
                host.mkdir()
                self.run_bootstrap("--skill", name, "--apply", destination=("--host", str(host)))
                lock = json.loads((host / "skills.lock.json").read_text())
                self.assertEqual(set(lock["skills"]), {name})
                policy = host / "skills" / name / "agents/openai.yaml"
                self.assertIn("allow_implicit_invocation: false", policy.read_text())

    def test_response_skill_installations_preserve_upstream_licenses(self):
        license_hashes = {
            "i-have-adhd": "8acbb618089b738404f76ac60fca1aaa995d9a87995eddf95f0b777acd7f7d2c",
            "show-me": "5f13c18ea00ea5c1384f41745feeca774079164f7f59a92e4ac0899ad217b26f",
        }
        registry = json.loads((ROOT / "skills/bootstrap-repo/references/registry.json").read_text())
        preview = self.run_bootstrap("--profile", "engineering")
        self.assertTrue(license_hashes.keys() <= set(preview["optional_not_selected"]))
        for requested in [("show-me",), ("i-have-adhd",), tuple(license_hashes)]:
            with self.subTest(requested=requested):
                host = self.target / "_".join(requested)
                host.mkdir()
                args = [arg for name in requested for arg in ("--skill", name)]
                self.run_bootstrap(*args, "--apply", destination=("--host", str(host)))
                records = json.loads((host / "skills.lock.json").read_text())["skills"]
                self.assertEqual(set(records), set(requested))
                for name, record in records.items():
                    entry = registry["skills"][name]
                    upstream = dict(registry["sources"][entry["source"]], path=entry["upstream_path"])
                    self.assertEqual(record["upstream"], upstream)
                    notice = (host / "skills" / name / "LICENSE").read_bytes()
                    self.assertEqual(hashlib.sha256(notice).hexdigest(), license_hashes[name])

    def test_apply_copies_complete_packages_and_preserves_repository(self):
        for name in ("AGENTS.md", "harness.yaml"):
            (self.target / name).write_text("existing content\n")
        report = self.run_bootstrap("--profile", "agent-harness", "--apply")
        self.assertTrue(report["verified"])
        installed = self.target / ".agents/skills"
        self.assertEqual(len(list(installed.iterdir())), 5)
        self.assertTrue((installed / "codebase-design/DEEPENING.md").is_file())
        self.assertTrue((installed / "writing-for-agents/LICENSE").is_file())
        for name in ("AGENTS.md", "harness.yaml"):
            self.assertEqual((self.target / name).read_text(), "existing content\n")
        lock = json.loads((self.target / ".agents/skills.lock.json").read_text())
        self.assertEqual(lock["skills"]["retro"]["upstream"]["revision"],
                         "49dd158d1076134a641b33efb035946536778336")

    def test_dependencies_and_idempotent_repeat(self):
        self.run_bootstrap("--skill", "tdd", "--apply")
        self.assertTrue((self.target / ".agents/skills/codebase-design/SKILL.md").is_file())
        report = self.run_bootstrap("--skill", "tdd", "--apply")
        self.assertTrue(all(a["action"] == "unchanged" for a in report["actions"]))

    def test_simplification_is_optional_and_installs_as_an_actor_package(self):
        report = self.run_bootstrap("--profile", "agent-harness", "--apply")
        self.assertIn("diff-simplification", report["optional_not_selected"])
        package = self.target / ".agents/skills/diff-simplification"
        self.assertFalse(package.exists())
        report = self.run_bootstrap("--skill", "diff-simplification", "--apply")
        self.assertTrue(report["verified"])
        self.assertEqual((package / "references/sources.md").read_bytes(),
                         (ROOT / "skills/diff-simplification/references/sources.md").read_bytes())
        lock = json.loads((self.target / ".agents/skills.lock.json").read_text())
        self.assertEqual(lock["skills"]["diff-simplification"]["roles"], ["actor"])
        self.assertEqual(lock["skills"]["diff-simplification"]["dependencies"], [])

    def test_host_catalog_is_locked_and_includes_selection_metadata(self):
        host = Path(self.temp.name) / "host"
        host.mkdir()
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--source", str(ROOT), "--host", str(host),
             "--skill", "tdd", "--apply"], capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["catalog"], "host")
        self.assertTrue((host / "skills/tdd/SKILL.md").is_file())
        self.assertFalse((host / ".agents").exists())
        lock = json.loads((host / "skills.lock.json").read_text())
        self.assertEqual(lock["skills"]["tdd"]["dependencies"], ["codebase-design"])
        self.assertEqual(lock["skills"]["tdd"]["roles"], ["actor"])
        self.assertIn("test", lock["skills"]["tdd"]["cues"])

    def test_partial_legacy_upgrade_fails_before_writes_then_explicit_upgrade_succeeds(self):
        for host in (False, True):
            with self.subTest(host=host):
                target = Path(self.temp.name) / ("host-upgrade" if host else "project-upgrade")
                target.mkdir()
                command = [sys.executable, str(SCRIPT), "--source", str(ROOT),
                           "--host" if host else "--target", str(target)]
                subprocess.run(command + ["--skill", "tdd", "--apply"], check=True,
                               capture_output=True)
                base = target if host else target / ".agents"
                lock_path = base / "skills.lock.json"
                lock = json.loads(lock_path.read_text())
                for field in ("roles", "use_when", "cues"):
                    del lock["skills"]["tdd"][field]
                lock_path.write_text(json.dumps(lock))
                before = lock_path.read_bytes()
                for mode in ([], ["--apply"]):
                    result = subprocess.run(command + ["--skill", "diff-simplification"] + mode,
                                            capture_output=True, text=True)
                    self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
                    self.assertIn("--skill tdd", result.stdout + result.stderr)
                    self.assertEqual(lock_path.read_bytes(), before)
                    self.assertFalse((base / "skills/diff-simplification").exists())
                result = subprocess.run(command + ["--skill", "tdd", "--skill",
                                         "diff-simplification", "--apply"],
                                        capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertTrue(json.loads(result.stdout)["verified"])
                upgraded = json.loads(lock_path.read_text())
                self.assertEqual(upgraded["skills"]["tdd"]["roles"], ["actor"])

    def test_invalid_retained_metadata_blocks_new_install(self):
        self.run_bootstrap("--skill", "tdd", "--apply")
        lock_path = self.target / ".agents/skills.lock.json"
        original = json.loads(lock_path.read_text())
        for field, value in (("roles", []), ("roles", ["administrator"]),
                             ("use_when", " "), ("cues", [""]),
                             ("dependencies", ["not-installed"]),
                             ("version", " "), ("upstream", "elsewhere"),
                             ("upstream", None)):
            with self.subTest(field=field, value=value):
                lock = json.loads(json.dumps(original))
                lock["skills"]["tdd"][field] = value
                lock_path.write_text(json.dumps(lock))
                before = lock_path.read_bytes()
                self.run_bootstrap("--skill", "diff-simplification", "--apply", expected=2)
                self.assertEqual(lock_path.read_bytes(), before)
                self.assertFalse((self.target / ".agents/skills/diff-simplification").exists())

    def test_damaged_retained_package_blocks_new_install(self):
        self.run_bootstrap("--skill", "tdd", "--apply")
        path = self.target / ".agents/skills/tdd/SKILL.md"
        path.write_text(path.read_text() + "\nLocal instruction.\n")
        lock_path = self.target / ".agents/skills.lock.json"
        before = lock_path.read_bytes()
        report = self.run_bootstrap("--skill", "diff-simplification", "--apply", expected=2)
        self.assertIn("tdd", str(report))
        self.assertEqual(lock_path.read_bytes(), before)
        self.assertFalse((self.target / ".agents/skills/diff-simplification").exists())

    def test_local_edit_blocks_entire_selection(self):
        self.run_bootstrap("--skill", "handoff", "--apply")
        path = self.target / ".agents/skills/handoff/SKILL.md"
        path.write_text(path.read_text() + "\nLocal instruction.\n")
        lock = (self.target / ".agents/skills.lock.json").read_bytes()
        report = self.run_bootstrap("--profile", "agent-harness", "--apply", expected=2)
        self.assertIn("local edits", report["conflicts"][0])
        self.assertFalse((self.target / ".agents/skills/retro").exists())
        self.assertTrue(path.read_text().endswith("Local instruction.\n"))
        self.assertEqual((self.target / ".agents/skills.lock.json").read_bytes(), lock)

    def test_unmanaged_conflict_is_preserved(self):
        path = self.target / ".agents/skills/handoff"
        path.mkdir(parents=True)
        (path / "SKILL.md").write_text("my existing skill\n")
        report = self.run_bootstrap("--skill", "handoff", "--apply", expected=2)
        self.assertIn("not managed", report["conflicts"][0])
        self.assertEqual((path / "SKILL.md").read_text(), "my existing skill\n")
        self.assertFalse((self.target / ".agents/skills.lock.json").exists())

    def test_symlink_destination_is_rejected(self):
        outside = Path(self.temp.name) / "outside"
        outside.mkdir()
        (self.target / ".agents").symlink_to(outside, target_is_directory=True)
        error = self.run_bootstrap("--skill", "handoff", "--apply", expected=2)
        self.assertIn("symlinked", error)
        self.assertEqual(list(outside.iterdir()), [])

    def test_symlinked_destination_argument_is_rejected(self):
        for flag in ("--target", "--host"):
            with self.subTest(flag=flag):
                link = Path(self.temp.name) / ("link" + flag)
                link.symlink_to(self.target, target_is_directory=True)
                error = self.run_bootstrap("--skill", "handoff", "--apply", expected=2,
                                           destination=(flag, str(link)))
                self.assertIn("symlinked destination", error)
                self.assertEqual(list(self.target.iterdir()), [])

    def test_destination_inside_source_checkout_is_rejected(self):
        source = Path(self.temp.name) / "source"
        shutil.copytree(ROOT / "skills", source / "skills")
        inside = source / "skills" / "handoff"
        before = sorted(p.name for p in inside.iterdir())
        error = self.run_bootstrap("--skill", "retro", "--apply", source=source, expected=2,
                                   destination=("--host", str(inside)))
        self.assertIn("outside the engineering-skills checkout", error)
        self.assertEqual(sorted(p.name for p in inside.iterdir()), before)

    @unittest.skipIf(not hasattr(os, "geteuid") or os.geteuid() == 0, "needs an unprivileged POSIX user")
    def test_unreadable_source_directory_fails_instead_of_hashing_a_partial_package(self):
        source = Path(self.temp.name) / "source"
        shutil.copytree(ROOT / "skills", source / "skills")
        hidden = source / "skills/handoff/references-under-test"
        hidden.mkdir()
        (hidden / "note.md").write_text("part of the package\n")
        hidden.chmod(0)
        self.addCleanup(hidden.chmod, 0o700)
        self.run_bootstrap("--skill", "handoff", "--apply", source=source, expected=2)
        self.assertEqual(list(self.target.iterdir()), [])

    def test_identical_unmanaged_copy_is_adopted_into_the_lock(self):
        shutil.copytree(ROOT / "skills/handoff", self.target / ".agents/skills/handoff")
        report = self.run_bootstrap("--skill", "handoff", "--apply")
        self.assertEqual(report["actions"][0]["action"], "adopt-identical")
        lock = json.loads((self.target / ".agents/skills.lock.json").read_text())
        self.assertIn("handoff", lock["skills"])

    def test_oversized_lock_fails_in_preview_before_any_directory_is_created(self):
        source = Path(self.temp.name) / "source"
        shutil.copytree(ROOT / "skills", source / "skills")
        path = source / "skills/bootstrap-repo/references/registry.json"
        registry = json.loads(path.read_text())
        registry["skills"]["handoff"]["use_when"] = "x" * (1024 * 1024)
        path.write_text(json.dumps(registry))
        for extra in ((), ("--apply",)):
            with self.subTest(extra=extra):
                error = self.run_bootstrap("--skill", "handoff", *extra, source=source, expected=2)
                self.assertIn("exceed 1 MiB", error)
                self.assertEqual(list(self.target.iterdir()), [])

    def test_leftover_writer_lock_blocks_apply_and_names_the_file(self):
        self.run_bootstrap("--skill", "handoff", "--apply")
        lock = (self.target / ".agents/skills.lock.json").read_bytes()
        marker = self.target / ".agents/.engineering-skills.lock"
        marker.write_text("12345")
        for extra in ((), ("--apply",)):
            with self.subTest(extra=extra):
                report = self.run_bootstrap("--skill", "retro", *extra, expected=2)
                self.assertIn(str(marker), report["conflicts"][-1])
                self.assertFalse((self.target / ".agents/skills/retro").exists())
                self.assertEqual((self.target / ".agents/skills.lock.json").read_bytes(), lock)

    def test_killed_update_is_reported_as_interrupted_alongside_the_edit_conflict(self):
        self.run_bootstrap("--skill", "handoff", "--apply")
        agents = self.target / ".agents"
        staging = agents / ".engineering-skills-stage-test/old"
        staging.mkdir(parents=True)
        (agents / "skills/handoff").rename(staging / "handoff")
        shutil.copytree(staging / "handoff", agents / "skills/handoff")
        installed = agents / "skills/handoff/SKILL.md"
        installed.write_text(installed.read_text() + "\nReplacement line.\n")
        report = self.run_bootstrap("--skill", "handoff", expected=2)
        self.assertTrue(any("local edits" in conflict for conflict in report["conflicts"]))
        self.assertTrue(any(str(staging.parent) in conflict and "was killed" in conflict
                            for conflict in report["conflicts"]))

    def test_folder_that_arrives_during_a_fresh_install_is_not_deleted_by_rollback(self):
        installer = load_installer()
        registry = json.loads((ROOT / installer.REGISTRY).read_text())
        (self.target / ".agents/skills").mkdir(parents=True)
        arrived = self.target / ".agents/skills/handoff"
        real_rename = Path.rename

        def rename_after_someone_creates_the_destination(source, destination):
            if ".engineering-skills-stage-" in str(source) and "/new/" in str(source):
                Path(destination).mkdir()
                (Path(destination) / "mine.txt").write_text("arrived after the existence check\n")
            return real_rename(source, destination)

        Path.rename = rename_after_someone_creates_the_destination
        try:
            with contextlib.redirect_stdout(None), self.assertRaises(OSError):
                installer.install(ROOT, self.target, registry, ["handoff"], None, True)
        finally:
            Path.rename = real_rename
        self.assertEqual((arrived / "mine.txt").read_text(), "arrived after the existence check\n")
        self.assertFalse((self.target / ".agents/skills.lock.json").exists())

    def test_cleanup_that_stops_partway_leaves_no_plan_for_recovery_to_trust(self):
        installer = load_installer()
        registry = json.loads((ROOT / installer.REGISTRY).read_text())
        (self.target / ".agents/skills").mkdir(parents=True)
        real_rename, real_rmtree = Path.rename, installer.shutil.rmtree

        def rename_after_someone_creates_the_destination(source, destination):
            if ".engineering-skills-stage-" in str(source) and "/new/" in str(source):
                Path(destination).mkdir()
                (Path(destination) / "mine.txt").write_text("arrived after the existence check\n")
            return real_rename(source, destination)

        def cleanup_killed_after_the_staged_packages_are_gone(stage, **_):
            real_rmtree(Path(stage) / "new")

        Path.rename = rename_after_someone_creates_the_destination
        installer.shutil.rmtree = cleanup_killed_after_the_staged_packages_are_gone
        try:
            with contextlib.redirect_stdout(None), self.assertRaises(OSError):
                installer.install(ROOT, self.target, registry, ["handoff"], None, True)
        finally:
            Path.rename, installer.shutil.rmtree = real_rename, real_rmtree
        # The folder is someone else's; with lock.json present and new/ gone, only the plan could say otherwise.
        left = sorted(p.name for stage in (self.target / ".agents").glob(".engineering-skills-stage-*")
                      for p in stage.iterdir())
        self.assertEqual(left, ["lock.json"])

    def test_unreadable_lock_during_rollback_keeps_the_previous_package(self):
        installer = load_installer()
        source = Path(self.temp.name) / "source"
        shutil.copytree(ROOT / "skills", source / "skills")
        registry = json.loads((source / installer.REGISTRY).read_text())
        self.run_bootstrap("--skill", "handoff", "--apply", source=source)
        before = (self.target / ".agents/skills/handoff/SKILL.md").read_bytes()
        package = source / "skills/handoff/SKILL.md"
        package.write_text(package.read_text() + "\nUpdated curated instruction.\n")
        lock_path = self.target / ".agents/skills.lock.json"
        real_replace, real_read = installer.os.replace, Path.read_bytes
        state = {"interrupted": False}

        def interrupted(*_):
            state["interrupted"] = True
            raise KeyboardInterrupt

        def unreadable_after_interrupt(path):
            if state["interrupted"] and Path(path) == lock_path:
                raise OSError("simulated unreadable lock")
            return real_read(path)

        installer.os.replace, Path.read_bytes = interrupted, unreadable_after_interrupt
        try:
            with contextlib.redirect_stdout(None), contextlib.redirect_stderr(None), self.assertRaises(OSError):
                installer.install(source, self.target, registry, ["handoff"], None, True)
        finally:
            installer.os.replace, Path.read_bytes = real_replace, real_read
        kept = list((self.target / ".agents").glob(".engineering-skills-stage-*/old/handoff/SKILL.md"))
        self.assertEqual([path.read_bytes() for path in kept], [before])

    def test_catalog_changed_by_another_writer_stops_before_publishing(self):
        installer = load_installer()
        registry = json.loads((ROOT / installer.REGISTRY).read_text())
        self.run_bootstrap("--skill", "handoff", "--apply")
        lock_path = self.target / ".agents/skills.lock.json"

        @contextlib.contextmanager
        def other_writer_finished_first(agents):
            # Stands in for a second install that published while this one was planning.
            lock_path.write_bytes(lock_path.read_bytes() + b"\n")
            yield

        installer.catalog_lock = other_writer_finished_first
        with contextlib.redirect_stdout(None), self.assertRaisesRegex(ValueError, "changed during this install"):
            installer.install(ROOT, self.target, registry, ["writing-for-agents", "retro"], None, True)
        self.assertFalse((self.target / ".agents/skills/retro").exists())

    def test_interrupt_while_publishing_restores_the_previous_package_and_lock(self):
        installer = load_installer()
        source = Path(self.temp.name) / "source"
        shutil.copytree(ROOT / "skills", source / "skills")
        registry = json.loads((source / installer.REGISTRY).read_text())
        self.run_bootstrap("--skill", "handoff", "--apply", source=source)
        installed = self.target / ".agents/skills/handoff/SKILL.md"
        before, lock_before = installed.read_bytes(), (self.target / ".agents/skills.lock.json").read_bytes()
        package = source / "skills/handoff/SKILL.md"
        package.write_text(package.read_text() + "\nUpdated curated instruction.\n")

        def interrupted(*_):
            raise KeyboardInterrupt

        real_replace, installer.os.replace = installer.os.replace, interrupted
        self.addCleanup(setattr, installer.os, "replace", real_replace)
        with contextlib.redirect_stdout(None), self.assertRaises(KeyboardInterrupt):
            installer.install(source, self.target, registry, ["handoff"], None, True)
        installer.os.replace = real_replace
        self.assertEqual(installed.read_bytes(), before)
        self.assertEqual((self.target / ".agents/skills.lock.json").read_bytes(), lock_before)
        self.assertEqual(sorted(p.name for p in (self.target / ".agents").iterdir()), ["skills", "skills.lock.json"])

    def test_edit_saved_while_staging_is_kept_and_reported(self):
        installer = load_installer()
        source = Path(self.temp.name) / "source"
        shutil.copytree(ROOT / "skills", source / "skills")
        registry = json.loads((source / installer.REGISTRY).read_text())
        self.run_bootstrap("--skill", "handoff", "--apply", source=source)
        installed = self.target / ".agents/skills/handoff/SKILL.md"
        lock_before = (self.target / ".agents/skills.lock.json").read_bytes()
        package = source / "skills/handoff/SKILL.md"
        package.write_text(package.read_text() + "\nUpdated curated instruction.\n")

        @contextlib.contextmanager
        def editor_saves_after_planning(agents):
            # The lock does not change when someone edits an installed package.
            installed.write_text(installed.read_text() + "\nLocal instruction.\n")
            yield

        installer.catalog_lock = editor_saves_after_planning
        with contextlib.redirect_stdout(None), self.assertRaisesRegex(ValueError, "changed during this install"):
            installer.install(source, self.target, registry, ["handoff"], None, True)
        self.assertTrue(installed.read_text().endswith("Local instruction.\n"))
        self.assertEqual((self.target / ".agents/skills.lock.json").read_bytes(), lock_before)

    def test_failed_rollback_keeps_the_previous_package_in_the_staging_directory(self):
        installer = load_installer()
        source = Path(self.temp.name) / "source"
        shutil.copytree(ROOT / "skills", source / "skills")
        registry = json.loads((source / installer.REGISTRY).read_text())
        self.run_bootstrap("--skill", "handoff", "--apply", source=source)
        before = (self.target / ".agents/skills/handoff/SKILL.md").read_bytes()
        package = source / "skills/handoff/SKILL.md"
        package.write_text(package.read_text() + "\nUpdated curated instruction.\n")

        def interrupted(*_):
            raise KeyboardInterrupt

        real_replace, real_rename = installer.os.replace, Path.rename

        def cannot_move_the_backup_home(origin, destination):
            if "/old/" in str(origin):
                raise OSError("simulated failure while restoring the previous package")
            return real_rename(origin, destination)

        installer.os.replace, Path.rename = interrupted, cannot_move_the_backup_home
        try:
            with contextlib.redirect_stdout(None), contextlib.redirect_stderr(None), self.assertRaises(OSError):
                installer.install(source, self.target, registry, ["handoff"], None, True)
        finally:
            installer.os.replace, Path.rename = real_replace, real_rename
        kept = list((self.target / ".agents").glob(".engineering-skills-stage-*/old/handoff/SKILL.md"))
        self.assertEqual([path.read_bytes() for path in kept], [before])
        plan = json.loads(kept[0].parents[2].joinpath("plan.json").read_text())
        self.assertEqual([(a["skill"], a["action"]) for a in plan], [("handoff", "update")])

    def test_staging_left_after_planning_stops_the_apply_under_the_marker(self):
        installer = load_installer()
        registry = json.loads((ROOT / installer.REGISTRY).read_text())
        self.run_bootstrap("--skill", "handoff", "--apply")
        lock_before = (self.target / ".agents/skills.lock.json").read_bytes()
        abandoned = self.target / ".agents/.engineering-skills-stage-other"
        real_lock = installer.catalog_lock

        @contextlib.contextmanager
        def other_writer_failed_first(agents):
            # Stands in for an install that failed after this one planned and kept its staging.
            abandoned.mkdir()
            with real_lock(agents):
                yield

        installer.catalog_lock = other_writer_failed_first
        with contextlib.redirect_stdout(None), self.assertRaisesRegex(ValueError, "follow the recovery steps"):
            installer.install(ROOT, self.target, registry, ["writing-for-agents", "retro"], None, True)
        self.assertFalse((self.target / ".agents/skills/retro").exists())
        self.assertEqual((self.target / ".agents/skills.lock.json").read_bytes(), lock_before)
        self.assertEqual(sorted(p.name for p in (self.target / ".agents").iterdir()),
                         [abandoned.name, "skills", "skills.lock.json"])

    def test_edit_saved_into_the_published_copy_survives_rollback(self):
        installer = load_installer()
        source = Path(self.temp.name) / "source"
        shutil.copytree(ROOT / "skills", source / "skills")
        registry = json.loads((source / installer.REGISTRY).read_text())
        self.run_bootstrap("--skill", "handoff", "--apply", source=source)
        installed = self.target / ".agents/skills/handoff/SKILL.md"
        before = installed.read_bytes()
        package = source / "skills/handoff/SKILL.md"
        package.write_text(package.read_text() + "\nUpdated curated instruction.\n")
        real_rename = Path.rename

        def rename_then_editor_saves(origin, destination):
            result = real_rename(origin, destination)
            if "/new/" in str(origin):
                installed.write_text(installed.read_text() + "\nSaved after publication.\n")
            return result

        Path.rename = rename_then_editor_saves
        try:
            with contextlib.redirect_stdout(None), contextlib.redirect_stderr(None), \
                    self.assertRaisesRegex(ValueError, "Installed hashes do not match"):
                installer.install(source, self.target, registry, ["handoff"], None, True)
        finally:
            Path.rename = real_rename
        self.assertEqual(installed.read_bytes(), before)
        kept = list((self.target / ".agents").glob(".engineering-skills-stage-*/withdrawn/handoff/SKILL.md"))
        self.assertEqual(len(kept), 1)
        self.assertTrue(kept[0].read_text().endswith("Saved after publication.\n"))

    def test_second_failure_during_rollback_keeps_the_edit_already_taken_into_staging(self):
        installer = load_installer()
        registry = json.loads((ROOT / installer.REGISTRY).read_text())
        selected = installer.select(registry, None, ["handoff", "retro"])
        edited = self.target / ".agents/skills" / selected[-1] / "SKILL.md"
        real_rename = Path.rename
        withdrawals = []

        def rename(origin, destination):
            if "/withdrawn/" in str(destination):
                withdrawals.append(destination)
                if len(withdrawals) == 2:
                    raise OSError("simulated failure withdrawing the second package")
            result = real_rename(origin, destination)
            if "/new/" in str(origin) and Path(destination).name == selected[-1]:
                edited.write_text(edited.read_text() + "\nSaved after publication.\n")
            return result

        Path.rename = rename
        try:
            with contextlib.redirect_stdout(None), contextlib.redirect_stderr(None), self.assertRaises(OSError):
                installer.install(ROOT, self.target, registry, selected, None, True)
        finally:
            Path.rename = real_rename
        kept = list((self.target / ".agents").glob(".engineering-skills-stage-*/withdrawn/%s/SKILL.md" % selected[-1]))
        self.assertEqual(len(kept), 1)
        self.assertTrue(kept[0].read_text().endswith("Saved after publication.\n"))

    def test_apply_held_to_a_preview_stops_when_another_install_changed_the_plan(self):
        source = Path(self.temp.name) / "source"
        shutil.copytree(ROOT / "skills", source / "skills")
        self.run_bootstrap("--skill", "handoff", "--apply", source=source)
        preview = self.run_bootstrap("--skill", "handoff", "--skill", "retro", source=source)
        self.assertEqual({a["skill"]: a["action"] for a in preview["actions"]}["handoff"], "unchanged")
        # Another install publishes a different handoff before this one applies.
        other = Path(self.temp.name) / "other-source"
        shutil.copytree(source, other)
        package = other / "skills/handoff/SKILL.md"
        package.write_text(package.read_text() + "\nAnother version.\n")
        self.run_bootstrap("--skill", "handoff", "--apply", source=other)
        installed = (self.target / ".agents/skills/handoff/SKILL.md").read_bytes()
        lock = (self.target / ".agents/skills.lock.json").read_bytes()
        report = self.run_bootstrap("--skill", "handoff", "--skill", "retro", "--apply",
                                    "--expect-plan", preview["plan"], source=source, expected=2)
        self.assertIn("no longer the previewed one", report["conflicts"][-1])
        self.assertEqual({a["skill"]: a["action"] for a in report["actions"]}["handoff"], "update")
        self.assertEqual((self.target / ".agents/skills/handoff/SKILL.md").read_bytes(), installed)
        self.assertEqual((self.target / ".agents/skills.lock.json").read_bytes(), lock)
        self.assertFalse((self.target / ".agents/skills/retro").exists())

    def test_apply_held_to_a_preview_keeps_a_version_another_install_published_meanwhile(self):
        old, newer = Path(self.temp.name) / "old-source", Path(self.temp.name) / "newer-source"
        for source, line in ((old, "Older version."), (newer, "Newer version.")):
            shutil.copytree(ROOT / "skills", source / "skills")
            package = source / "skills/handoff/SKILL.md"
            package.write_text(package.read_text() + f"\n{line}\n")
        self.run_bootstrap("--skill", "handoff", "--apply", source=old)
        preview = self.run_bootstrap("--skill", "handoff")
        self.run_bootstrap("--skill", "handoff", "--apply", source=newer)
        installed = (self.target / ".agents/skills/handoff/SKILL.md").read_bytes()
        # handoff is "update" in both plans; only the lock it starts from tells them apart.
        report = self.run_bootstrap("--skill", "handoff", "--apply", "--expect-plan", preview["plan"], expected=2)
        self.assertEqual([a["action"] for a in preview["actions"]], [a["action"] for a in report["actions"]])
        self.assertIn("no longer the previewed one", report["conflicts"][-1])
        self.assertEqual((self.target / ".agents/skills/handoff/SKILL.md").read_bytes(), installed)

    def test_plan_from_one_catalog_is_refused_by_another(self):
        other = Path(self.temp.name) / "other-target"
        other.mkdir()
        preview = self.run_bootstrap("--skill", "handoff")
        report = self.run_bootstrap("--skill", "handoff", "--apply", "--expect-plan", preview["plan"],
                                    destination=("--target", str(other)), expected=2)
        self.assertIn("no longer the previewed one", report["conflicts"][-1])
        self.assertEqual(list(other.iterdir()), [])

    def test_unchanged_files_with_a_rewritten_lock_record_are_flagged(self):
        source = Path(self.temp.name) / "source"
        shutil.copytree(ROOT / "skills", source / "skills")
        self.run_bootstrap("--skill", "handoff", "--apply", source=source)
        same = self.run_bootstrap("--skill", "handoff", source=source)
        self.assertEqual([(a["action"], a.get("record")) for a in same["actions"]], [("unchanged", None)])
        registry_path = source / "skills/bootstrap-repo/references/registry.json"
        registry = json.loads(registry_path.read_text())
        registry["skills"]["handoff"]["version"] = "99.0.0"
        registry_path.write_text(json.dumps(registry))
        raised = self.run_bootstrap("--skill", "handoff", source=source)
        recorded = json.loads((self.target / ".agents/skills.lock.json").read_text())["skills"]["handoff"]["version"]
        self.assertEqual([(a["action"], a.get("record")) for a in raised["actions"]],
                         [("unchanged", {"version": {"recorded": recorded, "new": "99.0.0"}})])

    def test_source_older_than_the_catalog_is_a_conflict_for_every_action(self):
        def newer_source(label, edit_files):
            source = Path(self.temp.name) / label
            shutil.copytree(ROOT / "skills", source / "skills")
            registry_path = source / "skills/bootstrap-repo/references/registry.json"
            registry = json.loads(registry_path.read_text())
            registry["skills"]["handoff"]["version"] = "9.1.0"
            registry_path.write_text(json.dumps(registry))
            if edit_files:
                package = source / "skills/handoff/SKILL.md"
                package.write_text(package.read_text() + "\nNewer instruction.\n")
            return source

        installed = self.target / ".agents/skills/handoff"
        # The checkout at ROOT is the older source in each state.
        for action, edit_files, remove_folder in (("unchanged", False, False), ("update", True, False), ("install", False, True)):
            with self.subTest(action=action):
                shutil.rmtree(self.target / ".agents", ignore_errors=True)
                self.run_bootstrap("--skill", "handoff", "--apply", source=newer_source(action, edit_files))
                if remove_folder:
                    shutil.rmtree(installed)
                files = installed.joinpath("SKILL.md").read_bytes() if installed.exists() else None
                lock = (self.target / ".agents/skills.lock.json").read_bytes()
                for extra in ((), ("--apply",)):
                    report = self.run_bootstrap("--skill", "handoff", *extra, expected=2)
                    self.assertEqual([a["action"] for a in report["actions"]], [action])
                    self.assertTrue(any("records version 9.1.0, newer than the source's" in c for c in report["conflicts"]))
                self.assertEqual((self.target / ".agents/skills.lock.json").read_bytes(), lock)
                self.assertEqual(installed.joinpath("SKILL.md").read_bytes() if installed.exists() else None, files)

    def test_null_field_the_source_omits_is_listed_as_a_change(self):
        self.run_bootstrap("--skill", "handoff", "--skill", "code-review", "--apply")
        lock_path = self.target / ".agents/skills.lock.json"
        lock = json.loads(lock_path.read_text())
        self.assertNotIn("upstream", lock["skills"]["code-review"])
        lock["skills"]["code-review"]["upstream"] = None
        lock["catalog_label"] = "kept for another tool"
        lock_path.write_text(json.dumps(lock))
        self.assertTrue(any("code-review: upstream must be an object" in c
                            for c in self.run_bootstrap("--skill", "handoff", expected=2)["conflicts"]))
        preview = self.run_bootstrap("--skill", "handoff", "--skill", "code-review")
        records = {a["skill"]: a.get("record") for a in preview["actions"]}
        self.assertEqual(records, {"handoff": None, "code-review": {"upstream": {"recorded": None}}})
        self.run_bootstrap("--skill", "handoff", "--skill", "code-review", "--apply")
        repaired = json.loads(lock_path.read_text())
        self.assertNotIn("upstream", repaired["skills"]["code-review"])
        # A top-level field this installer does not know survives the rewrite.
        self.assertEqual(repaired["catalog_label"], "kept for another tool")

    def test_record_changes_are_compared_as_json_values(self):
        self.run_bootstrap("--skill", "handoff", "--apply")
        lock_path = self.target / ".agents/skills.lock.json"
        lock = json.loads(lock_path.read_text())
        source_upstream = lock["skills"]["handoff"]["upstream"]
        for label, value in (("a string that looks like a marker", "<absent>"), ("a number where the source has text", 1)):
            with self.subTest(label):
                lock["skills"]["handoff"]["upstream"] = dict(source_upstream, path=value)
                lock_path.write_text(json.dumps(lock))
                preview = self.run_bootstrap("--skill", "handoff")
                self.assertEqual(preview["actions"][0]["record"]["upstream"]["recorded"]["path"], value)
        lock["skills"]["handoff"]["upstream"] = dict(source_upstream, adapted=1)
        source = Path(self.temp.name) / "typed-source"
        shutil.copytree(ROOT / "skills", source / "skills")
        registry_path = source / "skills/bootstrap-repo/references/registry.json"
        registry = json.loads(registry_path.read_text())
        registry["sources"][registry["skills"]["handoff"]["source"]]["adapted"] = True
        registry_path.write_text(json.dumps(registry))
        lock_path.write_text(json.dumps(lock))
        typed = self.run_bootstrap("--skill", "handoff", source=source)["actions"][0]["record"]["upstream"]
        self.assertEqual((typed["recorded"]["adapted"], typed["new"]["adapted"]), (1, True))
        self.assertIsNot(typed["recorded"]["adapted"], True)

    def test_version_and_dependencies_are_diagnosed_separately(self):
        self.run_bootstrap("--skill", "handoff", "--skill", "code-review", "--apply")
        lock_path = self.target / ".agents/skills.lock.json"
        lock = json.loads(lock_path.read_text())
        lock["skills"]["code-review"]["version"] = " "
        lock_path.write_text(json.dumps(lock))
        conflicts = self.run_bootstrap("--skill", "handoff", expected=2)["conflicts"]
        self.assertIn("code-review: invalid version", conflicts)
        self.assertFalse(any("dependencies" in conflict for conflict in conflicts))

    def test_boolean_schema_version_is_not_version_one(self):
        self.run_bootstrap("--skill", "handoff", "--apply")
        lock_path = self.target / ".agents/skills.lock.json"
        lock = json.loads(lock_path.read_text())
        lock["schema_version"] = True
        lock_path.write_text(json.dumps(lock))
        before = lock_path.read_bytes()
        self.assertIn("Unsupported or invalid installation lock", self.run_bootstrap("--skill", "handoff", "--apply", expected=2))
        self.assertEqual(lock_path.read_bytes(), before)

    def test_metadata_conflict_names_each_invalid_field(self):
        self.run_bootstrap("--skill", "handoff", "--skill", "code-review", "--apply")
        lock_path = self.target / ".agents/skills.lock.json"
        lock = json.loads(lock_path.read_text())
        del lock["skills"]["code-review"]["roles"]
        lock["skills"]["code-review"]["cues"] = ["a local cue"]
        lock_path.write_text(json.dumps(lock))
        report = self.run_bootstrap("--skill", "handoff", expected=2)
        self.assertIn("code-review: missing or invalid roles; include --skill code-review in this upgrade", report["conflicts"])
        widened = self.run_bootstrap("--skill", "handoff", "--skill", "code-review")
        record = {a["skill"]: a.get("record") for a in widened["actions"]}["code-review"]
        self.assertEqual(sorted(record), ["cues", "roles"])
        self.assertNotIn("recorded", record["roles"])
        self.assertEqual(record["cues"]["recorded"], ["a local cue"])

    def test_versions_are_compared_only_when_both_are_usable(self):
        check = load_installer().version_conflict
        for recorded in (None, 7, "", "   ", "0.2.0", "0.1.9"):
            with self.subTest(recorded=recorded):
                self.assertIsNone(check("handoff", "0.2.0", recorded))
        self.assertIsNone(check("handoff", "0.10.0", "0.9.9"))
        self.assertIn("newer than the source's 0.2.0", check("handoff", "0.2.0", "0.3.0"))
        unordered = check("handoff", "0.1.3", "0.1.3-rc.1")
        self.assertIn("cannot order them", unordered)
        self.assertNotIn("newer", unordered)
        for source_version in (None, 3, " "):
            with self.subTest(source_version=source_version), self.assertRaisesRegex(ValueError, "source registry"):
                check("handoff", source_version, "0.2.0")

    def test_invalid_source_version_is_reported_without_a_traceback(self):
        source = Path(self.temp.name) / "source"
        shutil.copytree(ROOT / "skills", source / "skills")
        self.run_bootstrap("--skill", "handoff", "--apply", source=source)
        registry_path = source / "skills/bootstrap-repo/references/registry.json"
        registry = json.loads(registry_path.read_text())
        registry["skills"]["handoff"]["version"] = 3
        registry_path.write_text(json.dumps(registry))
        error = self.run_bootstrap("--skill", "handoff", source=source, expected=2)
        self.assertEqual(error.strip(), "bootstrap: Invalid version for handoff in the source registry")

    def test_apply_held_to_its_own_preview_proceeds(self):
        preview = self.run_bootstrap("--skill", "handoff")
        report = self.run_bootstrap("--skill", "handoff", "--apply", "--expect-plan", preview["plan"])
        self.assertTrue(report["verified"])

    def older_install(self):
        """Install handoff from a source copy whose SKILL.md differs, so the checkout at ROOT updates it."""
        source = Path(self.temp.name) / "older-source"
        shutil.copytree(ROOT / "skills", source / "skills")
        package = source / "skills/handoff/SKILL.md"
        package.write_text(package.read_text() + "\nEarlier instruction.\n")
        self.run_bootstrap("--skill", "handoff", "--apply", source=source)

    def late_save(self):
        # The editor opened the file before the update; its save lands in the copy now in staging.
        for copy in (self.target / ".agents").glob(".engineering-skills-stage-*/old/handoff/SKILL.md"):
            copy.write_text(copy.read_text() + "\nSaved late.\n")

    def test_save_through_an_open_file_after_the_package_was_set_aside_is_kept(self):
        installer = load_installer()
        registry = json.loads((ROOT / installer.REGISTRY).read_text())
        self.older_install()
        real_replace = installer.os.replace

        def editor_saves_just_before_the_lock_is_published(origin, destination):
            self.late_save()
            return real_replace(origin, destination)

        installer.os.replace = editor_saves_just_before_the_lock_is_published
        self.addCleanup(setattr, installer.os, "replace", real_replace)
        errors = io.StringIO()
        with contextlib.redirect_stdout(None), contextlib.redirect_stderr(errors):
            status = installer.install(ROOT, self.target, registry, ["handoff"], None, True)
        self.assertEqual(status, 0)
        kept = list((self.target / ".agents").glob(".engineering-skills-stage-*/old/handoff/SKILL.md"))
        self.assertEqual(len(kept), 1)
        self.assertTrue(kept[0].read_text().endswith("Saved late.\n"))
        self.assertIn(str(kept[0].parents[1]), errors.getvalue())

    def test_interrupt_just_after_the_lock_is_published_keeps_a_late_save(self):
        installer = load_installer()
        registry = json.loads((ROOT / installer.REGISTRY).read_text())
        self.older_install()
        real_replace = installer.os.replace

        def save_then_publish_then_interrupt(origin, destination):
            self.late_save()
            real_replace(origin, destination)
            raise KeyboardInterrupt

        installer.os.replace = save_then_publish_then_interrupt
        self.addCleanup(setattr, installer.os, "replace", real_replace)
        with contextlib.redirect_stdout(None), contextlib.redirect_stderr(io.StringIO()), self.assertRaises(KeyboardInterrupt):
            installer.install(ROOT, self.target, registry, ["handoff"], None, True)
        kept = list((self.target / ".agents").glob(".engineering-skills-stage-*/old/handoff/SKILL.md"))
        self.assertEqual(len(kept), 1)
        self.assertTrue(kept[0].read_text().endswith("Saved late.\n"))

    def test_package_swapped_for_a_link_during_an_update_is_put_back(self):
        installer = load_installer()
        registry = json.loads((ROOT / installer.REGISTRY).read_text())
        self.older_install()
        installed = self.target / ".agents/skills/handoff"
        lock_before = (self.target / ".agents/skills.lock.json").read_bytes()
        real_lock = installer.catalog_lock

        @contextlib.contextmanager
        def dotfile_manager_switches_the_package(agents):
            shutil.rmtree(installed)
            installed.symlink_to("../../profile/handoff")  # relative, so it dangles once moved into staging
            with real_lock(agents):
                yield

        installer.catalog_lock = dotfile_manager_switches_the_package
        with contextlib.redirect_stdout(None), self.assertRaisesRegex(ValueError, "changed during this install"):
            installer.install(ROOT, self.target, registry, ["handoff"], None, True)
        self.assertEqual(os.readlink(installed), "../../profile/handoff")
        self.assertEqual((self.target / ".agents/skills.lock.json").read_bytes(), lock_before)

    @unittest.skipIf(not hasattr(os, "geteuid") or os.geteuid() == 0, "needs an unprivileged POSIX user")
    def test_apply_with_nothing_to_do_does_not_touch_the_catalog(self):
        self.run_bootstrap("--skill", "handoff", "--apply")
        lock_path = self.target / ".agents/skills.lock.json"
        before = lock_path.stat()
        agents = self.target / ".agents"
        agents.chmod(0o555)
        self.addCleanup(agents.chmod, 0o755)
        report = self.run_bootstrap("--skill", "handoff", "--apply")
        self.assertEqual((report["pending"], report["verified"]), (False, True))
        after = lock_path.stat()
        self.assertEqual((before.st_ino, before.st_mtime_ns), (after.st_ino, after.st_mtime_ns))

    def test_selected_package_whose_folder_went_missing_is_restored(self):
        self.run_bootstrap("--skill", "handoff", "--apply")
        shutil.rmtree(self.target / ".agents/skills/handoff")
        preview = self.run_bootstrap("--skill", "handoff")
        self.assertEqual((preview["actions"][0]["action"], preview["pending"]), ("install", True))
        self.assertTrue(self.run_bootstrap("--skill", "handoff", "--apply")["verified"])
        lock = json.loads((self.target / ".agents/skills.lock.json").read_text())
        installed = self.target / ".agents/skills/handoff"
        self.assertEqual({p.relative_to(installed).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                          for p in installed.rglob("*") if p.is_file()}, lock["skills"]["handoff"]["files"])

    def test_new_host_catalog_previews_as_empty_and_its_plan_is_held(self):
        host = Path(self.temp.name) / "new-host"
        destination = ("--host", str(host))
        preview = self.run_bootstrap("--skill", "handoff", destination=destination)
        self.assertEqual([a["action"] for a in preview["actions"]], ["install"])
        self.assertFalse(host.exists())
        # Another install sets the catalog up first, so the previewed plan no longer describes it.
        self.run_bootstrap("--skill", "retro", "--apply", destination=destination)
        report = self.run_bootstrap("--skill", "handoff", "--apply", "--expect-plan", preview["plan"],
                                    destination=destination, expected=2)
        self.assertIn("no longer the previewed one", report["conflicts"][-1])
        self.assertEqual(sorted(p.name for p in (host / "skills").iterdir()), ["retro", "writing-for-agents"])
        self.assertEqual(report["not_selected"], ["retro", "writing-for-agents"])
        self.assertIn("existing directory", self.run_bootstrap(
            "--skill", "handoff", destination=("--target", str(Path(self.temp.name) / "no-repo")), expected=2))

    @unittest.skipIf(not hasattr(os, "geteuid") or os.geteuid() == 0, "needs an unprivileged POSIX user")
    def test_write_access_is_checked_for_what_the_plan_moves(self):
        self.older_install()
        package = self.target / ".agents/skills/handoff"
        package.chmod(0o555)
        self.addCleanup(package.chmod, 0o755)
        lock = (self.target / ".agents/skills.lock.json").read_bytes()
        for extra in ((), ("--apply",)):
            report = self.run_bootstrap("--skill", "handoff", *extra, expected=2)
            self.assertIn(f"{package.resolve()}: is not writable", report["conflicts"])
        self.assertEqual((self.target / ".agents/skills.lock.json").read_bytes(), lock)
        # A plan that leaves the folder where it is needs only the catalog directory.
        self.assertEqual(self.run_bootstrap("--skill", "retro")["conflicts"], [])

    @unittest.skipIf(not hasattr(os, "geteuid") or os.geteuid() == 0, "needs an unprivileged POSIX user")
    def test_adopting_an_identical_folder_needs_no_write_access_to_the_skills_folder(self):
        skills = self.target / ".agents/skills"
        skills.mkdir(parents=True)
        shutil.copytree(ROOT / "skills/handoff", skills / "handoff")
        skills.chmod(0o555)
        self.addCleanup(skills.chmod, 0o755)
        report = self.run_bootstrap("--skill", "handoff", "--apply")
        self.assertEqual(([a["action"] for a in report["actions"]], report["verified"]), (["adopt-identical"], True))

    def test_unknown_skill_does_not_write(self):
        self.run_bootstrap("--skill", "../../escape", "--apply", expected=2)
        self.assertEqual(list(self.target.iterdir()), [])

    def test_update_unchanged_managed_copy_and_keep_unselected_skills(self):
        source = Path(self.temp.name) / "source"
        shutil.copytree(ROOT / "skills", source / "skills")
        self.run_bootstrap("--skill", "handoff", "--skill", "retro", "--apply", source=source)
        package = source / "skills/handoff/SKILL.md"
        package.write_text(package.read_text() + "\nUpdated curated instruction.\n")
        report = self.run_bootstrap("--skill", "handoff", "--apply", source=source)
        self.assertEqual(report["actions"][0]["action"], "update")
        self.assertEqual((self.target / ".agents/skills/handoff/SKILL.md").read_bytes(), package.read_bytes())
        self.assertTrue((self.target / ".agents/skills/retro/SKILL.md").is_file())

    def test_cyclic_dependency_does_not_write(self):
        source = Path(self.temp.name) / "source"
        shutil.copytree(ROOT / "skills", source / "skills")
        path = source / "skills/bootstrap-repo/references/registry.json"
        registry = json.loads(path.read_text())
        registry["skills"]["codebase-design"]["dependencies"] = ["tdd"]
        path.write_text(json.dumps(registry))
        error = self.run_bootstrap("--skill", "tdd", "--apply", source=source, expected=2)
        self.assertIn("Cyclic", error)
        self.assertEqual(list(self.target.iterdir()), [])

    def test_duplicate_name_in_another_folder_does_not_write(self):
        path = self.target / ".agents/skills/custom-handoff"
        path.mkdir(parents=True)
        (path / "SKILL.md").write_text("---\nname: handoff\ndescription: custom\n---\n")
        report = self.run_bootstrap("--skill", "handoff", "--apply", expected=2)
        self.assertIn("Duplicate", report["conflicts"][0])
        self.assertFalse((self.target / ".agents/skills/handoff").exists())

    def test_unrelated_nonstandard_folder_is_preserved(self):
        path = self.target / ".agents/skills/custom"
        path.mkdir(parents=True)
        (path / "SKILL.md").write_text("existing nonstandard instructions\n")
        self.run_bootstrap("--skill", "handoff", "--apply")
        self.assertEqual((path / "SKILL.md").read_text(), "existing nonstandard instructions\n")

    def test_source_symlink_does_not_escape_or_write(self):
        source = Path(self.temp.name) / "source"
        shutil.copytree(ROOT / "skills", source / "skills")
        (source / "skills/handoff/linked.txt").symlink_to(self.target / "missing")
        error = self.run_bootstrap("--skill", "handoff", "--apply", source=source, expected=2)
        self.assertIn("regular skill file", error)
        self.assertEqual(list(self.target.iterdir()), [])

    def test_unknown_lock_numbers_reject_overflow_and_precision_loss(self):
        self.run_bootstrap("--skill", "handoff", "--apply")
        lock_path = self.target / ".agents/skills.lock.json"
        base = lock_path.read_text(encoding="utf-8")
        # Finite exact floats in unknown top-level metadata survive unchanged.
        good = json.loads(base)
        good["x-rate"] = 1.5
        good["x-bound"] = 9007199254740992.0
        lock_path.write_text(json.dumps(good), encoding="utf-8")
        self.assertTrue(self.run_bootstrap("--skill", "handoff", "--apply")["verified"])
        kept = json.loads(lock_path.read_text(encoding="utf-8"))
        self.assertEqual((kept["x-rate"], kept["x-bound"]), (1.5, 9007199254740992.0))
        # Overflow, precision loss, underflow, and non-standard JSON constants are rejected before writing.
        for label, raw_value in (
            ("overflow", "1e400"),
            ("precision loss", "9007199254740993.0"),
            ("underflow", "1e-400"),
            ("infinity constant", "Infinity"),
            ("nan constant", "NaN"),
        ):
            with self.subTest(label):
                payload = base.rstrip()[:-1] + f', "x-rate": {raw_value}}}\n'
                lock_path.write_text(payload, encoding="utf-8")
                before = lock_path.read_bytes()
                for extra in ((), ("--apply",)):
                    error = self.run_bootstrap("--skill", "handoff", *extra, expected=2)
                    self.assertIn("bootstrap:", error)
                self.assertEqual(lock_path.read_bytes(), before)

    def test_cleanup_failure_after_commit_is_reported_and_not_verified(self):
        installer = load_installer()
        registry = json.loads((ROOT / installer.REGISTRY).read_text())
        real_rmtree = installer.shutil.rmtree

        def failing_rmtree(stage, **_):
            raise OSError("simulated immutable file")

        installer.shutil.rmtree = failing_rmtree
        self.addCleanup(setattr, installer.shutil, "rmtree", real_rmtree)
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            status = installer.install(ROOT, self.target, registry, ["handoff"], None, True)
        self.assertEqual(status, 2)
        report = json.loads(out.getvalue())
        self.assertFalse(report["verified"])
        self.assertIn("could not clean up", report["cleanup_error"])
        self.assertIn("could not clean up", err.getvalue())
        self.assertTrue((self.target / ".agents/skills.lock.json").is_file())
        # Next preview surfaces the leftover staging directory.
        next_preview = self.run_bootstrap("--skill", "handoff", expected=2)
        self.assertTrue(any(".engineering-skills-stage-" in c for c in next_preview["conflicts"]))

    def test_rollback_preserves_file_arriving_at_vacated_package_path(self):
        installer = load_installer()
        source = Path(self.temp.name) / "older-source"
        shutil.copytree(ROOT / "skills", source / "skills")
        pkg = source / "skills/handoff/SKILL.md"
        pkg.write_text(pkg.read_text() + "\nEarlier instruction.\n")
        self.run_bootstrap("--skill", "handoff", "--apply", source=source)
        registry = json.loads((ROOT / installer.REGISTRY).read_text())
        installed = self.target / ".agents/skills/handoff"
        lock_before = (self.target / ".agents/skills.lock.json").read_bytes()
        real_lock, real_snapshot = installer.catalog_lock, installer.snapshot

        @contextlib.contextmanager
        def swap_to_symlink(agents):
            shutil.rmtree(installed)
            installed.symlink_to("../../profile/handoff")
            with real_lock(agents):
                yield

        def arrive_during_backup_check(root, ignore_caches=True):
            if ".engineering-skills-stage-" in str(root) and "/old/handoff" in str(root):
                installed.write_text("arrived during rollback\n")
            return real_snapshot(root, ignore_caches=ignore_caches)

        installer.catalog_lock = swap_to_symlink
        installer.snapshot = arrive_during_backup_check
        self.addCleanup(setattr, installer, "catalog_lock", real_lock)
        self.addCleanup(setattr, installer, "snapshot", real_snapshot)
        err = io.StringIO()
        with contextlib.redirect_stdout(None), contextlib.redirect_stderr(err), self.assertRaises(ValueError):
            installer.install(ROOT, self.target, registry, ["handoff"], None, True)
        self.assertEqual(installed.read_text(), "arrived during rollback\n")
        stages = list((self.target / ".agents").glob(".engineering-skills-stage-*"))
        self.assertEqual(len(stages), 1)
        backup = stages[0] / "old/handoff"
        self.assertTrue(os.path.lexists(backup))
        self.assertEqual(os.readlink(backup), "../../profile/handoff")
        self.assertIn("occupied", err.getvalue())
        self.assertEqual((self.target / ".agents/skills.lock.json").read_bytes(), lock_before)

    def test_skills_directory_swapped_for_symlink_under_lock_is_refused(self):
        installer = load_installer()
        source = Path(self.temp.name) / "older-source"
        shutil.copytree(ROOT / "skills", source / "skills")
        pkg = source / "skills/handoff/SKILL.md"
        pkg.write_text(pkg.read_text() + "\nEarlier instruction.\n")
        cat1, cat2 = Path(self.temp.name) / "cat1", Path(self.temp.name) / "cat2"
        cat1.mkdir(); cat2.mkdir()
        self.run_bootstrap("--skill", "handoff", "--apply", source=source, destination=("--host", str(cat1)))
        self.run_bootstrap("--skill", "handoff", "--apply", source=source, destination=("--host", str(cat2)))
        cat1_lock_before = (cat1 / "skills.lock.json").read_bytes()
        cat2_lock_before = (cat2 / "skills.lock.json").read_bytes()
        cat2_skill_before = (cat2 / "skills/handoff/SKILL.md").read_bytes()
        registry = json.loads((ROOT / installer.REGISTRY).read_text())
        real_lock = installer.catalog_lock

        @contextlib.contextmanager
        def swap_skills_to_cat2(agents):
            shutil.rmtree(cat1 / "skills")
            (cat1 / "skills").symlink_to(cat2 / "skills")
            with real_lock(agents):
                yield

        installer.catalog_lock = swap_skills_to_cat2
        self.addCleanup(setattr, installer, "catalog_lock", real_lock)
        with contextlib.redirect_stdout(None), self.assertRaisesRegex(ValueError, "symlinked"):
            installer.install(ROOT, cat1, registry, ["handoff"], None, True, host=True)
        self.assertEqual((cat1 / "skills.lock.json").read_bytes(), cat1_lock_before)
        self.assertEqual((cat2 / "skills.lock.json").read_bytes(), cat2_lock_before)
        self.assertEqual((cat2 / "skills/handoff/SKILL.md").read_bytes(), cat2_skill_before)

    def test_every_skill_folder_is_registered_and_installs_cleanly(self):
        registry = json.loads((ROOT / "skills/bootstrap-repo/references/registry.json").read_text())
        disk_skills = {p.name for p in (ROOT / "skills").iterdir() if p.is_dir()}
        self.assertEqual(set(registry["skills"]), disk_skills)
        args = [item for name in sorted(disk_skills) for item in ("--skill", name)]
        report = self.run_bootstrap(*args, "--apply")
        self.assertTrue(report["verified"])
        installed = {p.name for p in (self.target / ".agents/skills").iterdir() if p.is_dir()}
        self.assertEqual(installed, disk_skills)


if __name__ == "__main__":
    unittest.main()
