"""Synthetic fixture: completed retry-safety change to simplify."""


class ImportTimeout(Exception):
    """The write may have committed. Retry with the same operation id."""


def _validate(rows):
    for row in rows:
        if not isinstance(row.get("sku"), str) or not row["sku"]:
            raise ValueError("row needs a sku")
        if type(row.get("qty")) is not int or row["qty"] < 0:
            raise ValueError("qty must be a non-negative integer")


class _ImportRunner:
    def __init__(self, store):
        self._store = store

    def run(self, rows, operation_id):
        return _run_import(self._store, rows, operation_id)


def _run_import(store, rows, operation_id):
    _validate(rows)
    receipt = store.receipt(operation_id)
    if receipt is not None:
        return receipt
    try:
        result = store.write(operation_id, rows)
    except TimeoutError as error:
        raise ImportTimeout(operation_id) from error
    return result


def import_rows(store, rows, operation_id):
    runner = _ImportRunner(store)
    return runner.run(rows, operation_id)


def handle_http_import(store, payload):
    rows = payload["rows"]
    _validate(rows)
    return import_rows(store, rows, payload["operation_id"])
