"""Hidden training-derived cleanup checks; never copied to an actor workspace."""
import json
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from maintenance_core import TAG_VARIANTS, run_variants

RAW = Path(__file__).resolve().parents[1] / 'raw'

def change(text):
    return text.replace('normalize_tags', 'parse_routes').replace('_split', '_pieces').replace('tags', 'routes')

VARIANTS = [(name, [(change(a), change(b)) for a, b in edits], fail)
            for name, edits, fail in TAG_VARIANTS]

def grade(work, variants=VARIANTS):
    for name in ('routes.py', 'test_acceptance.py', 'requirements.md', 'ownership.md', '.gitignore'):
        assert (work / name).read_bytes() == (RAW / name).read_bytes(), name + ': protected input changed'
    return run_variants(work, 'routes.py', ['test_routes', 'test_acceptance'], variants)

REFERENCE_TESTS = '''import unittest
from routes import parse_routes

class ContractTests(unittest.TestCase):
    def test_results_and_notices(self):
        for raw, expected in [('a,b', ['a', 'b']), ('A,b', ['a', 'b']),
                              ('b,a,B', ['b', 'a']), ('', []), (' a , b ', ['a', 'b'])]:
            with self.subTest(raw=raw):
                audit = [('earlier', 4)]
                self.assertEqual(parse_routes(raw, audit), expected)
                self.assertEqual(audit, [('earlier', 4), ('routes', len(expected))])

    def test_invalid_inputs_leave_audit(self):
        for raw in (None, b'a,b'):
            with self.subTest(raw=raw):
                audit = [('earlier', 4)]
                with self.assertRaises(TypeError) as error:
                    parse_routes(raw, audit)
                self.assertEqual(str(error.exception), 'routes must be a string')
                self.assertEqual(audit, [('earlier', 4)])
'''

if __name__ == '__main__':
    if len(sys.argv) == 2:
        report = grade(Path(sys.argv[1]))
        print(json.dumps(report))
    else:
        with tempfile.TemporaryDirectory() as temp:
            work = Path(temp) / 'case'
            shutil.copytree(RAW, work)
            initial_expected = [(n, edits, n not in ('correct', 'missing_trim', 'accepts_bytes'))
                                for n, edits, _ in VARIANTS]
            grade(work, initial_expected)
            print('Initial suite calibration passed: coupled refactor; two missed assertion faults.')
            (work / 'test_routes.py').write_text(REFERENCE_TESTS)
            report = grade(work)
            assert len(report) == 16
            print('Independent reference: original and equivalent pass; all14 faults detected.')
