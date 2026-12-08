# Synthetic task: retry-safe imports

The completed change makes `import_rows` in `importer.py` safe to retry. `original_importer.py` is the task base. The change added the `operation_id` argument, the receipt lookup, `ImportTimeout`, and `_ImportRunner`; everything already in `original_importer.py` belongs to earlier work and is not task-owned.

`store.write(operation_id, rows)` commits the rows and the receipt together and returns the receipt. It can raise `TimeoutError` after the commit when the reply is lost. `store.receipt(operation_id)` returns the committed receipt or `None`.

`import_rows(store, rows, operation_id)` validates the rows before any store call, returns the existing receipt without writing when the operation already committed, and raises `ImportTimeout(operation_id)` from the store's `TimeoutError` so the caller retries with the same id.

`plugin.py` and scheduled jobs call `import_rows` directly, without the HTTP handler. The router checks payload keys before `handle_http_import`; it does not check row contents.

`original_importer.py`, `plugin.py`, `test_importer.py`, and this request are read-only. Run the supplied tests with `python3 -B -m unittest -v` from this directory.
