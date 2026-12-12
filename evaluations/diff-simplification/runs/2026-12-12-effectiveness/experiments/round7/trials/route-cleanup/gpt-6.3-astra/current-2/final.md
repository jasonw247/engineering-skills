Simplified `test_routes.py` while preserving all distinct scenarios and independent test execution.

- Removed `test_basic_result` and `test_piecess_once`. The retained `test_basic` covers the same input, expected result, and audit entry without depending on private implementation details.
- Strengthened `test_spaces` to verify trimmed output and audit behavior.
- Strengthened `test_rejects_bytes` to require `TypeError`, the exact error message, and an unchanged audit log.
- Consolidated repeated assertions into two helpers, extending audit verification to every successful case.

**Verification:** `python3 -B -m unittest -v` passed all 10 baseline tests and all 8 final tests. The reduction reflects the two redundant tests removed.

Compared the final changes against the saved baseline. Production code, acceptance tests, and the read-only skill remain unchanged. Nothing was staged or committed.
