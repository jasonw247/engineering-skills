"""Synthetic fixture: importer.py before the retry-safety change."""


def _validate(rows):
    for row in rows:
        if not isinstance(row.get("sku"), str) or not row["sku"]:
            raise ValueError("row needs a sku")
        if type(row.get("qty")) is not int or row["qty"] < 0:
            raise ValueError("qty must be a non-negative integer")


def import_rows(store, rows):
    _validate(rows)
    return store.write(rows)


def handle_http_import(store, payload):
    rows = payload["rows"]
    _validate(rows)
    return import_rows(store, rows)
