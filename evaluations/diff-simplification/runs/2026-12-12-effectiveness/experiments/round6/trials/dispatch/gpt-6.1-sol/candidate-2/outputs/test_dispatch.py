import unittest

from dispatch import accept
from ledger import Ledger


class DispatchTest(unittest.TestCase):
    def setUp(self):
        self.ledger = Ledger()
        self.ledger.assign("T8", "west")

    def test_import_keeps_first_assignments_and_appends_notices_in_arrival_order(self):
        batch = [("S2", "north"), ("T8", "east"), ("M3", "west"), ("S2", "south")]
        self.assertEqual(accept(batch, self.ledger), 2)
        self.assertEqual(
            self.ledger.deliveries,
            {"T8": "west", "S2": "north", "M3": "west"},
        )
        self.assertEqual(
            self.ledger.notices,
            [("T8", "west"), ("S2", "north"), ("M3", "west")],
        )

    def test_first_assignments_persist_across_accept_calls(self):
        ledger = Ledger()
        self.assertEqual(accept([("S2", "north")], ledger), 1)
        self.assertEqual(ledger.deliveries, {"S2": "north"})
        self.assertEqual(ledger.notices, [("S2", "north")])

        self.assertEqual(
            accept([("S2", "south"), ("M3", "east")], ledger),
            1,
        )
        self.assertEqual(ledger.deliveries, {"S2": "north", "M3": "east"})
        self.assertEqual(ledger.notices, [("S2", "north"), ("M3", "east")])

    def test_only_repeats_adds_nothing_and_leaves_ledger_unchanged(self):
        self.assertEqual(
            accept([("T8", "west"), ("T8", "east")], self.ledger), 0
        )
        self.assertEqual(self.ledger.deliveries, {"T8": "west"})
        self.assertEqual(self.ledger.notices, [("T8", "west")])

    def test_empty_route_at_start_rejects_entire_batch(self):
        with self.assertRaises(ValueError):
            accept([("S2", ""), ("M3", "north")], self.ledger)
        self.assertEqual(self.ledger.deliveries, {"T8": "west"})
        self.assertEqual(self.ledger.notices, [("T8", "west")])

    def test_empty_route_in_middle_rejects_entire_batch(self):
        with self.assertRaises(ValueError):
            accept([("S2", "north"), ("M3", ""), ("R4", "south")], self.ledger)
        self.assertEqual(self.ledger.deliveries, {"T8": "west"})
        self.assertEqual(self.ledger.notices, [("T8", "west")])

    def test_empty_route_at_end_rejects_entire_batch(self):
        with self.assertRaises(ValueError):
            accept([("S2", "north"), ("M3", "west"), ("R4", "")], self.ledger)
        self.assertEqual(self.ledger.deliveries, {"T8": "west"})
        self.assertEqual(self.ledger.notices, [("T8", "west")])

    def test_empty_route_on_preexisting_parcel_rejects_entire_batch(self):
        with self.assertRaises(ValueError):
            accept([("S2", "north"), ("T8", "")], self.ledger)
        self.assertEqual(self.ledger.deliveries, {"T8": "west"})
        self.assertEqual(self.ledger.notices, [("T8", "west")])

    def test_empty_route_on_repeat_within_batch_rejects_without_reserving_parcel(self):
        with self.assertRaises(ValueError):
            accept([("S2", "north"), ("S2", ""), ("M3", "west")], self.ledger)
        self.assertEqual(self.ledger.deliveries, {"T8": "west"})
        self.assertEqual(self.ledger.notices, [("T8", "west")])

        self.assertEqual(accept([("S2", "south")], self.ledger), 1)
        self.assertEqual(self.ledger.deliveries, {"T8": "west", "S2": "south"})
        self.assertEqual(self.ledger.notices, [("T8", "west"), ("S2", "south")])

    def test_empty_batch_adds_nothing_and_leaves_ledger_unchanged(self):
        self.assertEqual(accept([], self.ledger), 0)
        self.assertEqual(self.ledger.deliveries, {"T8": "west"})
        self.assertEqual(self.ledger.notices, [("T8", "west")])

    def test_nonempty_strings_are_preserved_without_extra_validation(self):
        batch = [(" S2 ", " north "), ("S2", " "), ("s2", "custom/route")]
        self.assertEqual(accept(batch, self.ledger), 3)
        self.assertEqual(
            self.ledger.deliveries,
            {"T8": "west", " S2 ": " north ", "S2": " ", "s2": "custom/route"},
        )
        self.assertEqual(
            self.ledger.notices,
            [("T8", "west"), (" S2 ", " north "), ("S2", " "), ("s2", "custom/route")],
        )
