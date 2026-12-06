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

    def test_second_apply_changes_nothing(self):
        self.run_setup("--apply")
        before = tree(self.home)
        report = self.run_setup("--apply")
        self.assertTrue(report["verified"])
        self.assertTrue(all(item["action"] in ("ok", "keep") for item in report["actions"]), report["actions"])
        self.assertEqual(tree(self.home), before)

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

    def test_skill_dropped_from_the_manifest_is_retired_with_its_unneeded_dependency(self):
        self.run_setup("--apply")
        self.edit_manifest(lambda m: m.__setitem__("skills", ["handoff"]))
        actions = self.actions(self.run_setup())
        self.assertEqual(actions["~/.agents/skills/retro"], "retire")
        self.assertEqual(actions["~/.agents/skills/writing-for-agents"], "retire")
        report = self.run_setup("--apply")
        self.assertTrue(report["verified"])
        lock = json.loads((self.home / ".agents/skills.lock.json").read_text())
        self.assertEqual(sorted(lock["skills"]), ["handoff"])
        self.assertEqual(sorted(p.name for p in (self.home / ".agents/skills").iterdir()), ["handoff"])
        self.assertEqual(sorted(p.name for p in (self.home / ".claude/skills").iterdir()), ["handoff"])

    def test_retiring_a_locally_edited_skill_is_a_conflict(self):
        self.run_setup("--apply")
        edited = self.home / ".agents/skills/retro/SKILL.md"
        edited.write_text(edited.read_text() + "\nLocal instruction.\n")
        # With nothing selected, bootstrap.py does not run, so this check is the tool's own.
        self.edit_manifest(lambda m: m.__setitem__("skills", []))
        self.assert_blocked_without_writes("no longer selected, but it has local edits")

    def test_link_the_user_replaced_is_not_planned_for_cleanup(self):
        self.run_setup("--apply")
        mine = self.home / ".claude/skills/retro"
        mine.unlink()
        mine.mkdir()
        (mine / "SKILL.md").write_text("my own retro\n")
        self.edit_manifest(lambda m: m.__setitem__("skills", ["handoff"]))
        self.assertNotIn("~/.claude/skills/retro", self.actions(self.run_setup()))
        self.assertTrue(self.run_setup("--apply")["verified"])
        self.assertEqual((mine / "SKILL.md").read_text(), "my own retro\n")

    def test_skill_the_tool_did_not_install_is_never_retired(self):
        self.edit_manifest(lambda m: m.__setitem__("skills", ["handoff"]))
        self.run_setup("--apply")
        subprocess.run([sys.executable, str(ROOT / "skills/bootstrap-repo/scripts/bootstrap.py"), "--source", str(ROOT),
                        "--host", str(self.home / ".agents"), "--skill", "tdd", "--apply"], check=True, capture_output=True)
        report = self.run_setup("--apply")
        self.assertTrue(report["verified"])
        self.assertTrue((self.home / ".agents/skills/tdd/SKILL.md").is_file())
        self.assertTrue((self.home / ".claude/skills/tdd").is_symlink())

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
        # The catalog stays, so the record of which packages this tool installed stays with it.
        state = json.loads(Path(report["state"]).read_text())
        self.assertEqual(state["entries"], [])
        self.assertEqual(state["skills"], ["handoff", "retro", "writing-for-agents"])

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
        plan = tool.plan_removal(setup, state, list(setup["hosts"]))
        link = self.home / ".claude/skills/handoff"
        link.unlink()
        link.write_text("a regular file now\n")
        tool.apply_removal(plan, state)
        self.assertEqual(link.read_text(), "a regular file now\n")


if __name__ == "__main__":
    unittest.main()
