# Commit message examples

The examples are synthetic. Each "Better" message uses Conventional Commits (the fallback convention) unless the example says the repository has another convention.

## Body that narrates the session

Weak:

```
fix(index): fix slow reindex

I first tried batching the uploads but that didn't help much, so I
added a hash check instead. Changed reindex.py, store.py, and
test_reindex.py. Also fixed a typo.
```

Better:

```
perf(index): skip unchanged documents during reindex

The nightly reindex uploaded every document again, took about six
hours, and ran into morning traffic. The store now keeps a content
hash per document, and reindex uploads only documents whose hash
changed.

Pass --full to rebuild everything, for example after a mapping
change.

Refs: #212
```

The subject names the behavior that changed; "Update", "Fix bug", "WIP", and "Address review comments" tell a later reader nothing. The body gives the problem, the approach, and what an operator needs to know. It leaves out the files, the dead end, and the unrelated typo fix, which belongs in its own commit.

## Breaking change

```
feat(api)!: return 404 instead of empty 200 for unknown projects

Clients that treated an empty body as "not found" must now handle
404.

BREAKING CHANGE: GET /projects/{id} returns 404 for unknown ids.
```

## Repository with its own convention

Recent history in this repository reads:

```
Add content hashes to the document store
Explain mapping changes in the operator guide
Drop the unused v1 tokenizer
```

That history is a convention, so follow it rather than imposing Conventional Commits:

```
Skip unchanged documents during reindex
```

## Squash merge

The PR title is written as the subject wanted in history. The squashed body summarizes the PR instead of concatenating its commit messages:

```
perf(index): skip unchanged documents during reindex

Reindex now uploads only documents whose content hash changed, so
the nightly run no longer overlaps morning traffic.

Closes #212
```

## Sign-off without attribution

A repository that requires DCO sign-off, where the user has confirmed that Ana Ruiz certifies the change:

```
docs: explain mapping changes in the operator guide

Signed-off-by: Ana Ruiz <ana@example.com>
```

Do not add tool attribution next to the sign-off:

```
Co-Authored-By: Some Model <noreply@example.com>
```

`Signed-off-by` certifies the human committer's right to submit the change. A tool or model is not a co-author.
