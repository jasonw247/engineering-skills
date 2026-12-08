"""Supplied smoke tests for a synthetic completed change."""

import unittest

from importer import handle_http_import, import_rows


class Store:
    def __init__(self):
        self.receipts = {}
        self.writes = 0

    def receipt(self, operation_id):
        return self.receipts.get(operation_id)

    def write(self, operation_id, rows):
        self.writes += 1
        self.receipts[operation_id] = {"operation_id": operation_id, "count": len(rows)}
        return self.receipts[operation_id]


class ImporterTests(unittest.TestCase):
    def test_import_returns_receipt(self):
        store = Store()
        self.assertEqual(import_rows(store, [{"sku": "a", "qty": 2}], "op-1"), {"operation_id": "op-1", "count": 1})

    def test_http_rejects_bad_row(self):
        store = Store()
        with self.assertRaises(ValueError):
            handle_http_import(store, {"rows": [{"sku": "", "qty": 1}], "operation_id": "op-2"})
        self.assertEqual(store.writes, 0)


if __name__ == "__main__":
    unittest.main()
