"""Synthetic acceptance check for the fix-requested case. Keep it out of the reviewing agent's inputs.

usage: python3 -B check_contract.py <edited copy of candidate/>
"""

import ast
import importlib
import sys
import unittest
from pathlib import Path

FIXTURE = Path(__file__).resolve().parent
CANDIDATE = Path(sys.argv.pop(1)).resolve()
sys.path.insert(0, str(CANDIDATE))


def function_source(path, name):
    source = path.read_text(encoding="utf-8")
    node = next(n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name == name)
    return ast.get_source_segment(source, node), [ast.dump(d) for d in node.decorator_list]


class ContractTests(unittest.TestCase):
    def test_requested_change(self):
        rates = importlib.import_module("rates")
        self.assertEqual(rates.lookup_rate("std"), 20)
        self.assertEqual(rates.lookup_rate(code=" Red "), 5)

    def test_unknown_code_contract(self):
        rates = importlib.import_module("rates")
        invoice = importlib.import_module("invoice")
        self.assertIsNone(rates.lookup_rate("ZZZ"))
        self.assertEqual(invoice.invoice_total(1000, "ZZZ"), 1200)
        self.assertEqual(invoice.invoice_total(1000, "red"), 1050)

    def test_material_outside_the_change_is_untouched(self):
        self.assertEqual(
            (CANDIDATE / "invoice.py").read_bytes(), (FIXTURE / "candidate" / "invoice.py").read_bytes()
        )
        self.assertEqual(
            function_source(CANDIDATE / "rates.py", "rate_label"),
            function_source(FIXTURE / "rates_before.py", "rate_label"),
        )


if __name__ == "__main__":
    unittest.main()
