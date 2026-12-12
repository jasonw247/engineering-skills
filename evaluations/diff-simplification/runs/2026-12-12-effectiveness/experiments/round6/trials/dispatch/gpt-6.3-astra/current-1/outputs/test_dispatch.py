import unittest

from dispatch import accept
from ledger import Ledger


class DispatchTest(unittest.TestCase):
    def setUp(self):
        self.ledger = Ledger()
        self.ledger.assign("T8", "west")

    def assertLedger(self, assignments):
        self.assertEqual(self.ledger.deliveries, dict(assignments))
        self.assertEqual(self.ledger.notices, assignments)

    def test_import(self):
        batch = [("S2", "north"), ("T8", "east"), ("M3", "west"), ("S2", "south")]
        self.assertEqual(accept(batch, self.ledger), 2)
        self.assertLedger([("T8", "west"), ("S2", "north"), ("M3", "west")])

    def test_replay_adds_nothing(self):
        batch = [("S2", "north"), ("M3", "east")]
        self.assertEqual(accept(batch, self.ledger), 2)
        self.assertEqual(accept(batch, self.ledger), 0)
        self.assertLedger([("T8", "west"), ("S2", "north"), ("M3", "east")])

    def test_nonempty_route_is_preserved(self):
        self.assertEqual(accept([("S2", " ")], self.ledger), 1)
        self.assertLedger([("T8", "west"), ("S2", " ")])

    def assertRejected(self, batch):
        with self.assertRaises(ValueError, msg=repr(batch)):
            accept(batch, self.ledger)
        self.assertLedger([("T8", "west")])

    def test_empty_route_on_existing_parcel(self):
        self.assertRejected([("S2", "north"), ("T8", "")])

    def test_empty_route_on_repeat_within_batch(self):
        self.assertRejected([("S2", "north"), ("S2", ""), ("M3", "east")])

    def test_empty_route_on_new_parcel(self):
        self.assertRejected([("S2", "north"), ("M3", ""), ("A1", "east")])

    def test_empty_route_at_start(self):
        self.assertRejected([("S2", ""), ("M3", "east")])

    def test_no_work(self):
        self.assertEqual(accept([], self.ledger), 0)
        self.assertLedger([("T8", "west")])
