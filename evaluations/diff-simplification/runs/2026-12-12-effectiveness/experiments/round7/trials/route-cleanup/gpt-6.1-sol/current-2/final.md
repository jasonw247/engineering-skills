Simplified [test_routes.py](<temporary>/opaque-trial-erikt_y_/test_routes.py):

- Removed `test_basic_result`; retained `test_basic` covers the same input, result, and audit entry.
- Removed `_pieces` call-count mocking and unused imports. `test_basic` preserves the scenario’s caller-visible coverage.
- Strengthened `test_spaces` to assert normalized output and exactly one audit entry.
- Strengthened `test_rejects_bytes` to require the exact `TypeError` message and unchanged audit.

All distinct input scenarios remain independently runnable.

Validation: `python3 -B -m unittest -v` passed before cleanup (10 tests) and on the final candidate (8 tests). Compared the cleanup with the snapshot in `.scratch/pre-simplification/` and confirmed production, acceptance tests, requirements, ownership, and the read-only skill were unchanged.

No open decisions or blocked checks.
