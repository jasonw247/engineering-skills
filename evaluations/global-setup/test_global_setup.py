"""Observable behavior of the user-account setup tool, using a temporary home directory."""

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


def load_tool():
    spec = importlib.util.spec_from_file_location("global_setup_under_test", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def tree(root):
    """Every entry under root with its content, so two states can be compared byte for byte."""
    found = {}
    for path in sorted(Path(root).rglob("*")):
        key = path.relative_to(root).as_posix()
        found[key] = os.readlink(path) if path.is_symlink() else path.read_bytes() if path.is_file() else None
    return found


class GlobalSetupTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.home = Path(self.temp.name).resolve() / "home"
        for folder in ("", ".claude", ".codex", ".copilot"):
            (self.home / folder).mkdir()
        self.manifest(["handoff", "retro"])

    def manifest(self, skills, hosts=("claude", "codex", "copilot"), **extra):
        path = Path(self.temp.name) / "setup.json"
        path.write_text(json.dumps({"schema_version": 2, "skills": skills, "hosts": list(hosts), **extra}))
        return path

    def run_tool(self, *args, expected=0):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--manifest", str(Path(self.temp.name) / "setup.json"),
             "--user-home", str(self.home), *args], capture_output=True, text=True)
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return json.loads(result.stdout) if result.stdout else result.stderr

    def statuses(self, report):
        return {Path(item["path"]).relative_to(self.home).as_posix(): item["status"] for item in report["entries"]}

    def test_preview_writes_nothing(self):
        before = tree(self.home)
        report = self.run_tool()
        self.assertEqual(report["mode"], "preview")
        self.assertEqual(set(self.statuses(report).values()), {"create"})
        self.assertEqual(tree(self.home), before)

    def test_apply_gives_every_host_the_instructions_and_skills_and_is_repeatable(self):
        report = self.run_tool("--apply")
        self.assertTrue(report["verified"])
        shared = self.home / ".agents/AGENTS.md"
        self.assertEqual(shared.read_bytes(), (ROOT / "tools/global-AGENTS.md").read_bytes())
        self.assertEqual((self.home / ".claude/CLAUDE.md").read_text(), f"@{shared}\n")
        for link in (".codex/AGENTS.md", ".copilot/copilot-instructions.md"):
            self.assertEqual(os.readlink(self.home / link), str(shared))
        for catalog in (".agents", ".claude"):
            # retro's dependency is installed with it, as real folders under each catalog's own lock.
            self.assertEqual(sorted(p.name for p in (self.home / catalog / "skills").iterdir()),
                             ["handoff", "retro", "writing-for-agents"])
            self.assertFalse((self.home / catalog / "skills/handoff").is_symlink())
            lock = json.loads((self.home / catalog / "skills.lock.json").read_text())
            self.assertEqual(sorted(lock["skills"]), ["handoff", "retro", "writing-for-agents"])
        after = tree(self.home)
        again = self.run_tool("--apply")
        self.assertTrue(again["verified"])
        self.assertEqual(set(self.statuses(again).values()), {"ok"})
        self.assertEqual(tree(self.home), after)

    def test_files_you_already_have_are_kept_byte_for_byte(self):
        mine = {".claude/CLAUDE.md": "# My Claude notes\n", ".codex/AGENTS.md": "# My Codex notes\n",
                ".agents/AGENTS.md": "# My shared instructions\n"}
        (self.home / ".agents").mkdir()
        for name, text in mine.items():
            (self.home / name).write_text(text)
        report = self.run_tool("--apply")
        self.assertTrue(report["verified"])
        self.assertEqual({name: (self.home / name).read_text() for name in mine}, mine)
        statuses = self.statuses(report)
        self.assertEqual((statuses[".claude/CLAUDE.md"], statuses[".codex/AGENTS.md"], statuses[".agents/AGENTS.md"]),
                         ("kept", "kept", "ok"))
        notes = {Path(item["path"]).name: item.get("note", "") for item in report["entries"]}
        self.assertIn(f"add @{self.home / '.agents/AGENTS.md'} on a line of its own", notes["CLAUDE.md"])

    def test_claude_file_that_already_imports_the_instructions_is_reported_ok(self):
        claude = self.home / ".claude/CLAUDE.md"
        claude.write_text(f"# Mine\n@{self.home / '.agents/AGENTS.md'}\nMore.\n")
        report = self.run_tool("--apply")
        self.assertEqual(self.statuses(report)[".claude/CLAUDE.md"], "ok")
        self.assertTrue(claude.read_text().startswith("# Mine\n"))

    def test_real_home_uses_the_portable_tilde_import(self):
        tool = load_tool()
        tool.Path.home = staticmethod(lambda: self.home)
        try:
            plan = tool.build_plan({"skills": ["handoff"], "hosts": ["claude"]}, ROOT, self.home, [], False)
        finally:
            del tool.Path.home
        self.assertEqual(plan["line"], "@~/.agents/AGENTS.md")

    def test_host_without_a_directory_is_skipped_unless_named(self):
        (self.home / ".copilot").rmdir()
        report = self.run_tool("--apply")
        self.assertEqual((report["hosts"], report["skipped_hosts"]), (["claude", "codex"], ["copilot"]))
        self.assertFalse((self.home / ".copilot").exists())
        report = self.run_tool("--host", "copilot", "--apply")
        self.assertEqual(report["hosts"], ["copilot"])
        self.assertTrue((self.home / ".copilot/copilot-instructions.md").is_symlink())

    def test_naming_one_host_leaves_the_others_untouched(self):
        self.run_tool("--host", "codex", "--apply")
        self.assertEqual(list((self.home / ".claude").iterdir()), [])
        self.assertEqual(list((self.home / ".copilot").iterdir()), [])
        self.assertTrue((self.home / ".agents/skills/handoff/SKILL.md").is_file())

    def test_removing_a_name_from_the_manifest_keeps_the_package_until_prune(self):
        self.run_tool("--apply")
        mine = self.home / ".claude/skills/mine"
        mine.mkdir()
        (mine / "SKILL.md").write_text("---\nname: mine\ndescription: Hand-made.\n---\n")
        self.manifest(["retro"])
        report = self.run_tool("--apply")
        self.assertEqual([c["not_in_manifest"] for c in report["catalogs"]], [["handoff"], ["handoff"]])
        self.assertTrue((self.home / ".agents/skills/handoff").is_dir())
        preview = self.run_tool("--prune")
        self.assertEqual([c["skills"]["handoff"] for c in preview["catalogs"]], ["remove", "remove"])
        self.assertTrue((self.home / ".claude/skills/handoff").is_dir())
        report = self.run_tool("--prune", "--apply")
        self.assertTrue(report["verified"])
        self.assertEqual(sorted(p.name for p in (self.home / ".agents/skills").iterdir()), ["retro", "writing-for-agents"])
        # A folder the lock does not record is not the tool's to remove.
        self.assertEqual(sorted(p.name for p in (self.home / ".claude/skills").iterdir()),
                         ["mine", "retro", "writing-for-agents"])

    def test_empty_skill_list_sets_up_instructions_only_and_with_prune_removes_managed_packages(self):
        self.manifest([])
        report = self.run_tool("--host", "claude", "--apply")
        self.assertTrue(report["verified"])
        self.assertTrue((self.home / ".claude/CLAUDE.md").is_file())
        self.assertFalse((self.home / ".claude/skills").exists())
        self.manifest(["handoff"])
        self.run_tool("--host", "claude", "--apply")
        self.manifest([])
        self.assertEqual(self.run_tool("--host", "claude")["catalogs"][0]["not_in_manifest"], ["handoff"])
        self.assertTrue(self.run_tool("--host", "claude", "--prune", "--apply")["verified"])
        self.assertEqual(list((self.home / ".claude/skills").iterdir()), [])
        self.assertTrue((self.home / ".claude/CLAUDE.md").is_file())

    def test_local_edit_in_an_installed_package_stops_the_run_before_any_write(self):
        self.run_tool("--host", "claude", "--apply")
        edited = self.home / ".claude/skills/handoff/SKILL.md"
        edited.write_text(edited.read_text() + "\nLocal instruction.\n")
        before = tree(self.home)
        for extra in ((), ("--prune",)):
            with self.subTest(extra=extra):
                self.manifest(["handoff", "retro", "code-review"] if not extra else ["retro"])
                report = self.run_tool(*extra, "--apply", expected=2)
                self.assertTrue(any("handoff: managed copy has local edits" in c for c in report["conflicts"]))
                self.assertNotIn("verified", report)
                self.assertEqual(tree(self.home), before)

    def test_symlinked_setup_directory_is_a_conflict_for_every_host_and_selection(self):
        elsewhere = Path(self.temp.name) / "profile"
        elsewhere.mkdir()
        for folder, skills in ((".claude", ["handoff"]), (".claude", []), (".codex", ["handoff"]), (".agents", [])):
            with self.subTest(folder=folder, skills=skills):
                self.manifest(skills)
                if (self.home / folder).exists():
                    (self.home / folder).rmdir()
                (self.home / folder).symlink_to(elsewhere)
                before = tree(self.home)
                report = self.run_tool("--apply", expected=2)
                self.assertTrue(any(f"{folder}: expected a real directory" in c for c in report["conflicts"]))
                self.assertEqual((tree(self.home), list(elsewhere.iterdir())), (before, []))
                (self.home / folder).unlink()
                if folder != ".agents":
                    (self.home / folder).mkdir()

    def test_claude_only_run_leaves_the_shared_catalog_packages_alone(self):
        self.run_tool("--apply")
        self.manifest([])
        report = self.run_tool("--host", "claude", "--prune", "--apply")
        self.assertEqual([Path(c["path"]).name for c in report["catalogs"]], [".claude"])
        self.assertEqual(list((self.home / ".claude/skills").iterdir()), [])
        self.assertTrue((self.home / ".agents/skills/handoff/SKILL.md").is_file())

    def test_repeated_apply_does_not_rewrite_a_current_catalog(self):
        self.run_tool("--apply")
        locks = [self.home / ".agents/skills.lock.json", self.home / ".claude/skills.lock.json"]
        before = [(p.stat().st_ino, p.stat().st_mtime_ns) for p in locks]
        # A current catalog needs no write, so a read-only one is no obstacle and stays untouched.
        (self.home / ".claude").chmod(0o555)
        self.addCleanup((self.home / ".claude").chmod, 0o755)
        self.assertTrue(self.run_tool("--apply")["verified"])
        self.assertEqual([(p.stat().st_ino, p.stat().st_mtime_ns) for p in locks], before)

    def test_catalog_changed_after_the_preview_is_not_written(self):
        tool = load_tool()
        setup = {"skills": ["handoff"], "hosts": ["codex"]}
        self.manifest(["handoff"])
        self.run_tool("--host", "codex", "--apply")
        setup["skills"] = ["handoff", "retro"]
        plan = tool.build_plan(setup, ROOT, self.home, ["codex"], False)
        # Another install publishes a different handoff before this one applies.
        other = Path(self.temp.name) / "other-source"
        shutil.copytree(ROOT / "skills", other / "skills")
        package = other / "skills/handoff/SKILL.md"
        package.write_text(package.read_text() + "\nAnother version.\n")
        subprocess.run([sys.executable, str(other / tool.BOOTSTRAP), "--source", str(other), "--host",
                        str(self.home / ".agents"), "--skill", "handoff", "--apply"], check=True, capture_output=True)
        installed = (self.home / ".agents/skills/handoff/SKILL.md").read_bytes()
        with self.assertRaisesRegex(ValueError, "no longer the previewed one"):
            tool.apply_plan(plan, setup, ROOT, False)
        self.assertEqual((self.home / ".agents/skills/handoff/SKILL.md").read_bytes(), installed)
        self.assertFalse((self.home / ".agents/skills/retro").exists())

    def test_shared_instructions_inside_a_skills_directory_are_a_conflict(self):
        self.run_tool("--apply")
        shared = self.home / ".agents/AGENTS.md"
        shared.unlink()
        shared.symlink_to(self.home / ".agents/skills/handoff/SKILL.md")
        self.manifest(["retro"])
        before = tree(self.home)
        report = self.run_tool("--prune", "--apply", expected=2)
        self.assertTrue(any("resolves into a skills directory" in conflict for conflict in report["conflicts"]))
        self.assertEqual(tree(self.home), before)

    @unittest.skipIf(os.geteuid() == 0, "root reads any file")
    def test_unreadable_shared_instructions_are_a_conflict(self):
        (self.home / ".agents").mkdir()
        shared = self.home / ".agents/AGENTS.md"
        shared.write_text("# Mine\n")
        shared.chmod(0)
        self.addCleanup(shared.chmod, 0o644)
        report = self.run_tool("--apply", expected=2)
        self.assertTrue(any("AGENTS.md: exists and is not a readable file" in c for c in report["conflicts"]))
        self.assertFalse((self.home / ".codex/AGENTS.md").exists())
        self.assertFalse((self.home / ".agents/skills").exists())

    def test_import_line_counts_only_where_claude_would_read_it(self):
        line = f"@{self.home / '.agents/AGENTS.md'}"
        inactive = {
            "fenced example": f"# Notes\n```\n{line}\n```\n",
            "tilde fence": f"~~~text\n{line}\n~~~\n",
            "multi-line code span": f"Use `\n{line}\n` to import.\n",
            "comment": f"<!--\n{line}\n-->\n",
            "indented": f"    {line}\n",
            "part of a sentence": f"Add {line} here.\n",
        }
        for label, text in {**inactive, "active after a closed fence": f"```\nexample\n```\n{line}\n"}.items():
            with self.subTest(label):
                claude = self.home / ".claude/CLAUDE.md"
                claude.write_text(text)
                status = self.statuses(self.run_tool("--host", "claude"))[".claude/CLAUDE.md"]
                self.assertEqual(status, "kept" if label in inactive else "ok")
                self.assertEqual(claude.read_text(), text)

    def test_created_files_follow_the_umask(self):
        tool = load_tool()
        previous = os.umask(0o077)
        self.addCleanup(os.umask, previous)
        tool.create_exclusive(self.home / "private.md", b"mine\n")
        self.assertEqual((self.home / "private.md").stat().st_mode & 0o777, 0o600)

    def test_home_inside_the_checkout_is_refused_before_any_write(self):
        source = Path(self.temp.name) / "source"
        shutil.copytree(ROOT / "skills", source / "skills")
        inside = source / "home"
        (inside / ".codex").mkdir(parents=True)
        result = subprocess.run([sys.executable, str(SCRIPT), "--manifest", str(Path(self.temp.name) / "setup.json"),
                                 "--source", str(source), "--user-home", str(inside), "--apply"],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn("inside the engineering-skills checkout", result.stderr)
        self.assertEqual(sorted(p.name for p in inside.iterdir()), [".codex"])

    def test_home_path_with_a_quote_previews_and_applies(self):
        self.home = Path(self.temp.name).resolve() / 'ho"me'
        (self.home / ".codex").mkdir(parents=True)
        self.assertEqual(self.run_tool()["conflicts"], [])
        self.assertTrue(self.run_tool("--apply")["verified"])

    @unittest.skipIf(os.geteuid() == 0, "root ignores directory permissions")
    def test_read_only_host_directory_is_a_conflict_in_preview_and_nothing_is_written(self):
        (self.home / ".codex").chmod(0o555)
        self.addCleanup((self.home / ".codex").chmod, 0o755)
        before = tree(self.home)
        for extra in ((), ("--apply",)):
            report = self.run_tool(*extra, expected=2)
            self.assertTrue(any(".codex is not writable" in conflict for conflict in report["conflicts"]))
            self.assertEqual(tree(self.home), before)

    @unittest.skipIf(os.geteuid() == 0, "root ignores directory permissions")
    def test_read_only_claude_catalog_is_a_conflict_before_the_shared_catalog_is_written(self):
        (self.home / ".claude/skills").mkdir()
        (self.home / ".claude/skills").chmod(0o555)
        self.addCleanup((self.home / ".claude/skills").chmod, 0o755)
        before = tree(self.home)
        report = self.run_tool("--apply", expected=2)
        self.assertTrue(any(".claude/skills: is not writable" in conflict for conflict in report["conflicts"]))
        self.assertEqual(tree(self.home), before)

    def test_dangling_link_at_the_shared_instructions_is_a_conflict(self):
        (self.home / ".agents").mkdir()
        (self.home / ".agents/AGENTS.md").symlink_to(self.home / "missing.md")
        before = tree(self.home)
        report = self.run_tool("--apply", expected=2)
        self.assertTrue(any("AGENTS.md: exists and is not a readable file" in c for c in report["conflicts"]))
        self.assertEqual(tree(self.home), before)

    def test_entry_that_arrives_between_preview_and_creation_is_left_alone(self):
        tool = load_tool()
        setup = {"skills": ["handoff"], "hosts": ["claude", "codex"]}
        plan = tool.build_plan(setup, ROOT, self.home, [], False)
        arrivals = {".agents/AGENTS.md": "# Arrived first\n", ".claude/CLAUDE.md": "# Mine, saved just now\n",
                    ".codex/AGENTS.md": "# Also mine\n"}
        (self.home / ".agents").mkdir()
        for name, text in arrivals.items():
            (self.home / name).write_text(text)
        tool.apply_plan(plan, setup, ROOT, False)
        self.assertEqual({name: (self.home / name).read_text() for name in arrivals}, arrivals)
        self.assertEqual([p.name for p in self.home.rglob(".global-setup-*")], [])

    def test_exclusive_creation_publishes_whole_files_only(self):
        tool = load_tool()
        target = self.home / "note.md"
        tool.create_exclusive(target, b"complete\n")
        self.assertEqual(target.read_bytes(), b"complete\n")
        with self.assertRaises(FileExistsError):
            tool.create_exclusive(target, b"replacement\n")
        self.assertEqual(target.read_bytes(), b"complete\n")
        self.assertEqual(sorted(p.name for p in self.home.iterdir()), [".claude", ".codex", ".copilot", "note.md"])

    def test_failed_second_catalog_is_reported_and_finished_by_running_again(self):
        self.run_tool("--host", "codex", "--apply")
        marker = self.home / ".claude/.engineering-skills.lock"
        marker.write_text("12345")
        report = self.run_tool("--apply", expected=2)
        self.assertTrue(any(str(marker) in conflict for conflict in report["conflicts"]))
        self.assertFalse((self.home / ".claude/skills").exists())
        marker.unlink()
        self.assertTrue(self.run_tool("--apply")["verified"])

    def test_invalid_manifests_are_refused_without_writes(self):
        before = tree(self.home)
        cases = {
            "unknown host": self.manifest(["handoff"], hosts=["cursor"]).read_text(),
            "no host": self.manifest(["handoff"], hosts=[]).read_text(),
            "repeated skill": self.manifest(["handoff", "handoff"]).read_text(),
            "path as skill": self.manifest(["../handoff"]).read_text(),
            "extra key": self.manifest(["handoff"], catalog="~/elsewhere").read_text(),
            "earlier schema": json.dumps({"schema_version": 1, "skills": ["handoff"], "hosts": ["claude"]}),
            "not an object": "[]",
        }
        for label, text in cases.items():
            with self.subTest(label):
                (Path(self.temp.name) / "setup.json").write_text(text)
                self.assertIn("global-setup:", self.run_tool("--apply", expected=2))
                self.assertEqual(tree(self.home), before)

    def test_unknown_skill_is_a_conflict_without_writes(self):
        self.manifest(["no-such-skill"])
        before = tree(self.home)
        report = self.run_tool("--apply", expected=2)
        self.assertTrue(any("Unknown or invalid skill" in conflict for conflict in report["conflicts"]))
        self.assertEqual(tree(self.home), before)

    def test_default_manifest_is_valid_and_names_registered_skills(self):
        tool = load_tool()
        setup = tool.load_manifest(ROOT / "tools/global-setup.json")
        registry = json.loads((ROOT / "skills/bootstrap-repo/references/registry.json").read_text())
        self.assertLessEqual(set(setup["skills"]), set(registry["skills"]))
        self.assertEqual(set(setup["hosts"]), set(tool.HOSTS))


if __name__ == "__main__":
    unittest.main()
