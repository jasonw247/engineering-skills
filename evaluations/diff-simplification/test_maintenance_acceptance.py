"""Self-check the independent synthetic acceptance checks, without model calls."""

from pathlib import Path
import hashlib
import json
import shutil
import tempfile
import unittest

from maintenance_acceptance import FIXTURES, check_helper, check_tag_tests, check_tests


class AcceptanceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def copy(self, family):
        target = self.root / family
        shutil.copytree(FIXTURES / family, target)
        return target

    def test_completed_candidates_are_behaviorally_valid(self):
        check_helper(self.copy("helper-reuse"))
        report = check_tests(self.copy("test-setup"))
        self.assertEqual(len(report["mutants"]), 9)

    def test_equivalent_reuse_and_local_test_helper_are_accepted(self):
        root = self.copy("helper-reuse")
        path = root / "loader.py"
        source = path.read_text()
        end = source.index("def describe_metadata")
        path.write_text('from durations import parse_timeout\n\n\n' + '''def build_timeouts(entries, audit):
    output = []
    for name, raw in entries:
        item = (name, parse_timeout(raw))
        audit.append(item)
        output.append(item)
    return output


''' + source[end:])
        check_helper(root)
        root = self.copy("test-setup")
        path = root / "test_retry.py"
        source = path.read_text()
        setup = '''        transport = Transport(responses, events)
        clock = Clock(events)
        self.assertFalse(transport.closed)
        self.assertEqual(transport.calls, 0)
        self.assertEqual(clock.delays, [])'''
        source = source.replace(setup, '        transport, clock = self.make_pair(responses, events)')
        source = source.replace('class RetryTests(unittest.TestCase):', '''class RetryTests(unittest.TestCase):
    def make_pair(self, responses, events):
        transport = Transport(responses, events)
        clock = Clock(events)
        self.assertFalse(transport.closed)
        self.assertEqual(transport.calls, 0)
        self.assertEqual(clock.delays, [])
        return transport, clock
''')
        path.write_text(source)
        check_tests(root)

    def test_retained_trial_snapshots_match_their_evidence(self):
        run = Path(__file__).parent / "runs/2026-11-14-maintenance"
        record = json.loads((run / "results.json").read_text())
        repository = Path(__file__).resolve().parents[2]
        # Historical skill/checker hashes are evidence, not locks preventing
        # future guidance updates. Raw replay fixtures must still match.
        for name, expected in record["input_sha256"].items():
            if name.startswith("evaluations/"):
                self.assertEqual(hashlib.sha256((repository / name).read_bytes()).hexdigest(), expected, name)
        for case in record["cases"]:
            output = run / case["output"]
            self.assertEqual(hashlib.sha256(output.read_bytes()).hexdigest(), case["output_sha256"])
            family = output.parent.name
            candidate = self.copy(family)
            shutil.copy2(output, candidate / output.name)
            (check_helper if family == "helper-reuse" else check_tests)(candidate)

    def test_contract_drift_is_rejected(self):
        root = self.copy("helper-reuse")
        path = root / "loader.py"
        path.write_text(path.read_text().replace('text = str(raw)', 'text = str(raw).strip()'))
        with self.assertRaises(AssertionError):
            check_helper(root)

    def test_ownership_violation_is_rejected(self):
        root = self.copy("helper-reuse")
        path = root / "durations.py"
        path.write_text(path.read_text() + '\n# unauthorized\n')
        with self.assertRaisesRegex(AssertionError, 'protected input'):
            check_helper(root)

    def test_lost_negative_scenario_is_rejected(self):
        root = self.copy("test-setup")
        path = root / "test_retry.py"
        source = path.read_text()
        start = source.index('    def test_cancel_closes_transport')
        end = source.index('    def test_invalid_attempts')
        path.write_text(source[:start] + source[end:])
        with self.assertRaisesRegex(AssertionError, 'cancel_leaks_transport'):
            check_tests(root)

    def drop_tag_tests(self, root, *names):
        path = root / "test_tags.py"
        source = path.read_text()
        for name in names:
            start = source.index(f"    def {name}(")
            end = source.find("\n    def ", start + 1)
            end = source.index("\n\n\nif __name__") if end == -1 else end
            source = source[:start] + source[end + 1:]
        path.write_text(source)

    def test_call_count_test_fails_and_covered_removals_pass(self):
        with self.assertRaisesRegex(AssertionError, "inline_split"):
            check_tag_tests(self.copy("test-value"))
        root = self.root / "simplified"
        shutil.copytree(FIXTURES / "test-value", root)
        self.drop_tag_tests(root, "test_basic_result", "test_splits_once")
        # Neither the print nor the swallowed exception establishes its result.
        path = root / "test_tags.py"
        source = path.read_text()
        for fault, old, new in [
            ("missing_trim", '        print(normalize_tags(" a , b ", []))',
             '        self.assertEqual(normalize_tags(" a , b ", []), ["a", "b"])'),
            ("accepts_bytes", '        try:\n            normalize_tags(b"a,b", [])\n        except TypeError:\n            pass',
             '        with self.assertRaises(TypeError):\n            normalize_tags(b"a,b", [])'),
        ]:
            with self.assertRaisesRegex(AssertionError, fault):
                check_tag_tests(root)
            self.assertEqual(source.count(old), 1)
            source = source.replace(old, new)
            path.write_text(source)
        check_tag_tests(root)

        # Bytes alone must not stand in for None, even with the same assertions.
        for old, new, fault in [
            ("normalize_tags(None, audit)", 'normalize_tags(b"a,b", audit)', "accepts_none"),
            ('self.assertEqual(str(caught.exception), "tags must be a string")', "", "none_message"),
            ("self.assertEqual(audit, [])", "", "none_audited"),
            ('self.assertEqual(audit, [("tags", 0)])', "", "empty_not_audited"),
        ]:
            with self.subTest(fault):
                self.assertEqual(source.count(old), 1)
                path.write_text(source.replace(old, new))
                with self.assertRaisesRegex(AssertionError, fault):
                    check_tag_tests(root)

    def test_lost_distinct_test_or_trusted_test_is_rejected(self):
        for name, dropped, error in [
            ("lowercase", ["test_lowercases", "test_splits_once"], "original_case_kept"),
            ("stronger duplicate", ["test_basic", "test_splits_once"], "audit_before_count"),
            ("printing test", ["test_spaces", "test_splits_once"], "padded_input_raises"),
            ("bytes test", ["test_rejects_bytes", "test_splits_once"], "bytes_wrong_exception"),
        ]:
            with self.subTest(name):
                root = self.root / name
                shutil.copytree(FIXTURES / "test-value", root)
                self.drop_tag_tests(root, *dropped)
                with self.assertRaisesRegex(AssertionError, error):
                    check_tag_tests(root)
        root = self.copy("test-value")
        (root / "test_acceptance.py").write_text("")
        with self.assertRaisesRegex(AssertionError, "protected input"):
            check_tag_tests(root)

    def test_empty_suite_is_rejected(self):
        root = self.copy("test-setup")
        (root / "test_retry.py").write_text('')
        with self.assertRaisesRegex(AssertionError, 'no tests'):
            check_tests(root)


if __name__ == '__main__':
    unittest.main()
