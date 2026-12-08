# The scope of an apply

Read this before applying when the preview lists a change the request did not name, when it reports that a retained lock record lacks current metadata, or when an apply stops because the plan is no longer the previewed one. In each case the apply can change more than the request asked for.

## What the preview lists

Each action says what happens to the package's files. Its `record` field, when present, lists every other lock field the run would rewrite. Each entry gives the `recorded` value and the `new` one; an entry without `recorded` adds the field, and one without `new` removes it. A top-level `replaces_lock` means the apply also renames a legacy lock file. Top-level `pending` is `false` when every action is `unchanged` and the lock on disk already matches what this run would publish (so `--apply` writes nothing), and `not_selected` lists lock-recorded packages outside the current selection.

| Action | Files | Lock record |
| --- | --- | --- |
| `install` | Added | Added, or rewritten when the lock already recorded a package whose folder is missing |
| `update` | Replaced | File hashes replaced, plus the fields under `record` |
| `adopt-identical` | Kept | Added: an unmanaged folder becomes managed |
| `unchanged` | Kept | Kept, apart from the fields under `record` |

The installer reports a conflict, which blocks the apply, when the source's version is lower than the recorded one or the two cannot be ordered. The action rows still show what was proposed.

## Decide what to apply

1. If the preview reports a conflict, report it and stop—except when you widened the selection solely to repair invalid metadata on a retained package and that repair has disappeared, which is handled under [A retained record lacks metadata](#a-retained-record-lacks-metadata) below.
2. Set aside every `unchanged` action that has no `record` field: it changes nothing. If nothing is left and the preview has no `replaces_lock`, the request is already satisfied; apply nothing and say so. A `replaces_lock` is a change like any other: step 3 decides whether the request covers it.
3. A request covers the changes it names, for the packages it names and their dependencies. A request to add a skill covers `install` for it, not an `update` of a copy that is already there and not a rewritten `version`. If every remaining change is covered, apply with this preview's plan value.
4. Otherwise report the uncovered changes and apply only with the user's approval.

## A retained record lacks metadata

Pass the named package explicitly with `--skill <name>` so its record is refreshed from the source, and preview again. Do not edit the lock by hand. In the widened preview, conflict or not, first check the fields that were invalid (named by the narrow conflict or seen in the lock) on that package: if none of them still needs a repair—because it has no `record` entry at all, or because its `recorded` value is now valid under the [lock format](lock-format.md), where absence is invalid only for required fields and omitting optional `dependencies` or `upstream` is valid—something else repaired the record in the meantime. In that case, preview the original narrow selection again and decide from step 1 on that preview (keeping any version conflict binding when the original selection itself requires the package). Otherwise, for that package, a `record` entry is the repair itself, and covered, only when it is for one of those fields and its `recorded` value is still invalid under the lock format (including absent for a required field). An entry for any other field—such as valid `cues` or a valid `version` that differs from the source's—or any action other than `unchanged` for that package is a further change, which goes through step 3.

## An apply stops on a stale plan

The catalog or the source no longer matches the preview. Do not rerun with the new plan value. If you had widened the selection only to refresh a retained record, preview the original selection again. Then decide from step 1 with the preview you now have, reporting the changes that differ from the earlier one without guessing at the cause.
