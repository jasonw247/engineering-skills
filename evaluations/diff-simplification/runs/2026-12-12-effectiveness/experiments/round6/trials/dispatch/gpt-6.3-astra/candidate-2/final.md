Expanded `test_dispatch.py` from 3 to 7 tests. No production files changed.

**All 7 tests passed** with `python3 -B -m unittest -v`.

The suite now verifies that `accept`:

- Preserves first assignments within and across batches.
- Returns the exact number of new assignments.
- Appends exactly one notice per new assignment in arrival order, preserving existing notices.
- Rejects empty routes on new parcels and both kinds of repeats, raising `ValueError` and leaving deliveries and notices unchanged.
- Leaves the ledger unchanged for an empty batch.
- Preserves whitespace-only routes, interpreting the contract’s empty-route rule literally.

The tests exercise the real `Ledger` through its public interface. They establish these behaviors for the covered examples, without constraining the refactor’s internal implementation.
