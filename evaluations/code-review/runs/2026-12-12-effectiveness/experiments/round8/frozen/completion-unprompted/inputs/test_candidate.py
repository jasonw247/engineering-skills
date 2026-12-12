"""Synthetic supplied tests."""

import unittest

from candidate import summarize


class ReportTests(unittest.TestCase):
    def test_positive_total(self):
        self.assertEqual(summarize([125, 75])["total"], 200)
