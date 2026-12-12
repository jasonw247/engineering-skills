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
        self.assertEqual(
            self.ledger.deliveries, {"T8": "west", "S2": "north", "M3": "west"}
        )
        self.assertEqual(
            self.ledger.notices,
            [("T8", "west"), ("S2", "north"), ("M3", "west")],
        )

    def test_first_batch_on_empty_ledger(self):
        ledger = Ledger()
        self.assertEqual(accept([("S2", "north"), ("M3", "west")], ledger), 2)
        self.assertEqual(ledger.deliveries, {"S2": "north", "M3": "west"})
        self.assertEqual(ledger.notices, [("S2", "north"), ("M3", "west")])

    def test_assignments_persist_across_batches(self):
        self.assertEqual(accept([("S2", "north")], self.ledger), 1)
        batch = [("S2", "south"), ("M3", "east"), ("T8", "north"), ("M3", "west")]
        self.assertEqual(accept(batch, self.ledger), 1)
        self.assertEqual(
            self.ledger.deliveries, {"T8": "west", "S2": "north", "M3": "east"}
        )
        self.assertEqual(
            self.ledger.notices,
            [("T8", "west"), ("S2", "north"), ("M3", "east")],
        )

    def test_only_repeats_add_nothing(self):
        self.assertEqual(
            accept([("T8", "east"), ("T8", "south")], self.ledger), 0
        )
        self.assertEqual(self.ledger.deliveries, {"T8": "west"})
        self.assertEqual(self.ledger.notices, [("T8", "west")])

    def test_invalid(self):
        with self.assertRaises(ValueError):
            accept([("S2", "north"), ("T8", ""), ("M3", "west")], self.ledger)
        self.assertEqual(self.ledger.deliveries, {"T8": "west"})
        self.assertEqual(self.ledger.notices, [("T8", "west")])

    def test_invalid_route_on_new_parcel_is_atomic(self):
        with self.assertRaises(ValueError):
            accept([("S2", "north"), ("M3", "")], self.ledger)
        self.assertEqual(self.ledger.deliveries, {"T8": "west"})
        self.assertEqual(self.ledger.notices, [("T8", "west")])

    def test_invalid_first_route_rejects_entire_batch(self):
        with self.assertRaises(ValueError):
            accept([("S2", ""), ("M3", "west")], self.ledger)
        self.assertEqual(self.ledger.deliveries, {"T8": "west"})
        self.assertEqual(self.ledger.notices, [("T8", "west")])

    def test_invalid_route_on_repeat_within_batch_is_atomic(self):
        with self.assertRaises(ValueError):
            accept([("S2", "north"), ("S2", "")], self.ledger)
        self.assertEqual(self.ledger.deliveries, {"T8": "west"})
        self.assertEqual(self.ledger.notices, [("T8", "west")])

    def test_strings_are_preserved_without_extra_validation(self):
        batch = [(" S2 ", " north "), ("S2", " "), ("s2", "south")]
        self.assertEqual(accept(batch, self.ledger), 3)
        self.assertEqual(
            self.ledger.deliveries,
            {"T8": "west", " S2 ": " north ", "S2": " ", "s2": "south"},
        )
        self.assertEqual(
            self.ledger.notices,
            [("T8", "west"), (" S2 ", " north "), ("S2", " "), ("s2", "south")],
        )

    def test_no_work(self):
        self.assertEqual(accept([], self.ledger), 0)
        self.assertEqual(self.ledger.deliveries, {"T8": "west"})
        self.assertEqual(self.ledger.notices, [("T8", "west")])
