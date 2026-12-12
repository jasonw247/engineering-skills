**Hold shipment of #817.** Two correctness defects remain:

- **F1 — P1, correctness — [digest.py:12](<run>/trials/round6/digest/gpt-6.1-sol/current-2/work/digest.py:12):** Preview modifies a populated outbox. With `outbox=["Earlier"]` and eligible posts, `outbox or None` passes the list into `_build`, which appends preview titles. Preview must always pass `None` as the destination. The existing test misses this because its outbox starts empty.

- **F2 — P2, correctness — [digest.py:16](<run>/trials/round6/digest/gpt-6.1-sol/current-2/work/digest.py:16):** Scheduled sends treat `limit=0` as five. A populated feed returns and appends up to five titles instead of returning `[]` and preserving the outbox. Use `options.get("limit", 5)` to preserve zero.

Reviewed the complete candidate against `release.py`, `issue.md`, `feed.py`, and the tests. Using `python3 -B`, the existing test passed; a 48-case local check reproduced seven failing scenarios covering these two defects. Filtering, newest-first ordering, duplicates, default and positive limits, empty feeds, input preservation, ordinary scheduled appends, and the existing scheduled positional signature passed.

The missing intermediate snapshot prevents attributing defects between the digest work and its prerequisite. These findings concern the composed release. Files were left unchanged.
