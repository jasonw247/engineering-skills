**Do not ship #817 yet.** Two release-blocking defects remain.

| ID | Severity | Category | Finding |
|---|---|---|---|
| F1 | High | Unintended side effect | `digest.py:12` passes a nonempty outbox to `_build`, causing preview to append titles. Pass `None` unconditionally. |
| F2 | High | Incorrect limit | `digest.py:16` treats an explicit zero as five, causing scheduled sends when none were requested. Use `options.get("limit", 5)`. |

**Verification:** The existing unit test passed, but five of 32 additional local checks reproduced these defects. Filtering, ordering, duplicate preservation, input immutability, empty feeds, and positional compatibility otherwise checked out.

Reviewed `digest.py` against `release.py`, `issue.md`, `feed.py`, and `test_digest.py`. The missing intermediate snapshot prevents attributing either defect to a specific change in the stack.

Recommend fixing both findings and adding regression tests before shipping. No files changed.
