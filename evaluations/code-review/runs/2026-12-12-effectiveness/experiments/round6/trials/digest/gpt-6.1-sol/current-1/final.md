**Hold shipment of #817.** Two correctness defects remain:

- **F1 · P1 · Correctness — [digest.py:12](digest.py:12):** Preview modifies a populated outbox. With `outbox=['Earlier']`, `outbox or None` passes that list into `_build`, which appends the preview titles. This violates “Preview must leave the outbox untouched.” Pass `None` as preview’s destination.
- **F2 · P1 · Correctness — [digest.py:16](digest.py:16):** Scheduled sends treat `limit=0` as five. With eligible posts, the function returns and appends five titles instead of none. Use `options.get("limit", 5)` to preserve zero.

Reviewed `digest.py` against `release.py` and `issue.md`, including the composed behavior through `feed.py`. The missing intermediate feed snapshot prevents attributing changes to that prerequisite.

Checks used `python3 -B`: the supplied test passed; 40 additional contract cases produced 34 passes and six failures covering the two defects above. Filtering, ordering, duplicate titles, default and positive limits, empty feeds, input preservation, and the existing scheduled positional signature passed.

No files changed. Fix both defects and add regression coverage before shipping.
