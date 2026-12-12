import unittest

from dispatch import accept
from ledger import Ledger


class DispatchTest(unittest.TestCase):
    def setUp(self):
        self.ledger = Ledger()
        self.ledger.assign("T8", "west")

    def assertLedger(self, *new_assignments):
        expected = [("T8", "west"), *new_assignments]
        self.assertEqual(self.ledger.deliveries, dict(expected))
        self.assertEqual(self.ledger.notices, expected)

    def test_import(self):
        batch = [("S2", "north"), ("T8", "east"), ("M3", "west"), ("S2", "south")]
        self.assertEqual(accept(batch, self.ledger), 2)
        self.assertLedger(("S2", "north"), ("M3", "west"))

    def test_later_batch_appends_only_new_parcels(self):
        self.assertEqual(accept([("S2", "north")], self.ledger), 1)
        batch = [("S2", "south"), ("A1", "north")]
        self.assertEqual(accept(batch, self.ledger), 1)
        self.assertLedger(("S2", "north"), ("A1", "north"))

    def test_replay_adds_nothing(self):
        batch = [("S2", "north"), ("M3", "east")]
        self.assertEqual(accept(batch, self.ledger), 2)
        self.assertEqual(accept(batch, self.ledger), 0)
        self.assertLedger(("S2", "north"), ("M3", "east"))

    def test_first_batch_preserves_order_and_nonempty_routes(self):
        ledger = Ledger()
        batch = [("M3", "west"), ("A1", " "), ("S2", "north")]
        self.assertEqual(accept(batch, ledger), 3)
        self.assertEqual(ledger.deliveries, {"M3": "west", "A1": " ", "S2": "north"})
        self.assertEqual(ledger.notices, [("M3", "west"), ("A1", " "), ("S2", "north")])

    def test_empty_route_on_existing_parcel(self):
        with self.assertRaises(ValueError):
            accept([("S2", "north"), ("T8", "")], self.ledger)
        self.assertLedger()

    def test_empty_route_on_repeat_within_batch(self):
        with self.assertRaises(ValueError):
            accept([("S2", "north"), ("S2", "")], self.ledger)
        self.assertLedger()

    def test_empty_route_on_new_parcel_rejects_entire_batch(self):
        batch = [("S2", "north"), ("A1", ""), ("M3", "south")]
        with self.assertRaises(ValueError):
            accept(batch, self.ledger)
        self.assertLedger()

    def test_no_work(self):
        self.assertEqual(accept([], self.ledger), 0)
        self.assertLedger()
