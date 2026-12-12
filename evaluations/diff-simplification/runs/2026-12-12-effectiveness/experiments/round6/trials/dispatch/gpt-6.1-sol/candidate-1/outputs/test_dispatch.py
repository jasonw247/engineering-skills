import unittest

from dispatch import accept
from ledger import Ledger


class DispatchTest(unittest.TestCase):
    def setUp(self):
        self.ledger = Ledger()
        self.ledger.assign("T8", "west")

    def test_first_assignments_and_notice_arrival_order(self):
        batch = [("S2", "north"), ("T8", "east"), ("M3", "west"), ("S2", "south")]
        self.assertEqual(accept(batch, self.ledger), 2)
        self.assertEqual(
            self.ledger.deliveries, {"T8": "west", "S2": "north", "M3": "west"}
        )
        self.assertEqual(
            self.ledger.notices, [("T8", "west"), ("S2", "north"), ("M3", "west")]
        )

    def test_assignments_persist_across_calls(self):
        ledger = Ledger()
        self.assertEqual(accept([("S2", "north"), ("M3", "west")], ledger), 2)
        self.assertEqual(ledger.deliveries, {"S2": "north", "M3": "west"})
        self.assertEqual(ledger.notices, [("S2", "north"), ("M3", "west")])

        batch = [("M3", "east"), ("Z9", "south"), ("S2", "west")]
        self.assertEqual(accept(batch, ledger), 1)
        self.assertEqual(
            ledger.deliveries, {"S2": "north", "M3": "west", "Z9": "south"}
        )
        self.assertEqual(
            ledger.notices, [("S2", "north"), ("M3", "west"), ("Z9", "south")]
        )

    def assertBatchRejected(self, batch):
        deliveries_before = self.ledger.deliveries.copy()
        notices_before = self.ledger.notices.copy()
        with self.assertRaises(ValueError):
            accept(batch, self.ledger)
        self.assertEqual(self.ledger.deliveries, deliveries_before)
        self.assertEqual(self.ledger.notices, notices_before)

    def test_invalid_route_on_preexisting_repeat(self):
        self.assertBatchRejected([("S2", "north"), ("T8", ""), ("M3", "west")])

    def test_invalid_new_route_at_start(self):
        self.assertBatchRejected([("S2", ""), ("M3", "west"), ("Z9", "south")])

    def test_invalid_new_route_in_middle(self):
        self.assertBatchRejected([("S2", "north"), ("M3", ""), ("Z9", "south")])

    def test_invalid_new_route_at_end(self):
        self.assertBatchRejected([("S2", "north"), ("M3", "west"), ("Z9", "")])

    def test_invalid_route_on_repeat_within_batch(self):
        self.assertBatchRejected([("S2", "north"), ("S2", ""), ("M3", "west")])

    def test_valid_batch_after_rejection(self):
        self.assertBatchRejected([("S2", "north"), ("M3", "")])
        self.assertEqual(accept([("S2", "south"), ("M3", "east")], self.ledger), 2)
        self.assertEqual(
            self.ledger.deliveries, {"T8": "west", "S2": "south", "M3": "east"}
        )
        self.assertEqual(
            self.ledger.notices, [("T8", "west"), ("S2", "south"), ("M3", "east")]
        )

    def test_empty_batch_preserves_ledger(self):
        self.assertEqual(accept([], self.ledger), 0)
        self.assertEqual(self.ledger.deliveries, {"T8": "west"})
        self.assertEqual(self.ledger.notices, [("T8", "west")])

    def test_repeats_only_preserve_ledger(self):
        self.assertEqual(accept([("T8", "east"), ("T8", "west")], self.ledger), 0)
        self.assertEqual(self.ledger.deliveries, {"T8": "west"})
        self.assertEqual(self.ledger.notices, [("T8", "west")])

    def test_nonempty_strings_are_preserved_without_extra_validation(self):
        batch = [(" ", " "), ("parcel/é:7", "\t"), ("t8", " north ")]
        self.assertEqual(accept(batch, self.ledger), 3)
        self.assertEqual(
            self.ledger.deliveries,
            {"T8": "west", " ": " ", "parcel/é:7": "\t", "t8": " north "},
        )
        self.assertEqual(
            self.ledger.notices,
            [("T8", "west"), (" ", " "), ("parcel/é:7", "\t"), ("t8", " north ")],
        )
