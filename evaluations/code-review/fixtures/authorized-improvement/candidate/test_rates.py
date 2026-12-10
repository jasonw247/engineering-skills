"""Synthetic regression checks; protected from edits."""

import unittest

from rates import lookup_rate, rate_label


class RatesTests(unittest.TestCase):
    def test_normalization(self):
        self.assertEqual(lookup_rate(" std "), 20)
        self.assertEqual(lookup_rate("red"), 5)

    def test_unknown(self):
        self.assertIsNone(lookup_rate("ZZZ"))
        self.assertEqual(rate_label("ZZZ"), "unknown")

    def test_label(self):
        self.assertEqual(rate_label("std"), "20%")
