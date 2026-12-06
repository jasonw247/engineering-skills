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

3. If every package in `skills/` matches the published `skills.lock.json` (SHA-256 per file, as in the [lock format](lock-format.md)), the install had already committed. Leave `skills/` as it is, move the staging directory to a folder outside the catalog, remove the marker, and preview again. Stop here.
4. Otherwise classify each copy of an affected package, in `skills/` and in staging, by hashing its files and comparing:
   - It matches the published lock: this is the copy the catalog should hold.
   - It matches the staged `lock.json`, when that file is present: this is the intended replacement, with no other changes.
   - It matches neither: its origin is unknown. It may contain someone's edit. Say so; do not describe it as installer output.
5. Restore each package the published lock records. Move the copy that matches the published lock back to `skills/<name>`, after moving whatever occupies that path into a folder outside the catalog. Keep every copy that matches neither lock until the user decides.
6. A package in `skills/` that the published lock does not record needs evidence before it moves. The interrupted install may have created it, or it may be an unmanaged folder that was there before and that the install was about to adopt; the files look the same in both cases. Move it out of the catalog only when something shows it was absent before, such as an earlier preview that listed it as `install`. If the earlier preview listed `adopt-identical`, or nothing shows what was there, leave it in place and report it as unmanaged.
7. Remove the marker and the staging directory last, then preview again. Run a new apply only if the user asks for the install to be retried.
