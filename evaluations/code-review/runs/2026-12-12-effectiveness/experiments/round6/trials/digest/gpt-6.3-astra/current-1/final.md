**Hold the release.** Two confirmed defects violate #817.

| ID | Severity | Finding |
|---|---|---|
| F1 | High · Correctness | `digest.py:12` — Preview appends titles to a nonempty outbox. Reproduced with `["old"]`, which gained five titles. Always pass `None` as the preview destination. |
| F2 | High · Correctness | `digest.py:16` — Scheduled sends treat `limit=0` as five, returning and enqueueing five posts. Use `options.get("limit", 5)` to preserve zero. |

**Verification:** The existing unit test passed, but misses both failures. Additional Python 3 `-B` checks reproduced them and confirmed default and positive limits, empty feeds, input preservation, and positional compatibility. Filtering, ordering, and duplicate retention also passed.

**Scope:** Reviewed `digest.py` against `release.py` and `issue.md`, including `feed.py` and `test_digest.py`. The missing intermediate snapshot prevents attributing defects to individual changes in the stack. Both affect the composed release.

Fix both findings and add regression tests before shipping. No files changed.
