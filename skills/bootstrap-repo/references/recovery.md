# Recovering a catalog after an interrupted install

Read this when a preview or apply reports a writer marker (`.engineering-skills.lock`) or a staging directory (`.engineering-skills-stage-*`) in the catalog. Until it is resolved, the installer refuses to write, and a "local edits" conflict for a package may be the interrupted install and not something a person changed.

Recovery puts the catalog back to what the published `skills.lock.json` records. It does not finish the interrupted install, and it deletes nothing. Steps 1 to 4 only read. Steps 5 to 7 move packages, so take them only when the request, or the user's approval of the moves you report, covers repairing this catalog. A request to install or update a skill does not.

1. Confirm that no installer is running against this catalog. If one is, wait for it; do nothing else. Note whether the marker exists now: step 7 removes only a marker seen here.
2. Read what the staging directory holds. Change nothing yet.

   | Path in staging | Meaning |
   | --- | --- |
   | `plan.json` | What the install set out to do with each selected package: `install` (no folder was there), `update`, `adopt-identical` (an identical unmanaged folder was already there), `unchanged`, or `remove` (a pruned package). It is written before anything moves, and deleted before the installer cleans up the rest of staging. |
   | `lock.json` | The lock the install intended to publish. Its `files` hashes describe the intended replacements. Absent once that lock has been published. |
   | `new/<name>` | A replacement that was never moved into `skills/`. |
   | `old/<name>` | The previous package, moved out to make room for its replacement or because the install was removing it. |
   | `withdrawn/<name>` | A replacement the installer took back because its files changed after it was published. |

3. Check from the published lock toward the files. For each package `skills.lock.json` records, hash `skills/<name>` and compare with the record (SHA-256 per file, as in the [lock format](lock-format.md)). A missing folder is a mismatch. Leave every package that matches where it is. With no published lock, nothing is recorded; go to step 6.
4. For each recorded package that is missing or different, classify every copy of it, in `skills/` and in staging:
   - It matches the published lock: this is the copy the catalog should hold.
   - It matches the staged `lock.json`: this is the intended replacement, with no other changes.
   - It matches neither: its origin is unknown. It may contain someone's edit. Say so; do not describe it as installer output.
5. Move the copy that matches the published lock back to `skills/<name>`, after moving whatever occupies that path into a folder outside the catalog. If no copy matches, leave the package as it is and report it. Keep every copy that matches neither lock until the user decides.
6. A package in `skills/` that the published lock does not record was either created by the interrupted install or was there before it. Move it to the folder outside the catalog only when all of these hold: `plan.json` lists it as `install`; staging holds `lock.json`, which is written after every replacement is staged; and staging holds neither `new/<name>` nor `withdrawn/<name>`. Together they show the installer moved its copy there. In every other case, including a missing `plan.json`, leave it in place and report it as unmanaged.
7. Move what remains of the staging directory to the folder outside the catalog and report any `withdrawn/` copy in it, which may hold an edit. Then remove the marker, if step 1 saw one, and preview again. A marker that appeared after step 1 belongs to a new install; leave it. Run a new apply only if the user asks for the install to be retried.
