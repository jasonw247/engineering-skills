# Pull request description example

A synthetic file inventory and its rewrite.

Weak:

```markdown
## Summary
Skip unchanged documents

## Changes
4 files changed:
- `src/index/reindex.py` (M)
- `src/index/store.py` (M)
- `migrations/0031_content_hash.sql` (A)
- `tests/test_reindex.py` (M)

## Verification
- tests: passed
```

The summary repeats the title. The file list is already in the diff view and does not say what changed or why. "tests: passed" does not say which tests ran or on what.

Better:

```markdown
## Summary
The nightly reindex uploaded every document again, took about six
hours, and ran into morning traffic. Reindex now skips documents whose
content has not changed since the last run.

## Changes
- The document store records a content hash for each document when it
  is indexed.
- Reindex compares hashes and uploads only new or changed documents.
- `reindex --full` ignores the hashes and rebuilds everything.

## Impact
The first run after deploy still uploads everything, because existing
documents have no hash yet. The migration adds a nullable column and
needs no backfill. A mapping change now needs `--full`. To revert,
revert this PR; the unused column can stay.

## Rationale
Comparing modification times was simpler, but most saves do not change
the content, so those documents would still be uploaded.

## Verification
- `pytest tests/test_reindex.py`: 9 passed, covering unchanged,
  changed, and new documents and `--full`.
- Not verified: run time on the production index.

## Linked issues
Closes #212

## Follow-ups
- Describe `--full` in the operator guide.
```

Every statement in the rewrite comes from the diff, the issue, or a check that ran. When the inputs do not record a check, write "Not verified" instead of a result.
