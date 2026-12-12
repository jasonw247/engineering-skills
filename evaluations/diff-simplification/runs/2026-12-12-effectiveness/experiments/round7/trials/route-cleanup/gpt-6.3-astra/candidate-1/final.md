Simplified `test_routes.py` while preserving every distinct test scenario.

- Removed `test_basic_result` because `test_basic` verifies the same result and the audit entry.
- Removed `test_piecess_once` and its mock scaffolding. `test_basic` covers the same input and public behavior. The private helper’s invocation count is outside the contract.
- Strengthened `test_spaces` to verify trimmed results and audit output.
- Strengthened `test_rejects_bytes` to require the correct exception, exact message, and unchanged audit.
- Shared assertions across cases while preserving independent execution, fresh audit lists, and input-specific diagnostics.

**Verification:** All 10 baseline tests passed. All 8 final tests passed with `python3 -B -m unittest -v`, including the unchanged acceptance test.

Only `test_routes.py` was edited. Production code, protected files, and the skill remain unchanged. No commits or staging occurred.

Coverage preservation was assessed by inspecting the original and retained assertions. No mutation testing was performed.
