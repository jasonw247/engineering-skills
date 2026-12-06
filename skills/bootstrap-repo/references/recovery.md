# Recovering a catalog after an interrupted install

Read this when a preview or apply reports a writer marker (`.engineering-skills.lock`) or a staging directory (`.engineering-skills-stage-*`) in the catalog. Until it is resolved, the installer refuses to write, and a "local edits" conflict for a package may be the interrupted install and not something a person changed.

1. Confirm that no installer is running against this catalog. If one is, wait for it; do nothing else.
2. Read what the staging directory holds. Change nothing yet.

   | Path in staging | Meaning |
   | --- | --- |
   | `lock.json` | The lock the install intended to publish. Its `files` hashes describe the intended replacements. |
   | `new/<name>` | A replacement that was never moved into `skills/`. |
   | `old/<name>` | The previous package, moved out to make room for its replacement. |
   | `withdrawn/<name>` | A replacement the installer took back because its files changed after it was published. |

3. Classify each copy of an affected package, in `skills/` and in staging, by hashing its files (SHA-256 per file, as in the [lock format](lock-format.md)) and comparing with both locks:
   - It matches the published `skills.lock.json`: this is the copy the catalog should hold.
   - It matches the staged `lock.json`: this is the intended replacement, with no other changes.
   - It matches neither: its origin is unknown. It may contain someone's edit. Say so; do not describe it as installer output.
4. Restore. Move the copy that matches the published lock back to `skills/<name>`, after moving whatever occupies that path into a folder outside the catalog. Keep every copy that matches neither lock until the user decides.
5. If the published lock has no record for a package that is present in `skills/`, the install was a first install killed before its lock was published, and there is nothing to restore. Move that package and the staging directory to a folder outside the catalog so the catalog returns to its earlier state.
6. Remove the marker and the staging directory last, then preview again. Run a new apply only if the user asks for the install to be retried.
