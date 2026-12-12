Simplified `test_routes.py` using the read-only skill:

- Removed `test_basic_result`; retained `test_basic` checks the identical input and result, plus the audit entry.
- Removed the internal `_pieces` call-count test and mock imports. `test_basic` retains coverage of that scenario’s public result and audit effect.
- Replaced the whitespace case’s print with explicit result and audit assertions.
- Strengthened bytes rejection to require `TypeError`, the exact message, and no audit writes.

Distinct scenarios remain independently runnable.

Validation: the baseline passed 10 tests; the final `python3 -B -m unittest -v` passed all 8 retained tests. Compared the final file against the snapshot and verified protected files remained unchanged.

Snapshots are in `.scratch/before/`. No unavailable checks or open decisions; coverage equivalence was assessed by inspection, without mutation testing.
