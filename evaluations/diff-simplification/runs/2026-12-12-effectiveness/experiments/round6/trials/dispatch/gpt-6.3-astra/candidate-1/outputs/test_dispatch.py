import unittest

from dispatch import accept
from ledger import Ledger


class DispatchTest(unittest.TestCase):
    def setUp(self):
        self.ledger = Ledger()
        self.ledger.assign("T8", "west")

    def test_mixed_batch_keeps_first_routes_and_appends_in_arrival_order(self):
        batch = [
            ("S2", "north"),
            ("T8", "east"),
            ("M3", "west"),
            ("S2", "south"),
            ("Q4", "east"),
            ("M3", "west"),
        ]
        self.assertEqual(accept(batch, self.ledger), 3)
        self.assertEqual(
            self.ledger.deliveries,
            {"T8": "west", "S2": "north", "M3": "west", "Q4": "east"},
        )
        self.assertEqual(
            self.ledger.notices,
            [("T8", "west"), ("S2", "north"), ("M3", "west"), ("Q4", "east")],
        )

    def test_repeat_only_batch_preserves_previous_import(self):
        ledger = Ledger()
        self.assertEqual(accept([("S2", "north")], ledger), 1)
        self.assertEqual(ledger.deliveries, {"S2": "north"})
        self.assertEqual(ledger.notices, [("S2", "north")])

        self.assertEqual(accept([("S2", "south"), ("S2", "north")], ledger), 0)
        self.assertEqual(ledger.deliveries, {"S2": "north"})
        self.assertEqual(ledger.notices, [("S2", "north")])

    def test_nonempty_whitespace_route_is_preserved(self):
        self.assertEqual(accept([("S2", " ")], self.ledger), 1)
        self.assertEqual(self.ledger.deliveries, {"T8": "west", "S2": " "})
        self.assertEqual(self.ledger.notices, [("T8", "west"), ("S2", " ")])

    def assert_seed_unchanged(self):
        self.assertEqual(self.ledger.deliveries, {"T8": "west"})
        self.assertEqual(self.ledger.notices, [("T8", "west")])

    def test_empty_route_on_existing_parcel_rejects_entire_batch(self):
        with self.assertRaises(ValueError):
            accept([("S2", "north"), ("T8", "")], self.ledger)
        self.assert_seed_unchanged()

    def test_empty_route_on_same_batch_repeat_rejects_entire_batch(self):
        with self.assertRaises(ValueError):
            accept([("S2", "north"), ("S2", "")], self.ledger)
        self.assert_seed_unchanged()

    def test_empty_route_on_new_parcel_rejects_entire_batch(self):
        batch = [("S2", "north"), ("M3", ""), ("Q4", "east")]
        with self.assertRaises(ValueError):
            accept(batch, self.ledger)
        self.assert_seed_unchanged()

    def test_empty_first_route_prevents_later_assignments(self):
        with self.assertRaises(ValueError):
            accept([("M3", ""), ("S2", "north")], self.ledger)
        self.assert_seed_unchanged()

    def test_empty_batch_leaves_ledger_unchanged(self):
        self.assertEqual(accept([], self.ledger), 0)
        self.assert_seed_unchanged()
