"""Observable behavior of the user-account setup tool, using a temporary home directory."""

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


def tree(root):
    """Every path under root with its link target or content hash, to compare before and after."""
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
        manifest = json.loads((ROOT / "tools/global-setup.json").read_text())
        manifest["skills"] = ["handoff", "retro"]
        manifest["instructions"]["starter"] = str(ROOT / "tools/global-AGENTS.md")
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

    def test_preview_writes_nothing_and_lists_every_change(self):
        before = tree(self.home)
        actions = self.actions(self.run_setup())
        self.assertEqual(tree(self.home), before)
        self.assertEqual(actions["~/.agents"], "create")
        self.assertEqual(actions["~/.agents/skills/handoff"], "install")
        # retro depends on writing-for-agents, which the manifest does not name.
        self.assertEqual(actions["~/.agents/skills/writing-for-agents"], "install")
        self.assertEqual(actions["~/.claude/CLAUDE.md"], "create")
        self.assertEqual(actions["~/.claude/skills/writing-for-agents"], "link")
        self.assertEqual(actions["~/.codex/AGENTS.md"], "link")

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

    def test_unmanaged_host_file_blocks_the_whole_apply(self):
        (self.home / ".codex/AGENTS.md").write_text("existing codex rules\n")
        before = tree(self.home)
        report = self.run_setup("--apply", expected=2)
        self.assertIn(".codex/AGENTS.md", report["conflicts"][0])
        self.assertEqual(tree(self.home), before)

    def test_unmanaged_claude_skill_folder_blocks_and_is_preserved(self):
        mine = self.home / ".claude/skills/handoff"
        mine.mkdir(parents=True)
        (mine / "SKILL.md").write_text("my own handoff\n")
        before = tree(self.home)
        report = self.run_setup("--apply", expected=2)
        self.assertTrue(any("skills/handoff" in conflict for conflict in report["conflicts"]))
        self.assertEqual(tree(self.home), before)

    def test_unrelated_claude_skill_entries_are_left_alone(self):
        other = self.home / ".claude/skills/synced"
        other.mkdir(parents=True)
        (other / "note.txt").write_text("managed by something else\n")
        elsewhere = Path(self.temp.name) / "elsewhere"
        elsewhere.mkdir()
        (self.home / ".claude/skills/linked-elsewhere").symlink_to(elsewhere)
        self.run_setup("--apply")
        self.run_setup("--remove", "--apply")
        self.assertEqual((other / "note.txt").read_text(), "managed by something else\n")
        self.assertTrue((self.home / ".claude/skills/linked-elsewhere").is_symlink())

    def test_missing_host_directory_is_skipped_unless_requested(self):
        shutil.rmtree(self.home / ".copilot")
        report = self.run_setup("--apply")
        self.assertTrue(report["verified"])
        self.assertFalse((self.home / ".copilot").exists())
        self.assertEqual(self.actions(report)["~/.copilot/copilot-instructions.md"], "skip")
        self.run_setup("--host", "copilot", "--apply")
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

    def test_local_edit_in_a_locked_skill_blocks_the_apply(self):
        self.run_setup("--apply")
        edited = self.home / ".agents/skills/handoff/SKILL.md"
        edited.write_text(edited.read_text() + "\nLocal instruction.\n")
        manifest = json.loads(self.manifest.read_text())
        manifest["skills"].append("tdd")
        self.manifest.write_text(json.dumps(manifest))
        report = self.run_setup("--apply", expected=2)
        self.assertTrue(any("local edits" in conflict for conflict in report["conflicts"]))
        self.assertFalse((self.home / ".agents/skills/tdd").exists())
        self.assertTrue(edited.read_text().endswith("Local instruction.\n"))

    def test_remove_undoes_host_wiring_and_keeps_the_catalog(self):
        (self.home / ".claude/CLAUDE.md").write_text("# Mine\n")
        self.run_setup("--apply")
        catalog = tree(self.home / ".agents")
        preview = self.run_setup("--remove")
        self.assertTrue((self.home / ".codex/AGENTS.md").is_symlink(), preview)
        report = self.run_setup("--remove", "--apply")
        self.assertTrue(report["verified"])
        self.assertEqual((self.home / ".claude/CLAUDE.md").read_text(), "# Mine\n")
        self.assertFalse((self.home / ".codex/AGENTS.md").exists())
        self.assertEqual(list((self.home / ".claude/skills").iterdir()), [])
        self.assertEqual(tree(self.home / ".agents"), catalog)

    def test_remove_deletes_a_claude_file_that_only_held_the_import(self):
        self.run_setup("--apply")
        self.run_setup("--remove", "--apply")
        self.assertFalse((self.home / ".claude/CLAUDE.md").exists())

    def test_symlinked_catalog_directory_is_supported(self):
        dotfiles = Path(self.temp.name) / "dotfiles-agents"
        dotfiles.mkdir()
        (self.home / ".agents").symlink_to(dotfiles, target_is_directory=True)
        report = self.run_setup("--apply")
        self.assertTrue(report["verified"])
        self.assertTrue((dotfiles / "skills/handoff/SKILL.md").is_file())
        self.assertEqual(os.readlink(self.home / ".claude/skills/handoff"), str(self.home / ".agents/skills/handoff"))


if __name__ == "__main__":
    unittest.main()
