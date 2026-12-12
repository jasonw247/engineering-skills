Strengthened regression coverage in `test_dispatch.py` only, expanding the suite from 3 to 8 tests.

**All 8 tests pass** with `python3 -B -m unittest`.

The tests establish that `accept`:

- Keeps the first assignment within and across batches.
- Returns the exact number of new assignments.
- Preserves existing notices and appends exactly one per new assignment in arrival order.
- Leaves both ledger fields unchanged for empty and repeat-only batches.
- Raises `ValueError` without modifying either ledger field when an empty route appears at the beginning, middle, or end of a batch, including on repeated parcels.
- Preserves whitespace-only routes, interpreting the contract’s “empty route” literally.

The suite checks observable behavior through the public interface and real `Ledger` implementation. It does not constrain internal implementation choices or test inputs outside the documented contract.

No production files were changed.
