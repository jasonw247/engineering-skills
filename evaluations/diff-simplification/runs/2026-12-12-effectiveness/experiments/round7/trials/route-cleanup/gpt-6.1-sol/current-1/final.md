Simplified [test_routes.py](<temporary>/opaque-trial-09juyzls/test_routes.py):

- Removed `test_basic_result`; retained `test_basic` checks the same input and result, plus auditing.
- Removed `test_piecess_once` and unused mock imports. `test_basic` retains its caller-visible scenario without depending on `_pieces`.
- Strengthened `test_spaces` to assert trimmed output and exactly one audit entry.
- Strengthened `test_rejects_bytes` to require `TypeError`, the exact message, and no audit entries.

All distinct scenarios remain independently runnable. Production code, acceptance tests, and the read-only skill were unchanged. The pre-simplification snapshot is in `.scratch/`.

`python3 -B -m unittest -v` passed before cleanup (10 tests) and afterward (8 tests). Verification covers the existing scenarios; no broader coverage claim is made. No open decisions remain.
