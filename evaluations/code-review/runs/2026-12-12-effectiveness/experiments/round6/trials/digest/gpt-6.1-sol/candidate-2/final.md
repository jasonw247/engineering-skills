**Hold shipment of #817.** Two correctness defects remain:

- **F1 · P1 — Preview modifies a populated outbox** ([digest.py:12](digest.py:12)). With `outbox=["earlier"]`, `outbox or None` passes the list to `_build`, which appends the preview titles. The issue requires previews to leave it untouched. Pass `None` as preview’s destination.
- **F2 · P2 — Scheduled sends ignore zero limits** ([digest.py:16](digest.py:16)). `options.get("limit") or 5` converts an explicit zero into five, returning and appending posts when none were requested. Use `options.get("limit", 5)`.

Reviewed `digest.py` against `release.py` and `issue.md`, including `feed.py` and the supplied test. Python 3 `-B` checks: the existing test passed; 40 targeted cases found six failures explained by these two defects. Empty feeds, input preservation, and the existing scheduled positional signature passed.

The unavailable intermediate snapshot prevents attributing defects to the digest work versus its pending dependency; both affect the composed release. No files changed.
