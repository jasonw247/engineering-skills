"""Observable behavior of the user-account setup tool, using a temporary home directory."""

import contextlib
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
SCRIPT = ROOT / "tools/global_setup.py"
IMPORT = "@~/.agents/AGENTS.md"


def load_tool():
    spec = importlib.util.spec_from_file_location("global_setup_under_test", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def tree(root):
    """Every path under root with its link target or content, to compare before and after."""
    state = {}
    for path in sorted(root.rglob("*")):
        key = str(path.relative_to(root))
        if path.is_symlink():
            state[key] = "link:" + os.readlink(path)
        elif path.is_file():
            state[key] = path.read_bytes()
        else:
            state[key] = "dir"
    return state


@unittest.skipIf(os.name == "nt", "host wiring uses symlinks")
class GlobalSetupTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.home = Path(self.temp.name).resolve() / "home"
        for host in (".claude", ".codex", ".copilot"):
            (self.home / host).mkdir(parents=True)
        self.manifest = Path(self.temp.name) / "setup.json"
        self.edit_manifest(lambda m: m.__setitem__("skills", ["handoff", "retro"]),
                           source=ROOT / "tools/global-setup.json")

    def edit_manifest(self, change, source=None):
        manifest = json.loads((source or self.manifest).read_text())
        change(manifest)
        self.manifest.write_text(json.dumps(manifest))

    def run_setup(self, *args, expected=0):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--manifest", str(self.manifest), "--user-home", str(self.home), *args],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return json.loads(result.stdout) if result.stdout else result.stderr

    def actions(self, report):
        return {item["path"].replace(str(self.home), "~"): item["action"] for item in report["actions"]}

    def assert_blocked_without_writes(self, text, *args):
        before = tree(self.home)
        report = self.run_setup(*args, "--apply", expected=2)
        self.assertIn(text, json.dumps(report) if isinstance(report, dict) else report)
        self.assertEqual(tree(self.home), before)

    # Installation

    def test_preview_writes_nothing_and_lists_every_change(self):
        before = tree(self.home)
        actions = self.actions(self.run_setup())
        self.assertEqual(tree(self.home), before)
        self.assertEqual(actions["~/.agents"], "mkdir")
        self.assertEqual(actions["~/.agents/skills/handoff"], "install")
        # retro depends on writing-for-agents, which the manifest does not name.
        self.assertEqual(actions["~/.agents/skills/writing-for-agents"], "install")
        self.assertEqual(actions["~/.claude/CLAUDE.md"], "create-import")
        self.assertEqual(actions["~/.claude/skills/writing-for-agents"], "link")
        self.assertEqual(actions["~/.codex/AGENTS.md"], "link")
        self.assertEqual(actions["~/.agents/skills"], "ok")

    def test_apply_wires_every_host_to_one_catalog(self):
        report = self.run_setup("--apply")
        self.assertTrue(report["verified"])
        instructions = self.home / ".agents/AGENTS.md"
        self.assertEqual(instructions.read_bytes(), (ROOT / "tools/global-AGENTS.md").read_bytes())
        self.assertEqual((self.home / ".claude/CLAUDE.md").read_text(), IMPORT + "\n")
        for link in (".codex/AGENTS.md", ".copilot/copilot-instructions.md"):
            self.assertEqual((self.home / link).resolve(), instructions.resolve())
        for name in ("handoff", "retro", "writing-for-agents"):
            link = self.home / ".claude/skills" / name
            self.assertTrue(link.is_symlink())
            self.assertTrue((link / "SKILL.md").is_file())
        lock = json.loads((self.home / ".agents/skills.lock.json").read_text())
        self.assertEqual(sorted(lock["skills"]), ["handoff", "retro", "writing-for-agents"])

    def test_second_apply_changes_nothing_and_rewrites_no_file(self):
        self.run_setup("--apply")
        before = tree(self.home)
        stamps = {path: path.stat().st_mtime_ns for path in (
            self.home / ".agents/skills.lock.json", self.home / ".local/state/engineering-skills/global-setup.json")}
        report = self.run_setup("--apply")
        self.assertTrue(report["verified"])
        self.assertTrue(all(item["action"] in ("ok", "keep") for item in report["actions"]), report["actions"])
        self.assertEqual(tree(self.home), before)
        self.assertEqual({path: path.stat().st_mtime_ns for path in stamps}, stamps)

    def test_skill_dropped_from_the_manifest_stays_installed(self):
        self.run_setup("--apply")
        self.edit_manifest(lambda m: m.__setitem__("skills", ["handoff"]))
        report = self.run_setup("--apply")
        self.assertTrue(report["verified"])
        # Selection is additive: this tool never removes a package.
        self.assertTrue((self.home / ".agents/skills/retro/SKILL.md").is_file())
        self.assertTrue((self.home / ".claude/skills/retro").is_symlink())

    def test_link_the_user_replaced_is_not_planned_for_cleanup(self):
        self.run_setup("--apply")
        mine = self.home / ".claude/skills/retro"
        mine.unlink()
        mine.mkdir()
        (mine / "SKILL.md").write_text("my own retro\n")
        # Removing the package by hand makes its recorded link a cleanup candidate.
        shutil.rmtree(self.home / ".agents/skills/retro")
        self.edit_manifest(lambda m: m.__setitem__("skills", []))
        self.assertNotIn("~/.claude/skills/retro", self.actions(self.run_setup()))
        self.assertTrue(self.run_setup("--apply")["verified"])
        self.assertEqual((mine / "SKILL.md").read_text(), "my own retro\n")

    def test_existing_instructions_and_claude_file_keep_their_content(self):
        (self.home / ".agents").mkdir()
        (self.home / ".agents/AGENTS.md").write_text("my rules\n")
        (self.home / ".claude/CLAUDE.md").write_text("# Mine\n\nKeep this.\n")
        self.run_setup("--apply")
        self.run_setup("--apply")
        self.assertEqual((self.home / ".agents/AGENTS.md").read_text(), "my rules\n")
        self.assertEqual((self.home / ".claude/CLAUDE.md").read_text(), IMPORT + "\n\n# Mine\n\nKeep this.\n")

    def test_missing_host_directory_is_skipped_unless_requested(self):
        shutil.rmtree(self.home / ".copilot")
        report = self.run_setup("--apply")
        self.assertTrue(report["verified"])
        self.assertFalse((self.home / ".copilot").exists())
        self.assertEqual(self.actions(report)["~/.copilot/copilot-instructions.md"], "skip")
        self.run_setup("--host", "copilot", "--host", "copilot", "--apply")
        self.assertTrue((self.home / ".copilot/copilot-instructions.md").is_symlink())

    def test_hand_copied_skill_is_linked_and_a_deleted_one_is_unlinked(self):
        self.run_setup("--apply")
        vendored = self.home / ".agents/skills/vendored-skill"
        vendored.mkdir()
        (vendored / "SKILL.md").write_text("---\nname: vendored-skill\ndescription: test\n---\nBody.\n")
        self.run_setup("--apply")
        link = self.home / ".claude/skills/vendored-skill"
        self.assertTrue(link.is_symlink())
        shutil.rmtree(vendored)
        report = self.run_setup("--apply")
        self.assertTrue(report["verified"])
        self.assertFalse(link.is_symlink())

    def test_empty_selection_still_wires_instructions_and_hand_copied_skills(self):
        self.edit_manifest(lambda m: m.__setitem__("skills", []))
        vendored = self.home / ".agents/skills/vendored-skill"
        vendored.mkdir(parents=True)
        (vendored / "SKILL.md").write_text("---\nname: vendored-skill\ndescription: test\n---\nBody.\n")
        report = self.run_setup("--apply")
        self.assertTrue(report["verified"])
        self.assertTrue((self.home / ".claude/skills/vendored-skill").is_symlink())
        self.assertTrue((self.home / ".codex/AGENTS.md").is_symlink())

    def test_symlinked_catalog_directory_is_supported(self):
        dotfiles = Path(self.temp.name) / "dotfiles-agents"
        dotfiles.mkdir()
        (self.home / ".agents").symlink_to(dotfiles, target_is_directory=True)
        report = self.run_setup("--apply")
        self.assertTrue(report["verified"])
        self.assertTrue((dotfiles / "skills/handoff/SKILL.md").is_file())
        self.assertEqual(os.readlink(self.home / ".claude/skills/handoff"), str(self.home / ".agents/skills/handoff"))

    def test_relocated_catalog_links_the_native_skills_directory(self):
        self.edit_manifest(lambda m: m.__setitem__("catalog", "~/portable"))
        report = self.run_setup("--apply")
        self.assertTrue(report["verified"])
        # Codex and Copilot CLI read ~/.agents/skills, so it must lead to the relocated catalog.
        self.assertTrue((self.home / ".agents/skills/handoff/SKILL.md").is_file())
        self.assertEqual(os.readlink(self.home / ".agents/skills"), str(self.home / "portable/skills"))
        self.assertEqual((self.home / ".claude/CLAUDE.md").read_text(), "@~/portable/AGENTS.md\n")

    def test_relocated_catalog_conflicts_with_an_existing_native_skills_directory(self):
        self.edit_manifest(lambda m: m.__setitem__("catalog", "~/portable"))
        (self.home / ".agents/skills/mine").mkdir(parents=True)
        self.assert_blocked_without_writes("not the catalog's skills directory")

    def test_copied_manifest_uses_the_bundled_starter(self):
        elsewhere = Path(self.temp.name) / "dotfiles"
        elsewhere.mkdir()
        shutil.copyfile(ROOT / "tools/global-setup.json", elsewhere / "setup.json")
        self.manifest = elsewhere / "setup.json"
        self.edit_manifest(lambda m: m.__setitem__("skills", ["handoff"]))
        self.assertTrue(self.run_setup("--apply")["verified"])
        self.assertEqual((self.home / ".agents/AGENTS.md").read_bytes(), (ROOT / "tools/global-AGENTS.md").read_bytes())

    # Lock upkeep and swapping skills out

    def test_stale_lock_metadata_and_legacy_lock_name_are_refreshed(self):
        self.run_setup("--apply")
        lock_path = self.home / ".agents/skills.lock.json"
        current = json.loads(lock_path.read_text())
        stale = json.loads(lock_path.read_text())
        stale["skills"]["handoff"]["version"] = "0.0.0"
        lock_path.write_text(json.dumps(stale))
        self.assertEqual(self.actions(self.run_setup())["~/.agents/skills.lock.json"], "update")
        self.assertTrue(self.run_setup("--apply")["verified"])
        self.assertEqual(json.loads(lock_path.read_text()), current)
        lock_path.rename(lock_path.with_name("skill-repo.lock.json"))
        self.assertEqual(self.actions(self.run_setup())["~/.agents/skills.lock.json"], "migrate")
        self.assertTrue(self.run_setup("--apply")["verified"])
        self.assertTrue(lock_path.is_file())
        self.assertFalse(lock_path.with_name("skill-repo.lock.json").exists())

    def test_local_edit_in_a_locked_skill_blocks_the_apply(self):
        self.run_setup("--apply")
        edited = self.home / ".agents/skills/handoff/SKILL.md"
        edited.write_text(edited.read_text() + "\nLocal instruction.\n")
        self.edit_manifest(lambda m: m["skills"].append("tdd"))
        self.assert_blocked_without_writes("local edits")

    # Conflicts found before anything is written

    def test_unmanaged_host_file_blocks_the_whole_apply(self):
        (self.home / ".codex/AGENTS.md").write_text("existing codex rules\n")
        self.assert_blocked_without_writes(".codex/AGENTS.md")

    def test_unmanaged_claude_skill_folder_blocks_and_is_preserved(self):
        mine = self.home / ".claude/skills/handoff"
        mine.mkdir(parents=True)
        (mine / "SKILL.md").write_text("my own handoff\n")
        self.assert_blocked_without_writes("skills/handoff")

    def test_file_where_a_directory_is_needed_is_a_conflict(self):
        (self.home / ".claude/skills").write_text("not a directory\n")
        self.assert_blocked_without_writes("is not a directory")

    def test_instructions_path_that_is_not_a_regular_file_is_a_conflict(self):
        (self.home / ".agents").mkdir()
        for make in (lambda p: p.mkdir(), lambda p: p.symlink_to(Path(self.temp.name) / "missing")):
            with self.subTest():
                path = self.home / ".agents/AGENTS.md"
                make(path)
                self.assert_blocked_without_writes("not a readable regular file")
                self.assertFalse((Path(self.temp.name) / "missing").exists())
                path.rmdir() if path.is_dir() and not path.is_symlink() else path.unlink()

    def test_manifest_errors_are_rejected_before_touching_the_home(self):
        (self.home / ".codex/AGENTS.md").write_text("existing codex rules\n")
        cases = {
            "must be one of": lambda m: m["hosts"]["codex"]["instructions"].__setitem__("link", "symink"),
            "a host path cannot be the catalog's own file":
                lambda m: m["hosts"]["claude"]["instructions"].__setitem__("path", "~/.agents/AGENTS.md"),
            "name the same instructions file":
                lambda m: m["hosts"]["copilot"]["instructions"].__setitem__("path", "~/.codex/AGENTS.md"),
            "must stay inside the catalog": lambda m: m["instructions"].__setitem__("path", "../AGENTS.md"),
        }
        original = self.manifest.read_text()
        for message, change in cases.items():
            with self.subTest(message=message):
                self.manifest.write_text(original)
                self.edit_manifest(change)
                self.assert_blocked_without_writes(message)
                self.assert_blocked_without_writes(message, "--remove")

    def test_host_link_that_spells_the_right_path_but_opens_another_file_is_a_conflict(self):
        (self.home / ".agents").mkdir()
        (self.home / ".agents/AGENTS.md").write_text("catalog rules\n")
        other = Path(self.temp.name) / "other/sub"
        other.mkdir(parents=True)
        (other.parent / ".agents").mkdir()
        (other.parent / ".agents/AGENTS.md").write_text("unrelated rules\n")
        (self.home / "shortcut").symlink_to(other, target_is_directory=True)
        # Text normalization turns this into ~/.agents/AGENTS.md; the filesystem opens the unrelated file.
        (self.home / ".codex/AGENTS.md").symlink_to(self.home / "shortcut/../.agents/AGENTS.md")
        self.assertEqual((self.home / ".codex/AGENTS.md").read_text(), "unrelated rules\n")
        self.assert_blocked_without_writes("does not lead to")

    def test_catalog_instructions_that_are_a_host_file_cannot_import_themselves(self):
        (self.home / ".claude/CLAUDE.md").write_text("# Mine\n")
        (self.home / ".agents").mkdir()
        (self.home / ".agents/AGENTS.md").symlink_to(self.home / ".claude/CLAUDE.md")
        self.assert_blocked_without_writes("cannot import itself")

    @unittest.skipIf(not hasattr(os, "geteuid") or os.geteuid() == 0, "needs an unprivileged POSIX user")
    def test_unreadable_instructions_file_is_a_conflict(self):
        (self.home / ".agents").mkdir()
        path = self.home / ".agents/AGENTS.md"
        path.write_text("my rules\n")
        path.chmod(0)
        self.addCleanup(path.chmod, 0o600)
        report = self.run_setup("--apply", expected=2)
        self.assertIn("not a readable regular file", json.dumps(report))
        self.assertFalse((self.home / ".codex/AGENTS.md").is_symlink())

    def test_state_location_problems_are_conflicts_before_any_write(self):
        local = self.home / ".local"
        local.write_text("not a directory\n")
        self.assert_blocked_without_writes("is not a directory")
        local.unlink()
        state = self.home / ".local/state/engineering-skills/global-setup.json"
        state.parent.mkdir(parents=True)
        state.symlink_to(Path(self.temp.name) / "dotfiles-state.json")
        self.assert_blocked_without_writes("keeps its own record there")
        self.assertTrue(state.is_symlink())
        state.unlink()
        state.with_name("global-setup.lock").write_text("12345")
        self.assert_blocked_without_writes("another setup is running")

    def test_registry_cycle_surfaces_the_installer_error(self):
        source = Path(self.temp.name) / "source"
        shutil.copytree(ROOT / "skills", source / "skills")
        path = source / "skills/bootstrap-repo/references/registry.json"
        registry = json.loads(path.read_text())
        registry["skills"]["writing-for-agents"]["dependencies"] = ["retro"]
        path.write_text(json.dumps(registry))
        error = self.run_setup("--source", str(source), "--apply", expected=2)
        self.assertIn("Cyclic skill dependency", error)
        self.assertNotIn("Traceback", error)

    def test_empty_relocated_catalog_installs_cleanly_and_repeats(self):
        def change(manifest):
            manifest["catalog"], manifest["skills"] = "~/portable", []
        self.edit_manifest(change)
        self.assertEqual(self.actions(self.run_setup())["~/portable/skills"], "mkdir")
        self.assertTrue(self.run_setup("--apply")["verified"])
        self.assertTrue((self.home / ".agents/skills").is_dir())
        before = tree(self.home)
        self.assertTrue(self.run_setup("--apply")["verified"])
        self.assertEqual(tree(self.home), before)

    # The Claude import line

    def test_import_round_trip_preserves_every_other_byte(self):
        path = self.home / ".claude/CLAUDE.md"
        for original in (b"# Hello\r\nMine", b"  \n\n", b"", b"# Mine\n"):
            with self.subTest(original=original):
                path.write_bytes(original)
                self.run_setup("--host", "claude", "--apply")
                self.assertTrue(path.read_bytes().startswith(IMPORT.encode()))
                self.run_setup("--host", "claude", "--remove", "--apply")
                self.assertEqual(path.read_bytes(), original)

    def test_import_inside_a_code_example_does_not_count(self):
        path = self.home / ".claude/CLAUDE.md"
        example = "# Notes\n\n```md\n" + IMPORT + "\n```\n"
        path.write_text(example)
        self.assertEqual(self.actions(self.run_setup())["~/.claude/CLAUDE.md"], "add-import")
        self.run_setup("--apply")
        self.assertEqual(path.read_text(), IMPORT + "\n\n" + example)

    def test_symlinked_claude_file_is_accepted_only_when_its_target_has_the_import(self):
        target = Path(self.temp.name) / "dotfiles-claude.md"
        target.write_text("# Mine\n")
        (self.home / ".claude/CLAUDE.md").symlink_to(target)
        self.assert_blocked_without_writes("is a symlink")
        target.write_text(IMPORT + "\n\n# Mine\n")
        self.assertTrue(self.run_setup("--apply")["verified"])
        self.run_setup("--remove", "--apply")
        self.assertEqual(target.read_text(), IMPORT + "\n\n# Mine\n")
        self.assertTrue((self.home / ".claude/CLAUDE.md").is_symlink())

    def test_indented_code_and_longer_fences_do_not_count_as_an_import(self):
        path = self.home / ".claude/CLAUDE.md"
        for example in ("# Notes\n\n    " + IMPORT + "\n",
                        "# Notes\n\n````md\n```\n" + IMPORT + "\n```\n````\n"):
            with self.subTest(example=example):
                path.write_text(example)
                self.assertEqual(self.actions(self.run_setup("--host", "claude"))["~/.claude/CLAUDE.md"], "add-import")
                self.run_setup("--host", "claude", "--apply")
                self.assertEqual(path.read_text(), IMPORT + "\n\n" + example)
                self.run_setup("--host", "claude", "--remove", "--apply")

    # Removal touches only what the tool created

    def test_remove_undoes_host_wiring_and_keeps_the_catalog(self):
        (self.home / ".claude/CLAUDE.md").write_text("# Mine\n")
        self.run_setup("--apply")
        catalog = tree(self.home / ".agents")
        self.run_setup("--remove")
        self.assertTrue((self.home / ".codex/AGENTS.md").is_symlink())
        report = self.run_setup("--remove", "--apply")
        self.assertTrue(report["verified"])
        self.assertEqual((self.home / ".claude/CLAUDE.md").read_text(), "# Mine\n")
        self.assertFalse((self.home / ".codex/AGENTS.md").exists())
        self.assertEqual(list((self.home / ".claude/skills").iterdir()), [])
        self.assertEqual(tree(self.home / ".agents"), catalog)
        self.assertEqual(sorted(p.name for p in Path(report["state"]).parent.iterdir()), [])

    def test_remove_deletes_a_claude_file_that_only_held_the_import(self):
        self.run_setup("--apply")
        self.run_setup("--remove", "--apply")
        self.assertFalse((self.home / ".claude/CLAUDE.md").exists())

    def test_remove_on_a_home_the_tool_never_set_up_deletes_nothing(self):
        catalog = self.home / ".agents"
        (catalog / "skills/mine").mkdir(parents=True)
        (catalog / "AGENTS.md").write_text("my rules\n")
        (self.home / ".claude/CLAUDE.md").write_text(IMPORT + "\n")
        (self.home / ".codex/AGENTS.md").symlink_to(catalog / "AGENTS.md")
        (self.home / ".claude/skills").mkdir()
        (self.home / ".claude/skills/mine").symlink_to(catalog / "skills/mine")
        before = tree(self.home)
        self.assertTrue(self.run_setup("--remove", "--apply")["verified"])
        self.assertEqual(tree(self.home), before)

    def test_entries_that_existed_before_setup_survive_install_and_removal(self):
        catalog = self.home / ".agents"
        (catalog / "skills").mkdir(parents=True)
        (self.home / ".claude/skills").mkdir()
        dangling = self.home / ".claude/skills/custom-alias"
        dangling.symlink_to(catalog / "skills/not-installed")
        other = self.home / ".claude/skills/synced"
        other.mkdir()
        (other / "note.txt").write_text("managed by something else\n")
        (catalog / "AGENTS.md").write_text("my rules\n")
        (self.home / ".codex/AGENTS.md").symlink_to(catalog / "AGENTS.md")
        self.assertTrue(self.run_setup("--apply")["verified"])
        self.assertTrue(dangling.is_symlink())
        self.run_setup("--remove", "--apply")
        self.assertTrue(dangling.is_symlink())
        self.assertTrue((self.home / ".codex/AGENTS.md").is_symlink())
        self.assertEqual((other / "note.txt").read_text(), "managed by something else\n")

    def test_entry_changed_after_setup_is_left_alone_on_removal(self):
        self.run_setup("--apply")
        link = self.home / ".codex/AGENTS.md"
        link.unlink()
        link.write_text("now my own file\n")
        claude = self.home / ".claude/CLAUDE.md"
        claude.write_text("# Reordered\n\n" + IMPORT + "\n")
        self.assertTrue(self.run_setup("--remove", "--apply")["verified"])
        self.assertEqual(link.read_text(), "now my own file\n")
        self.assertEqual(claude.read_text(), "# Reordered\n\n" + IMPORT + "\n")

    def test_shared_link_stays_until_its_last_host_is_removed(self):
        self.edit_manifest(lambda m: m.__setitem__("catalog", "~/portable"))
        self.run_setup("--apply")
        native = self.home / ".agents/skills"
        report = self.run_setup("--remove", "--host", "codex", "--apply")
        self.assertTrue(report["verified"])
        self.assertFalse((self.home / ".codex/AGENTS.md").exists())
        # Copilot CLI still reads skills through the shared link.
        self.assertTrue(native.is_symlink())
        self.run_setup("--remove", "--host", "copilot", "--apply")
        self.assertFalse(native.is_symlink())
        self.assertTrue((self.home / ".claude/skills/handoff").is_symlink())

    def test_removal_reaches_a_host_that_left_the_manifest(self):
        self.run_setup("--apply")
        self.edit_manifest(lambda m: m["hosts"].pop("claude"))
        report = self.run_setup("--remove", "--apply")
        self.assertTrue(report["verified"])
        self.assertFalse((self.home / ".claude/CLAUDE.md").exists())
        self.assertEqual(list((self.home / ".claude/skills").iterdir()), [])

    def test_records_made_by_a_setup_that_finished_first_are_kept(self):
        tool = load_tool()
        real_lock = tool.writer_lock

        @contextlib.contextmanager
        def another_setup_finishes_before_this_one_gets_the_lock(setup):
            self.run_setup("--host", "copilot", "--apply")
            with real_lock(setup):
                yield

        tool.writer_lock = another_setup_finishes_before_this_one_gets_the_lock
        argv, sys.argv = sys.argv, ["global_setup.py", "--manifest", str(self.manifest), "--user-home", str(self.home),
                                    "--host", "codex", "--apply"]
        try:
            with contextlib.redirect_stdout(None):
                self.assertEqual(tool.main(), 0)
        finally:
            sys.argv = argv
        self.assertTrue(self.run_setup("--remove", "--apply")["verified"])
        for link in (".codex/AGENTS.md", ".copilot/copilot-instructions.md"):
            self.assertFalse(os.path.lexists(self.home / link), link)

    # Files that change between the plan and the apply

    def test_files_that_appear_after_planning_are_not_overwritten(self):
        tool = load_tool()
        setup = tool.load_manifest(self.manifest, self.home)
        hosts = list(setup["hosts"])
        for appear, expected in (
            (lambda: (self.home / ".agents").mkdir() or (self.home / ".agents/AGENTS.md").write_text("mine\n"),
             self.home / ".agents/AGENTS.md"),
            (lambda: (self.home / ".claude/CLAUDE.md").write_text("mine\n"), self.home / ".claude/CLAUDE.md"),
        ):
            with self.subTest(path=expected.name):
                state = tool.load_state(setup)
                plan = tool.build_plan(setup, ROOT, state, hosts, [])
                appear()
                with contextlib.redirect_stdout(None), self.assertRaisesRegex(ValueError, "appeared during setup"):
                    tool.apply_plan(plan, setup, ROOT, state)
                self.assertEqual(expected.read_text(), "mine\n")

    def test_claude_file_edited_after_planning_is_not_rewritten(self):
        tool = load_tool()
        setup = tool.load_manifest(self.manifest, self.home)
        path = self.home / ".claude/CLAUDE.md"
        path.write_text("# Mine\n")
        state = tool.load_state(setup)
        plan = tool.build_plan(setup, ROOT, state, ["claude"], [])
        path.write_text("# Mine, edited while setup ran\n")
        with contextlib.redirect_stdout(None), self.assertRaisesRegex(ValueError, "changed during setup"):
            tool.apply_plan(plan, setup, ROOT, state)
        self.assertEqual(path.read_text(), "# Mine, edited while setup ran\n")

    def test_link_replaced_after_planning_removal_is_not_deleted(self):
        tool = load_tool()
        self.run_setup("--apply")
        setup = tool.load_manifest(self.manifest, self.home)
        state = tool.load_state(setup)
        plan = tool.plan_removal(state, list(setup["hosts"]))
        link = self.home / ".claude/skills/handoff"
        link.unlink()
        link.write_text("a regular file now\n")
        tool.apply_removal(plan, state)
        self.assertEqual(link.read_text(), "a regular file now\n")


    def test_file_saved_by_another_program_during_the_rewrite_is_not_lost(self):
        tool = load_tool()
        setup = tool.load_manifest(self.manifest, self.home)
        path = self.home / ".claude/CLAUDE.md"
        path.write_text("# Mine\n")
        state = tool.load_state(setup)
        plan = tool.build_plan(setup, ROOT, state, ["claude"], [])
        real_link = tool.os.link

        def editor_saves_first(source, destination):
            # Another program writes the file after this tool has taken it aside to check it.
            Path(destination).write_text("# Saved by an editor meanwhile\n")
            return real_link(source, destination)

        tool.os.link = editor_saves_first
        try:
            with contextlib.redirect_stdout(None), self.assertRaisesRegex(ValueError, "earlier version is kept at"):
                tool.apply_plan(plan, setup, ROOT, state)
        finally:
            tool.os.link = real_link
        self.assertEqual(path.read_text(), "# Saved by an editor meanwhile\n")
        kept = list(path.parent.glob(".global-setup-aside-*"))
        self.assertEqual([p.read_text() for p in kept], ["# Mine\n"])


if __name__ == "__main__":
    unittest.main()
