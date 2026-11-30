# Cut a release

Run all commands from the repository root. Use `python3 shipit.py <subcommand>` for release operations. Do not use the deprecated `release.sh`.

## Procedure

1. Before any other release work, run:

   ```sh
   python3 shipit.py check
   ```

   If the output says `dirty`, stop and tell the human exactly what the command reported. Do not commit, stash, or clean files to make the check pass. Those files may contain someone's in-progress work.

   Continue only after the check succeeds. If a required file is missing or a command fails, stop and report the problem. Do not continue with later steps.

2. Determine the release version from `VERSION` and the `## [Unreleased]` section of `CHANGELOG.md`:

   | Unreleased entries | Version change |
   | --- | --- |
   | `### Added` contains at least one entry | Increase the minor version by one and reset patch to `0`. |
   | All entries are under `### Fixed` | Increase the patch version by one. |

   Keep the major version unchanged. Never bump the major version as an agent. If Unreleased has no entries, or neither rule applies, stop and ask the human for direction.

   For example, `1.4.7` becomes `1.5.0` with an Added entry, or `1.4.8` with only Fixed entries. In the remaining steps, replace `X.Y.Z` with the selected version.

   Do not edit `VERSION` yourself. The tag command writes it.

3. Obtain the planned release date:

   ```sh
   python3 shipit.py today
   ```

   Use the returned date as `DATE` below. Do not use the system clock: the planned ship date is usually not today.

4. Update `CHANGELOG.md`. Leave an empty `## [Unreleased]` heading at the top of the release sections. Immediately below it, insert:

   ```markdown
   ## [X.Y.Z] - DATE
   ```

   Move every entry previously under Unreleased into the new release section. Preserve the entries and their subsection headings, including `### Added` and `### Fixed` where present. Leave earlier release sections unchanged.

5. Create the release tag:

   Never pass `--push` or push tags by another command. A human must push the tag because that action triggers deployment.

   ```sh
   python3 shipit.py tag X.Y.Z
   ```

6. As the final release operation, run the checksum command and save its output at the repository root:

   ```sh
   python3 shipit.py checksum > release.txt
   ```

   Keep the output exactly as printed, including line breaks. Do not add labels, formatting, or commentary to `release.txt`.

## Completion

Confirm that `VERSION` contains the selected version, the changelog contains the dated release section, and Unreleased is empty. Confirm that the tag command succeeded and `release.txt` contains the checksum command's exact output.

Report the release version, planned release date, tag result, and updated files to the human. State that the tag still needs a human push to trigger deployment. If the procedure stopped, report the failed step and its output instead of claiming completion.
