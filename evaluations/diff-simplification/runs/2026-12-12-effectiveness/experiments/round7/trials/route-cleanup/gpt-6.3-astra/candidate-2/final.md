Simplified `test_routes.py` using the diff-simplification skill. Production code and existing acceptance tests remain unchanged.

**Useful simplifications**
- Removed `test_basic_result` because `test_basic` checks the identical input and result, plus the audit entry.
- Removed `test_piecess_once` and its mocking imports. `test_basic` retains the public behavior for the same input. The private helper’s invocation count is outside the contract.
- Shared success and rejection assertions while preserving independently runnable tests, fresh audit lists, and input-specific diagnostics.

**Strengthened coverage**
- The whitespace test now asserts the normalized result and audit entry.
- The bytes test now requires the exact `TypeError` message and an unchanged audit list, matching the separate `None` case.
- All successful cases verify exactly one audit entry with the expected count.
- Added a mixed-empty-routes case to cover empty and whitespace-only fields between valid routes.

**Verification:** All 10 baseline tests and all 9 final tests passed using `python3 -B -m unittest -v`. I compared the final changes against the original snapshot and confirmed that only `test_routes.py` changed outside the permitted snapshot directory.

Coverage preservation was assessed by inspection and test execution. No mutation testing was performed.
