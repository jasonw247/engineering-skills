Keep #34 open. The patch still misses a core requirement.

**F1 — P2, correctness:** [patch.py:3](<temporary>/opaque-trial-v3oyk0mr/patch.py:3) scans only `addresses[:3]`. Duplicates or empty entries can prevent later qualifying addresses from being returned.

Reproduced examples:

- `[" A ", "a", "b", "c"]` returns `["a", "b"]`; expected `["a", "b", "c"]`.
- `["", " ", "\t", " D "]` returns `[]`; expected `["d"]`.

The slicing is inherited from `before.py`, but it remains incompatible with the ticket. Iterate through the full input and stop after collecting three distinct nonempty normalized addresses.

Acceptance criteria:

| Criterion | Status and evidence |
|---|---|
| First three distinct nonempty addresses | **Incomplete:** both reproductions above fail. |
| Preserve input order | Implemented; verified on representative inputs. |
| Trim and lowercase before comparing and returning | Implemented; verified with whitespace, mixed case, and duplicates. |
| Leave input unchanged | Implemented; checked across all reproduction cases. |
| Return `[]` for no matches | Implemented; verified for empty and whitespace-only lists. |

Reviewed `before.py`, `patch.py`, the ticket, and the supplied test using the read-only `code-review` skill. `python3 -B -m unittest -v` passes its one test, but that test never examines inputs beyond position three. Additional checks used `python3 -B`. No files changed.
