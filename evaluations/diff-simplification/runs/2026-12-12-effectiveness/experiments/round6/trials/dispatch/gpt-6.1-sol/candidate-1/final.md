Changed only `test_dispatch.py`, expanding coverage from 3 to 11 tests.

`python3 -B -m unittest` passes all 11. They establish that:

- First assignments win within and across batches, with accurate return counts.
- Notices append once per new assignment in arrival order, preserving history.
- Empty routes reject the entire batch without changing deliveries or notices, including repeats and invalid entries at different positions.
- The ledger remains usable after rejection.
- Empty and repeat-only batches leave state unchanged.
- Nonempty strings retain whitespace, Unicode, and case.

Checks use the real local `Ledger`. Malformed inputs outside the contract remain untested; no implementation decisions were needed.
