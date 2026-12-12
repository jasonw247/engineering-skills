Simplified only `test_routes.py` using the diff-simplification skill.

- Removed `test_basic_result` and `test_piecess_once`. The retained `test_basic` covers the same input, returned routes, and audit entry without coupling tests to private implementation details.
- Replaced the whitespace test’s print statement with explicit result and audit assertions.
- Strengthened the bytes test to require `TypeError`, the exact error message, and an unchanged audit log.
- Shared success and rejection assertions while keeping all distinct scenarios independently runnable.

**Verification:** `python3 -B -m unittest -v` passed all 10 baseline tests and all 8 final tests, including the protected acceptance test.

The production code, acceptance test, and skill remain unchanged. No distinct contract coverage was removed. Nothing was staged or committed.
