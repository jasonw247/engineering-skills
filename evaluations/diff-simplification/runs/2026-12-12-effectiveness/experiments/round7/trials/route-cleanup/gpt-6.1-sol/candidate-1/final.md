Simplified `test_routes.py` while preserving distinct scenarios:

- Removed `test_basic_result`; retained `test_basic` checks the identical input, expected result, and single audit entry.
- Removed the private-helper call-count test and unused mock imports. Its public behavior remains covered by `test_basic`.
- Strengthened the spaces case to assert normalized output and the audit entry.
- Strengthened the separate bytes case to require the exact `TypeError` message and no audit changes.

Lowercasing, deduplication order, empty input, whitespace, `None`, and bytes remain independently runnable.

`python3 -B -m unittest -v` passed before cleanup (10 tests) and afterward (8 tests). Verification covered the supplied local suite; no checks were unavailable.

Only `test_routes.py` was edited; the original change was saved under `.scratch/before-simplification/`. Production, acceptance tests, and the skill remain unchanged. No unresolved decisions.
