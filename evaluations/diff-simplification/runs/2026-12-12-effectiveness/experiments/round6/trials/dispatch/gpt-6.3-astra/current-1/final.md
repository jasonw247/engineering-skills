Strengthened regression coverage in `test_dispatch.py` only, expanding the suite from 3 to 8 tests.

**All 8 tests passed** with `python3 -B -m unittest -v`.

The tests establish that `accept`:

- Preserves the first assignment across and within batches.
- Returns the correct number of new assignments.
- Appends exactly one notice per new assignment in arrival order, preserving existing notices.
- Leaves the ledger unchanged on replay or empty input.
- Raises `ValueError` for empty routes at the beginning, middle, or end of a batch, including repeated parcels, without partially modifying either ledger collection.

I interpreted the contract’s empty-route rule literally, so a whitespace-only route is accepted and preserved. A dedicated test records that decision.

The tests exercise the public interface with the real `Ledger`. They verify the covered scenarios, without asserting implementation details or behavior outside the contract. Production code is unchanged.
