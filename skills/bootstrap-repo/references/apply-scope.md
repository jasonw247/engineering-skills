# The scope of an apply

Read this before applying when the preview lists a change the request did not name, when it reports that a retained lock record lacks current metadata, or when an apply stops because the plan is no longer the previewed one. In each case the apply can change more than the request asked for.

## What the preview lists

Each action says what happens to the package's files. Its `record` field, when present, lists every other lock field the run would rewrite. Each entry gives the `recorded` value and the `new` one; an entry without `recorded` adds the field, and one without `new` removes it. A top-level `replaces_lock` means the apply also renames a legacy lock file.

| Action | Files | Lock record |
| --- | --- | --- |
| `install` | Added | Added, or rewritten when the lock already recorded a package whose folder is missing |
| `update` | Replaced | File hashes replaced, plus the fields under `record` |
| `adopt-identical` | Kept | Added: an unmanaged folder becomes managed |
| `unchanged` | Kept | Kept, apart from the fields under `record` |

The installer reports a conflict, which blocks the apply, when the source's version is lower than the recorded one or the two cannot be ordered. The action rows still show what was proposed.

## Decide what to apply

1. If the preview reports a conflict, report it and stop.
2. Set aside every `unchanged` action that has no `record` field: it changes nothing. If nothing is left and the preview has no `replaces_lock`, the request is already satisfied; apply nothing and say so. A `replaces_lock` is a change like any other: step 3 decides whether the request covers it.
3. A request covers the changes it names, for the packages it names and their dependencies. A request to add a skill covers `install` for it, not an `update` of a copy that is already there and not a rewritten `version`. If every remaining change is covered, apply with this preview's plan value.
4. Otherwise report the uncovered changes and apply only with the user's approval.

## A retained record lacks metadata

Pass the named package explicitly with `--skill <name>` so its record is refreshed from the source, and preview again. Do not edit the lock by hand. The conflict names the invalid fields. For that package, a `record` entry is the repair itself, and covered, only when it is for one of those fields and its `recorded` value is still missing or invalid. If that value is now valid, something else repaired the record in the meantime: preview the original selection again and decide from step 1. An entry for any other field, such as valid `cues` that differ from the source's, is a further change. So is a `version` entry, and so is any other action for that package. Further changes go through step 3.

## An apply stops on a stale plan

The catalog or the source no longer matches the preview. Do not rerun with the new plan value. If you had widened the selection only to refresh a retained record, preview the original selection again. Then decide from step 1 with the preview you now have, reporting the changes that differ from the earlier one without guessing at the cause.
