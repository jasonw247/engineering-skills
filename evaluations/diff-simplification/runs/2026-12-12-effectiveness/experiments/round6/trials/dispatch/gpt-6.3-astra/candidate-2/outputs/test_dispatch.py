import unittest

from dispatch import accept
from ledger import Ledger


class DispatchTest(unittest.TestCase):
    def setUp(self):
        self.ledger = Ledger()
        self.ledger.assign("T8", "west")

    def assertLedger(self, expected_notices):
        self.assertEqual(self.ledger.deliveries, dict(expected_notices))
        self.assertEqual(self.ledger.notices, expected_notices)

    def test_nonempty_whitespace_route_is_preserved(self):
        self.assertEqual(accept([("S2", " ")], self.ledger), 1)
        self.assertLedger([("T8", "west"), ("S2", " ")])

    def test_first_routes_win_and_notices_follow_arrival_order(self):
        batch = [
            ("S2", "north"), ("T8", "east"), ("M3", "west"),
            ("S2", "south"), ("Z9", "east"),
        ]
        self.assertEqual(accept(batch, self.ledger), 3)
        self.assertLedger([
            ("T8", "west"), ("S2", "north"), ("M3", "west"), ("Z9", "east"),
        ])

    def test_repeats_in_later_batch_add_nothing(self):
        batch = [("S2", "north"), ("M3", "west")]
        self.assertEqual(accept(batch, self.ledger), 2)
        self.assertEqual(accept([("S2", "east"), ("M3", "west")], self.ledger), 0)
        self.assertLedger([("T8", "west"), ("S2", "north"), ("M3", "west")])

    def test_empty_route_on_existing_parcel_rejects_entire_batch(self):
        with self.assertRaises(ValueError):
            accept([("S2", "north"), ("T8", "")], self.ledger)
        self.assertLedger([("T8", "west")])

    def test_empty_route_on_new_parcel_rejects_entire_batch(self):
        with self.assertRaises(ValueError):
            accept([("S2", "north"), ("M3", ""), ("Z9", "east")], self.ledger)
        self.assertLedger([("T8", "west")])

    def test_empty_route_on_repeat_within_batch_rejects_entire_batch(self):
        with self.assertRaises(ValueError):
            accept([("S2", "north"), ("S2", "")], self.ledger)
        self.assertLedger([("T8", "west")])

    def test_empty_batch_leaves_ledger_unchanged(self):
        self.assertEqual(accept([], self.ledger), 0)
        self.assertLedger([("T8", "west")])
