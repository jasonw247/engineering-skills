Strengthened regression coverage in `test_dispatch.py` only. The suite now has 8 tests, up from 3.

**All 8 tests passed** with `python3 -B -m unittest -v`.

The tests establish that `accept`:

- Keeps the first assignment within and across batches.
- Returns the correct number of new assignments.
- Appends exactly one notice per new assignment in arrival order, preserving existing notices.
- Leaves the ledger unchanged on replay and empty batches.
- Raises `ValueError` and preserves both ledger fields when an empty route appears on a new or repeated parcel.
- Accepts whitespace-only routes, interpreting the contract’s empty-route rule literally.

The tests exercise the real `Ledger` through its public interface without depending on importer internals. They cover representative contract cases, not every possible input combination.

No production code changed.
