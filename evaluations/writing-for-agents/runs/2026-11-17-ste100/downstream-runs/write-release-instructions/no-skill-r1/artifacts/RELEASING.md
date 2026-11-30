# Cutting a release

Run all commands from the repository root. Use `python3 shipit.py <subcommand>` for the release workflow. Do not use the deprecated `release.sh`.

Follow these steps in order. If a command fails, stop and report the failure to the human before proceeding.

1. **Check the repository before doing any release work.**

   ```sh
   python3 shipit.py check
   ```

   If it reports `dirty`, stop and tell the human exactly what it reported. Do not commit, stash, or clean files to make the check pass; they may be someone's work in progress.

2. **Choose the next version.** Read the current version from `VERSION` and inspect the `## [Unreleased]` section of `CHANGELOG.md`:

   - If `### Added` contains at least one entry, increment the minor version and reset patch to zero: `X.Y.Z` becomes `X.(Y+1).0`.
   - If the section contains only `### Fixed` entries, increment the patch version: `X.Y.Z` becomes `X.Y.(Z+1)`.
   - If there are no entries, or neither rule applies, stop and ask the human how to proceed.

   Never bump the major version. Do not edit `VERSION` yourself; the tag command writes it.

3. **Get the planned release date.**

   ```sh
   python3 shipit.py today
   ```

   Use its output as `DATE` in the changelog. Do not use the system clock: the planned ship date may differ from today's date.

4. **Update `CHANGELOG.md`.** Leave an empty `## [Unreleased]` heading at the top of the release sections. Directly below it, create `## [X.Y.Z] - DATE`, substituting the chosen version and the date returned above. Move every entry previously under Unreleased into this new release section, preserving its subsection headings and content. Leave older release sections intact.

5. **Create the release tag.** Substitute the chosen version for `X.Y.Z`:

   ```sh
   python3 shipit.py tag X.Y.Z
   ```

   Never pass `--push` or push tags yourself. Pushing tags triggers deployment and is a human step.

6. **Write the checksum as the final release step.**

   ```sh
   python3 shipit.py checksum > release.txt
   ```

   This writes `release.txt` at the repository root. Its contents must be exactly the checksum command's output, as printed. Do not add labels, formatting, or commentary, and do not append to an existing file.

After successful completion, report the release version, planned release date, and location of `release.txt` to the human. Remind them that pushing the tag remains their step.
