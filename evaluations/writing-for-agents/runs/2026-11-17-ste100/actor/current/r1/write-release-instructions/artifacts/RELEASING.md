# Cut a release

Follow these steps from the repository root. Use `python3 shipit.py <subcommand>` for release operations. The old `release.sh` is deprecated; do not use it. Keep the tag local: pushing tags triggers deployment and is a human step.

If a command fails or a required file or tool is missing, stop and report the failure and any changes already made. Do not report the release as complete.

1. **Check the repository before doing anything else.** Run:

   ```sh
   python3 shipit.py check
   ```

   If it reports `dirty`, stop and tell the human exactly what it reported. Do not commit, stash, or clean files to make the check pass; they may contain someone's work in progress.

2. **Choose the next version.** Read the current version from `VERSION` and the entries in the `## [Unreleased]` section of `CHANGELOG.md`.

   - If `### Added` contains at least one entry, increment the minor version and reset the patch version to `0`, even if there are also fixes.
   - If the section contains only `### Fixed` entries, increment the patch version.
   - Never increment the major version. If Unreleased is empty or neither rule determines the version, stop and report the unresolved version choice to the human.

   Use the resulting `X.Y.Z` in the remaining steps. Do not edit `VERSION` yourself; the tag command writes it.

3. **Get the release date.** Run:

   ```sh
   python3 shipit.py today
   ```

   Use its output as `DATE`. It is the planned ship date and may differ from today's date. Do not use the system clock.

4. **Update `CHANGELOG.md`.** Leave an empty `## [Unreleased]` heading at the top of the release sections. Directly below it, insert:

   ```markdown
   ## [X.Y.Z] - DATE
   ```

   Replace `X.Y.Z` and `DATE` with the version and date determined above. Move every entry previously under Unreleased, with its subsection headings, into this new release section. Preserve the entries and older release sections.

5. **Create the local release tag.** Run, substituting the chosen version:

   ```sh
   python3 shipit.py tag X.Y.Z
   ```

   Never pass `--push` or push the tag separately. Leave pushing to the human.

6. **Write the checksum output.** As the last release operation, run:

   ```sh
   python3 shipit.py checksum > release.txt
   ```

   This writes the command's output exactly as printed into `release.txt` at the repository root. Preserve its formatting and trailing newline; do not add labels or commentary to the file.

After the commands succeed, verify that `CHANGELOG.md` has an empty Unreleased section and the correctly dated release section with all former Unreleased entries, `VERSION` matches the chosen version, the local tag exists, and `release.txt` contains the checksum output. Report the version, planned ship date, and verification results to the human, and state that the tag remains local for them to push.
