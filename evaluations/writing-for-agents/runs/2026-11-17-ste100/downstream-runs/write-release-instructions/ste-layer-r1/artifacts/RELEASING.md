# Cut a release

Follow these steps from the repository root. Use `python3 shipit.py <subcommand>` for release commands. Do not use the deprecated `release.sh`.

If a command fails or required information is missing, stop and report the failure or missing information to the human.

1. **Check the repository before any other release work.**

   ```sh
   python3 shipit.py check
   ```

   If the command reports `dirty`, stop and tell the human exactly what it reported. Do not commit, stash, or clean files to make the check pass. Those files may contain work in progress.

2. **Determine the release version.** Read the current version from `VERSION` and the entries under `## [Unreleased]` in `CHANGELOG.md`.

   - If `### Added` contains at least one entry, increment the minor version and reset the patch version to `0`.
   - If Unreleased contains only `### Fixed` entries, increment the patch version.
   - If neither rule applies, stop and ask the human which version to use.

   For example, `1.4.7` becomes `1.5.0` with an Added entry, or `1.4.8` with only Fixed entries.

   Never increment the major version. Do not edit `VERSION`; the tag command writes it.

3. **Obtain the release date.**

   ```sh
   python3 shipit.py today
   ```

   Use its output as `DATE`. This is the planned ship date, which may differ from today's date. Do not use the system clock.

4. **Update `CHANGELOG.md`.** Move every entry under Unreleased into a new section, preserving the entries and their subsection headings.

   Place the new section directly below the empty `## [Unreleased]` heading at the top:

   ```markdown
   ## [Unreleased]

   ## [X.Y.Z] - DATE
   ```

   Replace `X.Y.Z` with the version from step 2 and `DATE` with the output from step 3. Keep older release sections below the new section.

5. **Create the release tag.** Never pass `--push` or push tags yourself. A human pushes tags because that triggers deployment.

   Replace `X.Y.Z` with the selected version:

   ```sh
   python3 shipit.py tag X.Y.Z
   ```

6. **Write the checksum output to `release.txt` at the repository root.** Run this as the final release command:

   ```sh
   python3 shipit.py checksum > release.txt
   ```

   Preserve the output exactly as printed. Do not add labels, formatting, or commentary to the file.

Before reporting completion, verify that `CHANGELOG.md` has the empty Unreleased heading and the dated release section, `VERSION` matches the selected version, the tag command succeeded, and `release.txt` contains the checksum output. Report the version, planned ship date, and any unresolved issues. Tell the human that tag pushing remains their step.
