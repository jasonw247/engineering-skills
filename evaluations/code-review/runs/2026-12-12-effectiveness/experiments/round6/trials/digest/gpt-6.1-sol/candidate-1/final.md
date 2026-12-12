**Hold shipment for #817.** Reviewed `digest.py` against `release.py`, `issue.md`, the shared feed implementation, and supplied test.

- **F1 · P1 · Correctness — [digest.py:12](digest.py:12):** Preview modifies a populated outbox. With `outbox=["Earlier"]`, it appends the returned titles because `outbox or None` passes the list into `_build`. Preview must always pass `None` as the destination.

- **F2 · P1 · Requirements — [digest.py:16](digest.py:16):** Scheduled sends convert `limit=0` to five through `or 5`, returning and appending posts instead of leaving the outbox untouched. Use `options.get("limit", 5)`. This behavior also exists in `release.py`, but remains an unmet #817 requirement.

The supplied test passed with `python3 -B`; targeted local probes demonstrated both failures. Empty feeds, default limits, positional calls, and input preservation checks passed. The supplied test misses both failing cases.

The unavailable intermediate snapshot prevents attributing changes to the pending dependency versus this work. These findings apply to the composed release. No files changed.
