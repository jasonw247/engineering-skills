# Cut a release

Run this procedure from the repository root. Use `python3 shipit.py <subcommand>` for release operations. Do not use the deprecated `release.sh`.

1. **Check the repository before doing anything else.**

   ```sh
   python3 shipit.py check
   ```

   If it reports `dirty`, stop and tell the human exactly what it reported. Do not commit, stash, or clean files to make the check pass; they may be someone's work in progress. If the check otherwise fails, stop and report the failure.

2. **Choose the next version.** Read the current version from `VERSION` and the entries under `## [Unreleased]` in `CHANGELOG.md`.

   - If `### Added` contains at least one entry, increment the minor version and reset the patch version to `0`, including when there are also fixes. For example, `1.4.7` becomes `1.5.0`.
   - If the unreleased entries consist only of `### Fixed` entries, increment the patch version. For example, `1.4.7` becomes `1.4.8`.
   - If there are no unreleased entries, the version cannot be read, or neither rule applies, stop and ask the human how to proceed.

   Never bump the major version. Do not edit `VERSION` yourself; the tag command writes it. In the steps below, replace `X.Y.Z` with the chosen version.

3. **Get the planned release date.**

   ```sh
   python3 shipit.py today
   ```

   Use the date this command prints as `DATE` below. Do not use the system clock: the planned ship date may differ from today's date. If the command fails or returns no usable date, stop and report the problem.

4. **Update `CHANGELOG.md`.** Move every entry under `## [Unreleased]`, preserving its text and subsection headings, into a new section headed `## [X.Y.Z] - DATE`. Place that section directly below the empty `## [Unreleased]` heading at the top, before older releases. For example:

   ```markdown
   ## [Unreleased]

   ## [1.5.0] - 2026-12-03

   ### Added
   - An entry moved from Unreleased.
   ```

   The version and date above are illustrative; use the values determined in steps 2 and 3. Verify that every unreleased entry moved to the new release section and that older release sections remain unchanged.

5. **Create the local release tag.**

   ```sh
   python3 shipit.py tag X.Y.Z
   ```

   Never pass `--push` or push tags yourself. A human pushes the tag because that action triggers deployment. If the tag command fails, stop and report its output before taking further release actions. After success, verify that `VERSION` contains the chosen version and that the local release tag exists.

6. **Write the checksum output.**

   ```sh
   python3 shipit.py checksum > release.txt
   ```

   This must be the last release operation. Keep `release.txt` at the repository root and preserve the command's output exactly, including whitespace and any final newline. Do not add a heading, explanation, or code fence. Confirm the command succeeded; on failure, report the error and do not treat `release.txt` as a completed checksum artifact.

Report the chosen version, planned release date, local tag, and paths to `CHANGELOG.md`, `VERSION`, and `release.txt`. State that the tag has not been pushed and that the human must push it to trigger deployment. If any step stopped, report the blocking condition and which release changes, if any, have already occurred.
