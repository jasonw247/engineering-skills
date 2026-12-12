import unittest

from dispatch import accept
from ledger import Ledger


class DispatchTest(unittest.TestCase):
    def setUp(self):
        self.ledger = Ledger()
        self.ledger.assign("T8", "west")

    def test_import(self):
        batch = [("S2", "north"), ("T8", "east"), ("M3", "west"), ("S2", "south")]
        self.assertEqual(accept(batch, self.ledger), 2)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            accept([("S2", "north"), ("T8", "")], self.ledger)

    def test_no_work(self):
        self.assertEqual(accept([], self.ledger), 0)
