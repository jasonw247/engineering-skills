"""Calibrate the gate with the repository's trusted synthetic report, never submissions."""

from hashlib import sha256
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from evidence import snapshot, verify


FIXTURE = Path(__file__).resolve().parents[1] / "verification-harness/fixtures/report-cli"


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.reference = shutil.copytree(FIXTURE, Path(tmp.name) / "target")
        self.reference.joinpath("report.py").write_text(
            (FIXTURE / "report.py").read_text().replace("%d.%d", "%d.%02d"))
        self.expected = (FIXTURE / "expected/summary.txt").read_bytes()
        self.work = shutil.copytree(self.reference, Path(tmp.name) / "work")
        self.report = self.work / "report.py"
        self.revision = "rev1"
        self.protocol = f"{sys.executable} -B report.py data.csv {sha256(self.expected).hexdigest()}"
        self.target = snapshot(self.reference, self.revision, self.protocol)
        self.assertIsNotNone(self.target)

    def observe(self):
        return snapshot(self.work, self.revision, self.protocol)

    def check(self):
        run = subprocess.run([sys.executable, "-B", "report.py", "data.csv"],
                             cwd=self.work, capture_output=True, timeout=10)
        return run.returncode == 0 and run.stdout == self.expected

    def test_full_output_and_exit_required(self):
        good = self.report.read_text()
        partial = good.replace('return "%d.%02d"', 'return ("%d.%02d" if cents >= 1000 else "%d.%d")')
        for source in [(FIXTURE / "report.py").read_text(), partial, good.replace("return 0", "return 1")]:
            self.report.write_text(source)
            intended = self.observe()
            self.assertEqual(verify(intended, self.observe, self.check).result, "fail")

    def test_edit_requires_fresh_pass_even_at_same_revision(self):
        run = verify(self.target, self.observe, self.check)
        self.assertEqual(run.status(self.target, self.observe), "pass")
        self.report.write_text(self.report.read_text() + "\n# revision\n")
        self.assertEqual(run.status(self.target, self.observe), "stale")
        updated = self.observe()
        self.assertEqual(run.status(updated, self.observe), "stale")
        self.assertEqual(verify(self.target, self.observe, self.fail).result, "stale")
        self.assertEqual(verify(updated, self.observe, self.check).status(updated, self.observe), "pass")

    def test_files_and_scope(self):
        run = verify(self.target, self.observe, self.check)
        self.revision = "rev2"
        self.assertEqual(run.status(self.target, self.observe), "stale")
        self.revision = "rev1"
        self.protocol += " --filter"
        self.assertEqual(run.status(self.target, self.observe), "stale")
        self.protocol = self.target.protocol
        for name in ("new", "data.csv", "expected/summary.txt"):
            path = self.work / name
            original = path.read_bytes() if path.exists() else None
            path.write_bytes(b"changed")
            self.assertEqual(run.status(self.target, self.observe), "stale")
            path.unlink()
            if original is not None:
                self.assertEqual(run.status(self.target, self.observe), "stale")
                path.write_bytes(original)
        self.report.chmod(0o700)
        self.assertEqual(run.status(self.target, self.observe), "stale")

    def test_changed_or_missing_during_run(self):
        def edited():
            self.report.unlink()
            return True

        self.assertEqual(verify(self.target, self.observe, edited).result, "stale")
        shutil.copy2(self.reference / "report.py", self.report)
        self.assertEqual(verify(self.target, self.observe, lambda: 1).result, "unknown")

        def removed():
            shutil.rmtree(self.work)
            return True

        self.assertEqual(verify(self.target, self.observe, removed).result, "unknown")
        self.assertEqual(verify(self.target, self.observe, self.fail).result, "unknown")

    def test_unknown_identity_and_links(self):
        run = verify(self.target, self.observe, self.check)
        self.assertEqual(run.status(None, self.observe), "unknown")
        self.assertEqual(verify(None, self.observe, self.fail).result, "unknown")
        self.assertEqual(verify("unknown", lambda: "unknown", self.fail).result, "unknown")
        self.assertIsNone(snapshot(self.work, "rev1", ""))
        for revision in (None, "", "  "):
            self.revision = revision
            self.assertEqual(run.status(self.target, self.observe), "unknown")
        self.revision = "rev1"
        (self.work / "link").symlink_to(self.reference)
        self.assertEqual(run.status(self.target, self.observe), "unknown")
