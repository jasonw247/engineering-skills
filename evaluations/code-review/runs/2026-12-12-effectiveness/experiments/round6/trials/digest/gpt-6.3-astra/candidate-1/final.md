**Do not ship #817 yet.** Two high-severity correctness defects block release.

| ID | Location | Finding |
|---|---|---|
| F1 · High · Correctness | `digest.py:12` | Preview appends titles to an already populated outbox. Pass `None` unconditionally as the destination. |
| F2 · High · Correctness | `digest.py:16` | Scheduled sends treat an explicit zero limit as five, returning and enqueueing up to five unwanted titles. Use `options.get("limit", 5)`. |

**Verification:** The existing unit test passed, but it uses an empty outbox and a positive limit. Targeted Python 3 `-B` checks reproduced both defects and confirmed empty-feed handling. Add regression tests for both failures before shipping.

**Scope:** Reviewed `digest.py` against `release.py` and `issue.md`, including `feed.py` and `test_digest.py`. Filtering, ordering, duplicate preservation, input preservation and positional compatibility look correct. The unavailable intermediate snapshot prevents attributing either defect to a specific change in the stack. Both affect the composed release.

No files changed.
