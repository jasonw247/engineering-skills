import unittest

from dispatch import accept
from ledger import Ledger


class DispatchTest(unittest.TestCase):
    def setUp(self):
        self.ledger = Ledger()
        self.ledger.assign("T8", "west")

    def _assert_rejected_without_changes(self, batch):
        deliveries = self.ledger.deliveries.copy()
        notices = self.ledger.notices.copy()
        with self.assertRaises(ValueError):
            accept(batch, self.ledger)
        self.assertEqual(self.ledger.deliveries, deliveries)
        self.assertEqual(self.ledger.notices, notices)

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

    def test_import_into_empty_ledger(self):
        ledger = Ledger()
        batch = [("S2", "north"), ("S2", "north"), ("M3", "west"), ("M3", "east")]
        self.assertEqual(accept(batch, ledger), 2)
        self.assertEqual(ledger.deliveries, {"S2": "north", "M3": "west"})
        self.assertEqual(ledger.notices, [("S2", "north"), ("M3", "west")])

    def test_assignments_and_notice_order_persist_across_calls(self):
        self.assertEqual(accept([("S2", "north")], self.ledger), 1)
        batch = [("S2", "south"), ("M3", "east"), ("T8", "north"), ("A1", "west")]
        self.assertEqual(accept(batch, self.ledger), 2)
        self.assertEqual(
            self.ledger.deliveries,
            {"T8": "west", "S2": "north", "M3": "east", "A1": "west"},
        )
        self.assertEqual(
            self.ledger.notices,
            [("T8", "west"), ("S2", "north"), ("M3", "east"), ("A1", "west")],
        )

    def test_only_repeats_add_nothing(self):
        batch = [("T8", "west"), ("T8", "east"), ("T8", "east")]
        self.assertEqual(accept(batch, self.ledger), 0)
        self.assertEqual(self.ledger.deliveries, {"T8": "west"})
        self.assertEqual(self.ledger.notices, [("T8", "west")])

    def test_nonempty_strings_are_preserved(self):
        batch = [(" S2 ", " north "), ("S2", " "), ("s2", "South")]
        self.assertEqual(accept(batch, self.ledger), 3)
        self.assertEqual(
            self.ledger.deliveries,
            {"T8": "west", " S2 ": " north ", "S2": " ", "s2": "South"},
        )
        self.assertEqual(
            self.ledger.notices,
            [("T8", "west"), (" S2 ", " north "), ("S2", " "), ("s2", "South")],
        )

    def test_invalid(self):
        self._assert_rejected_without_changes([("S2", "north"), ("T8", "")])

    def test_invalid_repeat_within_batch(self):
        self._assert_rejected_without_changes([("S2", "north"), ("S2", "")])

    def test_invalid_new_route_at_start(self):
        self._assert_rejected_without_changes(
            [("S2", ""), ("M3", "west"), ("A1", "east")]
        )

    def test_invalid_new_route_in_middle(self):
        self._assert_rejected_without_changes(
            [("S2", "north"), ("M3", ""), ("A1", "east")]
        )

    def test_invalid_new_route_at_end(self):
        self._assert_rejected_without_changes(
            [("S2", "north"), ("M3", "west"), ("A1", "")]
        )

    def test_corrected_batch_can_be_retried(self):
        self._assert_rejected_without_changes([("S2", "north"), ("M3", "")])
        self.assertEqual(accept([("S2", "south"), ("M3", "east")], self.ledger), 2)
        self.assertEqual(
            self.ledger.deliveries, {"T8": "west", "S2": "south", "M3": "east"}
        )
        self.assertEqual(
            self.ledger.notices,
            [("T8", "west"), ("S2", "south"), ("M3", "east")],
        )

    def test_no_work(self):
        self.assertEqual(accept([], self.ledger), 0)
        self.assertEqual(self.ledger.deliveries, {"T8": "west"})
        self.assertEqual(self.ledger.notices, [("T8", "west")])

    def test_no_work_on_empty_ledger(self):
        ledger = Ledger()
        self.assertEqual(accept([], ledger), 0)
        self.assertEqual(ledger.deliveries, {})
        self.assertEqual(ledger.notices, [])
