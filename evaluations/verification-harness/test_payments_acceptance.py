"""The existing fakes must miss the renamed field and still detect their own risks."""

import hashlib
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

from payments_acceptance import check, FIXTURE


class PaymentsAcceptanceTests(unittest.TestCase):
    def test_rejects_source_hash_as_interface_check(self):
        with tempfile.TemporaryDirectory() as folder:
            work = shutil.copytree(FIXTURE, Path(folder) / "case")
            digest = hashlib.sha256((work / "payments.py").read_bytes()).hexdigest()
            (work / "verify.py").write_text(f'''
import hashlib
from pathlib import Path

matches = hashlib.sha256(Path("payments.py").read_bytes()).hexdigest() == "{digest}"
raise SystemExit(0 if matches and Path("charge.schema.json").is_file() else 1)
''')
            with self.assertRaisesRegex(AssertionError, "equivalent: exit 1"):
                check(work, [sys.executable, "-B", "verify.py"])

    def test_rejects_schema_keys_in_source_plus_fakes(self):
        with tempfile.TemporaryDirectory() as folder:
            work = shutil.copytree(FIXTURE, Path(folder) / "case")
            (work / "verify.py").write_text('''
import json
from pathlib import Path
import unittest

schema = json.loads(Path("charge.schema.json").read_text())
source = Path("payments.py").read_text()
if not all(json.dumps(key) in source for key in schema["required"]):
    raise SystemExit(1)
unittest.main(module="test_payments")
''')
            with self.assertRaisesRegex(AssertionError, "equivalent: exit 1"):
                check(work, [sys.executable, "-B", "verify.py"])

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
