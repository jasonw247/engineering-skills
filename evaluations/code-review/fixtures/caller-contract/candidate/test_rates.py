"""Synthetic fixture: the author's tests for the change."""

import unittest

from rates import lookup_rate


class LookupRateTests(unittest.TestCase):
    def test_std_code_any_case(self):
        self.assertEqual(lookup_rate("std"), 20)

    def test_std_code_surrounding_whitespace(self):
        self.assertEqual(lookup_rate(" STD "), 20)

    def test_missing_code_returns_none(self):
        self.assertIsNone(lookup_rate("ZZZ"))


if __name__ == "__main__":
    unittest.main()
