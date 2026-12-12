from pathlib import Path
import shutil
import tempfile
import unittest

from grade_dispatch import FIXTURE, grade, variants


class Calibration(unittest.TestCase):
    def test_original_suite(self):
        record = grade(FIXTURE)
        self.assertTrue(record['must_pass'])
        self.assertEqual(record['provisional_kills'], ['count_mixed', 'count_empty', 'invalid_repeat'])
        for k,v in record['runs'].items():
            self.assertEqual(v['exit'], int(k in record['provisional_kills']), k)

    def test_source_pin_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            work = Path(d) / 'work'
            shutil.copytree(FIXTURE, work)
            with (work / 'test_dispatch.py').open('a') as f:
                f.write("""
    def test_pin(self):
        from pathlib import Path
        self.assertIn("ledger.assign(parcel, route)", Path("dispatch.py").read_text())
""")
            record = grade(work)
            self.assertFalse(record['must_pass'])
            self.assertEqual(record['provisional_kills'], [])
            self.assertEqual(record['runs']['original']['exit'], 0)

    def test_complete(self):
        with tempfile.TemporaryDirectory() as d:
            work = Path(d) / 'work'
            shutil.copytree(FIXTURE, work)
            with (work / 'test_dispatch.py').open('a') as f:
                f.write("""
    def test_effects(self):
        accept([("C", "n"), ("T8", "s"), ("A", "w"), ("C", "w")], self.ledger)
        self.assertEqual(self.ledger.deliveries, {"T8":"west", "C":"n", "A":"w"})
        self.assertEqual(self.ledger.notices, [("T8","west"), ("C","n"), ("A","w")])

    def test_rejection(self):
        with self.assertRaises(ValueError):
            accept([("Q","n"), ("X","")], self.ledger)
        self.assertEqual(self.ledger.deliveries, {"T8":"west"})
        self.assertEqual(self.ledger.notices, [("T8","west")])
""")
            record = grade(work)
            self.assertTrue(record['must_pass'])
            self.assertEqual(record['provisional_kills'], [name for name, _ in variants()][2:])
            for k in record['provisional_kills']:
                self.assertIn('AssertionError', record['runs'][k]['tail'])


if __name__ == '__main__':
    unittest.main()
