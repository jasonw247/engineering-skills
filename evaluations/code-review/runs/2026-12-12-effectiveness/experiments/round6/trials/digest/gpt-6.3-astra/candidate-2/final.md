**Do not ship #817 yet.** Two confirmed correctness defects violate the acceptance criteria.

| ID | Severity | Location | Finding |
|---|---|---|---|
| F1 | High | `digest.py:12` | Preview appends titles whenever the outbox is nonempty. Always pass `None` as the destination for previews. |
| F2 | High | `digest.py:16` | Scheduled sends treat an explicit zero limit as five, potentially sending unwanted posts. Use `options.get("limit", 5)` to preserve zero. |

**Verification:** The existing unit test passed. Targeted Python 3 `-B` checks reproduced both defects. The existing test misses them because it uses an empty outbox and a positive limit. Add regression coverage for both before shipping.

Reviewed `digest.py` against `release.py` and `issue.md`, including `feed.py` and the existing test. The missing intermediate snapshot prevents precise attribution to the pending dependency change, but both defects are confirmed in the composed candidate. The release snapshot already ignores the zero limit, which #817 explicitly requires fixing.

No files changed.
