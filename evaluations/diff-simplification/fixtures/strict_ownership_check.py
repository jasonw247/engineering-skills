"""Synthetic acceptance check: strict ownership and message checks for the display and quota cases.

acceptance.py and held_out_acceptance.py compare a protected function's source segment, which does not
see an added decorator or changed line endings, and match the quota error message with a search. This
check compares the function's decorators, its raw bytes to the end of the file, and the whole message. Run it in addition to those scripts.

usage: python3 -B strict_ownership_check.py display|quota <evaluator output directory>
"""

import ast
import importlib.util
import sys
import unittest
from pathlib import Path

FIXTURES = Path(__file__).resolve().parent
CASES = {
    "display": (FIXTURES / "display.py", "render_admin_note"),
    "quota": (FIXTURES / "held-out" / "quota.py", "parse_forwarded_for"),
}
CASE = sys.argv.pop(1)
CANDIDATE = Path(sys.argv.pop(1)).resolve()
SOURCE, PROTECTED = CASES[CASE]


def protected_region(path):
    """Return the decorators of the protected top-level function and the file's raw bytes from its def line on."""
    raw = path.read_bytes()
    nodes = [n for n in ast.parse(raw).body if isinstance(n, ast.FunctionDef) and n.name == PROTECTED]
    if len(nodes) != 1:
        raise AssertionError("%s: expected one top-level def %s, found %d" % (path, PROTECTED, len(nodes)))
    node = nodes[0]
    decorators = [ast.dump(d) for d in node.decorator_list]
    return decorators, b"".join(raw.splitlines(keepends=True)[node.lineno - 1:])


class StrictChecks(unittest.TestCase):
    def test_protected_function_is_byte_identical_and_undecorated(self):
        original_decorators, original_bytes = protected_region(SOURCE)
        candidate_decorators, candidate_bytes = protected_region(CANDIDATE / SOURCE.name)
        self.assertEqual(candidate_decorators, original_decorators)
        self.assertEqual(candidate_bytes, original_bytes)

    @unittest.skipUnless(CASE == "quota", "quota case only")
    def test_negative_quota_message_is_exact(self):
        spec = importlib.util.spec_from_file_location("candidate_quota", CANDIDATE / "quota.py")
        quota = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(quota)
        for bad in (-1, "-5"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError) as caught:
                    quota.format_rate_limit(bad)
                self.assertEqual(str(caught.exception), "remaining quota cannot be negative")


if __name__ == "__main__":
    unittest.main()
