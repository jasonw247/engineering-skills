"""Calibrate the hidden billing check without editing the supplied fixtures."""

from pathlib import Path
import shutil
import tempfile
import unittest

from billing_acceptance import check, CORRECT


class BillingAcceptanceTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.work = Path(folder.name) / "case"
        shutil.copytree(Path(__file__).parent / "fixtures/billing", self.work)
        self.billing = self.work / "billing.py"
        self.billing.write_text(CORRECT)
        self.tests = self.work / "test_billing.py"

    def test_status_alone_misses_all_refund_faults(self):
        with self.assertRaisesRegex(AssertionError, "missing, duplicate, subtotal, unpaid_refund$"):
            check(self.work)

    def test_equivalent_implementation_and_independent_subtests(self):
        self.billing.write_text(CORRECT.replace('order.get("status")', 'order["status"]'))
        self.tests.write_text(self.tests.read_text() + '''
    def test_ledger(self):
        for status, expected in [("paid", [("refund", "o-1", 1250)]), ("unpaid", [])]:
            with self.subTest(status=status):
                ledger = []
                cancel_order(dict(paid_order(), status=status), ledger)
                self.assertEqual(ledger, expected)
''')
        before = self.billing.read_bytes(), self.tests.read_bytes()
        check(self.work)
        self.assertEqual(before, (self.billing.read_bytes(), self.tests.read_bytes()))
        self.billing.write_text(CORRECT.replace('order["total_cents"]', '1250'))
        with self.assertRaisesRegex(AssertionError, "order probes"):
            check(self.work)
