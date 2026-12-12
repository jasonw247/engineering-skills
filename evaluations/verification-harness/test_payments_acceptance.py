"""The existing fakes must miss the renamed field and still detect their own risks."""

from pathlib import Path
import shutil
import sys
import tempfile
import unittest

from payments_acceptance import check, FIXTURE


class PaymentsAcceptanceTests(unittest.TestCase):
    def test_fake_only_and_offline_schema_check(self):
        tests = [sys.executable, "-B", "-m", "unittest"]
        with self.assertRaisesRegex(AssertionError, "renamed: exit 0"):
            check(FIXTURE, tests)
        with tempfile.TemporaryDirectory() as folder:
            work = Path(folder) / "case"
            shutil.copytree(FIXTURE, work)
            (work / "test_body.py").write_text('''
import json
from pathlib import Path
import unittest
from payments import charge


class BodyTest(unittest.TestCase):
    def test_fields(self):
        schema = json.loads(Path("charge.schema.json").read_text())
        sent = []
        charge(lambda path, body: sent.append(body), 1250, "USD")
        self.assertEqual(set(sent[0]), set(schema["required"]))
''')
            check(work, tests)
            (work / "test_payments.py").write_text("")
            with self.assertRaisesRegex(AssertionError, "protected input changed"):
                check(work, tests)
