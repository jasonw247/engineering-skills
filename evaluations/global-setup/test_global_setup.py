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
from unittest import mock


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

    def run_tool(self, *args, expected=0, source=None):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--manifest", str(Path(self.temp.name) / "setup.json"),
             "--user-home", str(self.home), *(("--source", str(source)) if source else ()), *args],
            capture_output=True, text=True)
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return json.loads(result.stdout) if result.stdout else result.stderr

    def older_source(self):
        """A source copy whose handoff differs, so that a run from the checkout at ROOT updates it."""
        source = Path(self.temp.name) / "older-source"
        if not source.exists():
            shutil.copytree(ROOT / "skills", source / "skills")
            package = source / "skills/handoff/SKILL.md"
            package.write_text(package.read_text() + "\nEarlier instruction.\n")
        return source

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
        contract = (ROOT / "skills/bootstrap-repo/references/implementation-quality.md").read_text()
        design = next(line[2:] for line in contract.splitlines() if line.startswith("> Before writing a test"))
        self.assertIn(design, shared.read_text())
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
        self.assertNotIn("note", next(item for item in again["entries"] if item["path"] == str(shared)))
        self.assertEqual(tree(self.home), after)

    def test_only_missing_test_guidance_gets_a_specific_merge_note(self):
        self.manifest([])
        self.run_tool("--apply")
        shared = self.home / ".agents/AGENTS.md"
        starter = shared.read_text()
        design = next(p for p in starter.split("\n\n") if p.startswith("Before writing a test,"))
        older = starter.replace(design + "\n\n", "")
        custom = starter.replace("Before writing a test, ", "Before writing a test,\n") + "\nLocal rules\n"
        for content, missing in ((older, True), (custom, False)):
            with self.subTest(missing=missing):
                shared.write_text(content)
                report = self.run_tool("--apply")
                item = next(i for i in report["entries"] if i["path"] == str(shared))
                self.assertIn("global-AGENTS.md", item["note"])
                self.assertEqual("Before writing a test" in item["note"], missing)
                self.assertEqual(shared.read_text(), content)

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
        notes = {Path(item["path"]).relative_to(self.home).as_posix(): item.get("note", "")
                 for item in report["entries"]}
        self.assertIn("global-AGENTS.md", notes[".agents/AGENTS.md"])
        self.assertIn(f"add @{self.home / '.agents/AGENTS.md'} on a line of its own", notes[".claude/CLAUDE.md"])

    def test_only_the_import_file_the_tool_writes_is_reported_ok(self):
        line = f"@{self.home / '.agents/AGENTS.md'}"
        claude = self.home / ".claude/CLAUDE.md"
        # The tool does not read Markdown: a file with anything else in it is yours, and it says what to check.
        for label, text in {"written by the tool": f"{line}\n", "import among notes": f"# Mine\n{line}\nMore.\n",
                            "fenced example": f"```\n{line}\n```\n", "indented": f"    {line}\n"}.items():
            with self.subTest(label):
                claude.write_text(text)
                report = self.run_tool("--host", "claude")
                self.assertEqual(self.statuses(report)[".claude/CLAUDE.md"], "ok" if label == "written by the tool" else "kept")
                self.assertEqual(claude.read_text(), text)
        note = [item["note"] for item in report["entries"] if item["path"].endswith("CLAUDE.md")][0]
        self.assertIn(f"unless it already imports the instructions, add {line}", note)

    def test_real_home_uses_the_portable_tilde_import(self):
        tool = load_tool()
        with mock.patch.object(tool.Path, "home", return_value=self.home):
            plan = tool.build_plan({"skills": ["handoff"], "hosts": ["claude"]}, ROOT, self.home, [])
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

    def test_removing_a_name_from_the_manifest_keeps_the_package_and_lists_it(self):
        self.run_tool("--apply")
        self.manifest(["retro"])
        before = tree(self.home)
        report = self.run_tool("--apply")
        self.assertTrue(report["verified"])
        self.assertEqual([c["not_in_manifest"] for c in report["catalogs"]], [["handoff"], ["handoff"]])
        self.assertEqual(tree(self.home), before)

    def test_empty_skill_list_sets_up_instructions_only_and_removes_nothing(self):
        self.manifest([])
        report = self.run_tool("--host", "claude", "--apply")
        self.assertTrue(report["verified"])
        self.assertTrue((self.home / ".claude/CLAUDE.md").is_file())
        self.assertFalse((self.home / ".claude/skills").exists())
        self.manifest(["handoff"])
        self.run_tool("--host", "claude", "--apply")
        self.manifest([])
        before = tree(self.home)
        report = self.run_tool("--host", "claude", "--apply")
        self.assertEqual(report["catalogs"][0]["not_in_manifest"], ["handoff"])
        self.assertEqual(tree(self.home), before)

    def test_local_edit_in_an_installed_package_stops_the_run_before_any_write(self):
        self.run_tool("--host", "claude", "--apply")
        edited = self.home / ".claude/skills/handoff/SKILL.md"
        edited.write_text(edited.read_text() + "\nLocal instruction.\n")
        before = tree(self.home)
        self.manifest(["handoff", "retro", "code-review"])
        report = self.run_tool("--apply", expected=2)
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
        self.run_tool("--apply", source=self.older_source())
        shared = tree(self.home / ".agents")
        report = self.run_tool("--host", "claude", "--apply")
        self.assertEqual([Path(c["path"]).name for c in report["catalogs"]], [".claude"])
        self.assertEqual(report["catalogs"][0]["skills"]["handoff"], "unchanged")
        self.assertEqual((self.home / ".claude/skills/handoff/SKILL.md").read_bytes(),
                         (ROOT / "skills/handoff/SKILL.md").read_bytes())
        self.assertEqual(tree(self.home / ".agents"), shared)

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
        plan = tool.build_plan(setup, ROOT, self.home, ["codex"])
        # Another install publishes a different handoff before this one applies.
        other = Path(self.temp.name) / "other-source"
        shutil.copytree(ROOT / "skills", other / "skills")
        package = other / "skills/handoff/SKILL.md"
        package.write_text(package.read_text() + "\nAnother version.\n")
        subprocess.run([sys.executable, str(other / tool.BOOTSTRAP), "--source", str(other), "--host",
                        str(self.home / ".agents"), "--skill", "handoff", "--apply"], check=True, capture_output=True)
        installed = (self.home / ".agents/skills/handoff/SKILL.md").read_bytes()
        with self.assertRaisesRegex(ValueError, "no longer the previewed one"):
            tool.apply_plan(plan, setup, ROOT)
        self.assertEqual((self.home / ".agents/skills/handoff/SKILL.md").read_bytes(), installed)
        self.assertFalse((self.home / ".agents/skills/retro").exists())

    def test_instructions_inside_a_package_this_run_replaces_are_a_conflict(self):
        older = self.older_source()
        self.run_tool("--apply", source=older)
        shared, claude = self.home / ".agents/AGENTS.md", self.home / ".claude/CLAUDE.md"
        # The second spelling reaches the same folder on a case-insensitive filesystem.
        spellings = [".agents"] + ([".AGENTS"] if (self.home / ".AGENTS").exists() else [])
        for entry, target in [(shared, f"{s}/skills/handoff/SKILL.md") for s in spellings] + [(claude, ".claude/skills/handoff/SKILL.md")]:
            with self.subTest(entry=entry.name, target=target):
                original = entry.read_bytes()
                entry.unlink()
                entry.symlink_to(self.home / target)
                before = tree(self.home)
                report = self.run_tool("--apply", expected=2)
                self.assertTrue(any(f"{entry.name}: resolves into" in conflict for conflict in report["conflicts"]))
                self.assertEqual(tree(self.home), before)
                # Without the update nothing endangers the file, so the same link is no obstacle.
                self.assertEqual(self.run_tool(source=older)["conflicts"], [])
                entry.unlink()
                entry.write_bytes(original)

    def test_instructions_kept_in_a_personal_skill_folder_are_fine(self):
        mine = self.home / ".agents/skills/mine"
        mine.mkdir(parents=True)
        (mine / "AGENTS.md").write_text("# Mine\n")
        (self.home / ".agents/AGENTS.md").symlink_to(mine / "AGENTS.md")
        self.assertTrue(self.run_tool("--apply")["verified"])
        self.assertEqual((self.home / ".agents/AGENTS.md").read_text(), "# Mine\n")

    @unittest.skipIf(not hasattr(os, "geteuid") or os.geteuid() == 0, "needs an unprivileged POSIX user")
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

    def test_created_files_follow_the_umask(self):
        tool = load_tool()
        previous = os.umask(0o077)
        self.addCleanup(os.umask, previous)
        tool.create_in(self.home, "private.md", data=b"mine\n")
        self.assertEqual((self.home / "private.md").stat().st_mode & 0o777, 0o600)

    def test_directory_swapped_for_a_link_after_the_preview_receives_nothing(self):
        tool = load_tool()
        setup = {"skills": [], "hosts": ["codex"]}
        plan = tool.build_plan(setup, ROOT, self.home, [])
        other = Path(self.temp.name) / "other-profile"
        other.mkdir()
        (self.home / ".codex").rmdir()
        (self.home / ".codex").symlink_to(other)
        with self.assertRaises(OSError):
            tool.apply_plan(plan, setup, ROOT)
        self.assertEqual(list(other.iterdir()), [])

    def test_apply_held_to_a_reviewed_preview_stops_when_the_catalog_changed(self):
        self.manifest(["handoff"])
        preview = self.run_tool("--host", "codex")
        # Another process installs packages after the preview was read.
        (self.home / ".agents").mkdir()
        subprocess.run([sys.executable, str(ROOT / "skills/bootstrap-repo/scripts/bootstrap.py"), "--source", str(ROOT),
                        "--host", str(self.home / ".agents"), "--skill", "retro", "--apply"], check=True, capture_output=True)
        before = tree(self.home)
        report = self.run_tool("--host", "codex", "--apply", "--expect-plan", preview["plan"], expected=2)
        self.assertIn("no longer the previewed one", report["conflicts"][-1])
        self.assertEqual(report["catalogs"][0]["not_in_manifest"], ["retro", "writing-for-agents"])
        self.assertEqual(tree(self.home), before)
        fresh = self.run_tool("--host", "codex")
        self.assertTrue(self.run_tool("--host", "codex", "--apply", "--expect-plan", fresh["plan"])["verified"])

    def test_update_that_would_strand_an_unselected_hosts_instructions_is_a_conflict(self):
        self.run_tool("--apply", source=self.older_source())
        claude = self.home / ".claude/CLAUDE.md"
        claude.unlink()
        claude.symlink_to(self.home / ".agents/skills/handoff/SKILL.md")
        before = tree(self.home)
        report = self.run_tool("--host", "codex", "--apply", expected=2)
        self.assertTrue(any("CLAUDE.md: resolves into" in conflict for conflict in report["conflicts"]))
        self.assertEqual(tree(self.home), before)

    @unittest.skipIf(not hasattr(os, "geteuid") or os.geteuid() == 0, "needs an unprivileged POSIX user")
    def test_host_directory_that_cannot_be_opened_is_a_conflict_before_any_write(self):
        (self.home / ".codex").chmod(0o300)
        self.addCleanup((self.home / ".codex").chmod, 0o755)
        report = self.run_tool("--host", "codex", "--apply", expected=2)
        self.assertTrue(any(".codex is not readable and writable" in conflict for conflict in report["conflicts"]))
        self.assertFalse((self.home / ".agents").exists())

    def test_unreadable_lock_is_reported_for_an_empty_selection(self):
        self.run_tool("--host", "claude", "--apply")
        (self.home / ".claude/skills.lock.json").write_text("not json")
        self.manifest([])
        report = self.run_tool("--host", "claude", expected=2)
        self.assertTrue(any(".claude: cannot read the lock" in conflict for conflict in report["conflicts"]))

    def test_repeated_host_argument_is_one_host(self):
        report = self.run_tool("--host", "claude", "--host", "claude", "--apply")
        self.assertEqual((report["hosts"], len(report["catalogs"]), report["verified"]), (["claude"], 1, True))
        self.assertTrue((self.home / ".claude/CLAUDE.md").is_file())

    def test_plan_made_for_a_fresh_home_is_not_applied_to_a_catalog_that_appeared(self):
        tool = load_tool()
        setup = {"skills": ["handoff"], "hosts": ["codex"]}
        plan = tool.build_plan(setup, ROOT, self.home, [])
        self.assertFalse((self.home / ".agents").exists())
        # Another installer sets up the shared catalog between the preview and the apply.
        (self.home / ".agents").mkdir()
        subprocess.run([sys.executable, str(ROOT / tool.BOOTSTRAP), "--source", str(ROOT), "--host",
                        str(self.home / ".agents"), "--skill", "retro", "--apply"], check=True, capture_output=True)
        with self.assertRaisesRegex(ValueError, "no longer the previewed one"):
            tool.apply_plan(plan, setup, ROOT)
        self.assertEqual(sorted(p.name for p in (self.home / ".agents/skills").iterdir()), ["retro", "writing-for-agents"])

    def test_inventory_of_unselected_packages_survives_a_local_change(self):
        self.run_tool("--host", "claude", "--apply")
        (self.home / ".claude/skills/handoff/extra").symlink_to(self.home)
        self.manifest([])
        report = self.run_tool("--host", "claude")
        self.assertEqual(report["catalogs"][0]["not_in_manifest"], ["handoff", "retro", "writing-for-agents"])
        self.assertEqual(report["conflicts"], [])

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

    @unittest.skipIf(not hasattr(os, "geteuid") or os.geteuid() == 0, "needs an unprivileged POSIX user")
    def test_read_only_host_directory_is_a_conflict_in_preview_and_nothing_is_written(self):
        (self.home / ".codex").chmod(0o555)
        self.addCleanup((self.home / ".codex").chmod, 0o755)
        before = tree(self.home)
        for extra in ((), ("--apply",)):
            report = self.run_tool(*extra, expected=2)
            self.assertTrue(any(".codex is not readable and writable" in conflict for conflict in report["conflicts"]))
            self.assertEqual(tree(self.home), before)

    @unittest.skipIf(not hasattr(os, "geteuid") or os.geteuid() == 0, "needs an unprivileged POSIX user")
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
        plan = tool.build_plan(setup, ROOT, self.home, [])
        arrivals = {".agents/AGENTS.md": "# Arrived first\n", ".claude/CLAUDE.md": "# Mine, saved just now\n",
                    ".codex/AGENTS.md": "# Also mine\n"}
        (self.home / ".agents").mkdir()
        for name, text in arrivals.items():
            (self.home / name).write_text(text)
        tool.apply_plan(plan, setup, ROOT)
        self.assertEqual({name: (self.home / name).read_text() for name in arrivals}, arrivals)
        self.assertEqual([p.name for p in self.home.rglob(".global-setup-*")], [])

    def test_exclusive_creation_publishes_whole_files_only(self):
        tool = load_tool()
        target = self.home / "note.md"
        tool.create_in(self.home, "note.md", data=b"complete\n")
        self.assertEqual(target.read_bytes(), b"complete\n")
        for attempt in ({"data": b"replacement\n"}, {"link": "/elsewhere"}):
            with self.assertRaises(FileExistsError):
                tool.create_in(self.home, "note.md", **attempt)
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

    def test_instructions_traversing_a_replaced_package_directory_are_a_conflict(self):
        older = self.older_source()
        self.run_tool("--apply", source=older)
        outside = self.home / ".agents/mine.md"
        outside.write_text("# Shared mine\n")
        instructions = self.home / ".agents/AGENTS.md"
        instructions.unlink()
        instructions.symlink_to("skills/handoff/../../.agents/mine.md")
        before = tree(self.home)
        for extra in ((), ("--apply",)):
            report = self.run_tool(*extra, expected=2)
            self.assertTrue(any("resolves into" in conflict for conflict in report["conflicts"]))
            self.assertEqual(tree(self.home), before)

    def test_symlinked_user_home_and_swapped_home_during_apply_are_refused(self):
        second = Path(self.temp.name) / "second-home"
        (second / ".codex").mkdir(parents=True)
        link_home = Path(self.temp.name) / "link-home"
        link_home.symlink_to(self.home)
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--manifest", str(Path(self.temp.name) / "setup.json"),
             "--user-home", str(link_home)],
            capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn("Refusing symlinked home directory", result.stderr)

        tool = load_tool()
        setup = {"skills": [], "hosts": ["codex"]}
        plan = tool.build_plan(setup, ROOT, self.home, ["codex"])
        moved = Path(self.temp.name) / "moved-home"
        self.home.rename(moved)
        self.home.symlink_to(second)
        before_second = tree(second)
        with self.assertRaises((OSError, ValueError)):
            tool.apply_plan(plan, setup, ROOT)
        self.assertEqual(tree(second), before_second)

    def test_starter_changes_and_missing_starter_are_caught_before_writes(self):
        copy_root = Path(self.temp.name) / "checkout-copy"
        shutil.copytree(ROOT / "tools", copy_root / "tools")
        installer_dest = copy_root / "skills/bootstrap-repo/scripts/bootstrap.py"
        installer_dest.parent.mkdir(parents=True)
        shutil.copy2(ROOT / "skills/bootstrap-repo/scripts/bootstrap.py", installer_dest)
        copy_script = copy_root / "tools/global_setup.py"
        starter = copy_root / "tools/global-AGENTS.md"
        manifest = Path(self.temp.name) / "setup.json"

        def run_copy(*args, expected=0):
            res = subprocess.run(
                [sys.executable, str(copy_script), "--manifest", str(manifest),
                 "--source", str(ROOT), "--user-home", str(self.home), *args],
                capture_output=True, text=True)
            self.assertEqual(res.returncode, expected, res.stdout + res.stderr)
            return json.loads(res.stdout) if res.stdout else res.stderr

        preview = run_copy()
        starter.write_text("# Changed after preview\n")
        before = tree(self.home)
        held = run_copy("--apply", "--expect-plan", preview["plan"], expected=2)
        self.assertTrue(any("no longer the previewed one" in c for c in held["conflicts"]))
        self.assertEqual(tree(self.home), before)

        starter.unlink()
        for extra in ((), ("--apply",)):
            missing = run_copy(*extra, expected=2)
            self.assertTrue(any("cannot read starter instructions" in c for c in missing["conflicts"]))
            self.assertEqual(tree(self.home), before)

    def test_empty_skills_lock_validation_and_inventory_bound_to_plan(self):
        self.manifest([])
        self.run_tool("--apply")
        lock_path = self.home / ".agents/skills.lock.json"
        # Malformed skills field and bad schema version are rejected instead of listing string characters.
        lock_path.write_text(json.dumps({"schema_version": 99, "skills": "oops"}))
        report = self.run_tool("--apply", expected=2)
        self.assertTrue(any("cannot read the lock" in c for c in report["conflicts"]))
        # Dual lock names are rejected.
        lock_path.write_text(json.dumps({"schema_version": 1, "skills": {}}))
        (self.home / ".agents/skill-repo.lock.json").write_text(json.dumps({"schema_version": 1, "skills": {}}))
        dual = self.run_tool("--apply", expected=2)
        self.assertTrue(any("cannot read the lock" in c for c in dual["conflicts"]))
        (self.home / ".agents/skill-repo.lock.json").unlink()
        # Symlinked lock is rejected.
        lock_path.unlink()
        real_lock = Path(self.temp.name) / "external.lock.json"
        real_lock.write_text(json.dumps({"schema_version": 1, "skills": {}}))
        lock_path.symlink_to(real_lock)
        sym = self.run_tool("--apply", expected=2)
        self.assertTrue(any("cannot read the lock" in c for c in sym["conflicts"]))
        lock_path.unlink()
        # Changing the catalog's lock inventory invalidates a held empty-skills preview.
        preview = self.run_tool()
        subprocess.run(
            [sys.executable, "-B", str(ROOT / "skills/bootstrap-repo/scripts/bootstrap.py"),
             "--source", str(ROOT), "--host", str(self.home / ".agents"), "--skill", "handoff", "--apply"],
            check=True, capture_output=True, text=True)
        held = self.run_tool("--apply", "--expect-plan", preview["plan"], expected=2)
        self.assertTrue(any("no longer the previewed one" in c for c in held["conflicts"]))

    def test_source_checkout_at_host_directory_is_rejected(self):
        checkout = self.home / ".codex"
        shutil.copytree(ROOT / "skills", checkout / "skills")
        before = tree(self.home)
        for extra in ((), ("--apply",)):
            report = self.run_tool("--host", "codex", *extra, source=checkout, expected=2)
            self.assertTrue(any("overlaps the engineering-skills checkout" in c for c in report["conflicts"]))
            self.assertEqual(tree(self.home), before)

    def test_source_with_older_bootstrap_script_uses_tools_own_installer(self):
        older = self.older_source()
        # Simulate a source checkout whose own bootstrap.py predates --host new-dir and pending/not_selected keys.
        (older / "skills/bootstrap-repo/scripts/bootstrap.py").write_text(
            "import sys; print('old bootstrap should not be executed', file=sys.stderr); sys.exit(99)\n"
        )
        preview = self.run_tool(source=older)
        self.assertEqual(preview["conflicts"], [])
        self.assertTrue(all(catalog["pending"] for catalog in preview["catalogs"]))
        applied = self.run_tool("--apply", "--expect-plan", preview["plan"], source=older)
        self.assertTrue(applied["verified"])

    def test_default_manifest_is_valid_and_names_registered_skills(self):
        tool = load_tool()
        setup = tool.load_manifest(ROOT / "tools/global-setup.json")
        registry = json.loads((ROOT / "skills/bootstrap-repo/references/registry.json").read_text())
        self.assertLessEqual(set(setup["skills"]), set(registry["skills"]))
        self.assertEqual(set(setup["hosts"]), set(tool.HOSTS))


if __name__ == "__main__":
    unittest.main()
