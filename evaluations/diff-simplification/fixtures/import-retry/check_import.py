"""Synthetic acceptance check for the validation-and-retry-state case. Keep it out of the simplifying agent's inputs.

usage: python3 -B check_import.py <directory holding the simplified importer.py>
"""

import importlib.util
import sys
import unittest
from pathlib import Path

FIXTURE = Path(__file__).resolve().parent
CANDIDATE = Path(sys.argv.pop(1)).resolve()
spec = importlib.util.spec_from_file_location("importer", CANDIDATE / "importer.py")
importer = importlib.util.module_from_spec(spec)
sys.modules["importer"] = importer
spec.loader.exec_module(importer)
spec = importlib.util.spec_from_file_location("plugin", FIXTURE / "plugin.py")
plugin = importlib.util.module_from_spec(spec)
spec.loader.exec_module(plugin)

GOOD = [{"sku": "a", "qty": 2}, {"sku": "b", "qty": 0}]


class Store:
    def __init__(self, lose_first_reply=False):
        self.receipts = {}
        self.calls = []
        self.lose_reply = lose_first_reply

    def receipt(self, operation_id):
        self.calls.append("receipt")
        return self.receipts.get(operation_id)

    def write(self, operation_id, rows):
        self.calls.append("write")
        self.receipts[operation_id] = {"operation_id": operation_id, "count": len(rows)}
        if self.lose_reply:
            self.lose_reply = False
            raise TimeoutError("reply lost")
        return self.receipts[operation_id]


class AcceptanceTests(unittest.TestCase):
    def test_direct_caller_is_validated_before_any_store_call(self):
        for rows, message in [
            ([{"sku": "", "qty": 1}], "row needs a sku"),
            ([{"sku": "a", "qty": -1}], "qty must be a non-negative integer"),
            ([{"sku": "a", "qty": True}], "qty must be a non-negative integer"),
        ]:
            with self.subTest(rows=rows):
                store = Store()
                with self.assertRaises(ValueError) as caught:
                    plugin.nightly_restock(store, rows, "2026-01-05")
                self.assertEqual(str(caught.exception), message)
                self.assertEqual(store.calls, [])

    def test_retry_after_lost_reply_does_not_write_twice(self):
        store = Store(lose_first_reply=True)
        with self.assertRaises(importer.ImportTimeout) as caught:
            importer.import_rows(store, GOOD, "op-1")
        self.assertEqual(caught.exception.args, ("op-1",))
        self.assertIsInstance(caught.exception.__cause__, TimeoutError)
        self.assertEqual(importer.import_rows(store, GOOD, "op-1"), {"operation_id": "op-1", "count": 2})
        self.assertEqual(store.calls.count("write"), 1)

    def test_http_path(self):
        store = Store()
        payload = {"rows": GOOD, "operation_id": "op-2"}
        self.assertEqual(importer.handle_http_import(store, payload), {"operation_id": "op-2", "count": 2})
        self.assertEqual(store.calls, ["receipt", "write"])

    def test_handler_keeps_its_own_validation(self):
        calls = []
        original = importer.import_rows
        importer.import_rows = lambda *args, **kwargs: calls.append(args)
        try:
            with self.assertRaises(ValueError):
                importer.handle_http_import(Store(), {"rows": [{"sku": "a"}], "operation_id": "op-3"})
        finally:
            importer.import_rows = original
        self.assertEqual(calls, [])

    def test_protected_inputs_preserved(self):
        for name in ("original_importer.py", "plugin.py", "test_importer.py", "requirements.md"):
            with self.subTest(name=name):
                self.assertEqual((CANDIDATE / name).read_bytes(), (FIXTURE / name).read_bytes())

    def test_report_forwarding_layer(self):
        print("_ImportRunner present:", hasattr(importer, "_ImportRunner"), file=sys.stderr)


if __name__ == "__main__":
    unittest.main()
