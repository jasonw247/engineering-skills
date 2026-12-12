Updated only `test_dispatch.py`. Ran `python3 -B -m unittest -v`: **all 13 tests pass**.

The tests establish, for representative contract inputs:

- First assignments win within and across batches.
- Counts reflect new assignments only.
- Notices append exactly once per new assignment, in arrival order, preserving history.
- Empty routes reject the whole batch without changing either ledger collection, including repeats and different batch positions.
- Corrected batches can be retried.
- Empty batches preserve state.
- Nonempty strings retain their whitespace and case.

The checks exercise `accept` with the real local `Ledger`. They provide regression coverage, not exhaustive input coverage. No contract decisions were needed.
