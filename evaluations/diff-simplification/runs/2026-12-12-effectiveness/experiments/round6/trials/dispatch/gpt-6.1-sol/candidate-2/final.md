Expanded [test_dispatch.py](<run>/trials/round6/dispatch/gpt-6.1-sol/candidate-2/work/test_dispatch.py) from 3 to 10 tests. Only that file changed.

`python3 -B -m unittest -v` passed all 10 tests. They verify:

- First assignments win within and across calls, with correct counts.
- Notices preserve existing entries and append new assignments in arrival order.
- Empty batches and duplicate-only batches leave both public collections unchanged.
- Empty routes at the start, middle, or end—including repeats—raise `ValueError` without changing the ledger.
- Rejected batches do not reserve parcels.
- Valid strings retain their exact spelling, whitespace, and case.

Coverage uses the real local `Ledger`, including a fresh ledger. It is example-based, not exhaustive. Behavior outside the contract remains untested; no new contract decisions were needed.
