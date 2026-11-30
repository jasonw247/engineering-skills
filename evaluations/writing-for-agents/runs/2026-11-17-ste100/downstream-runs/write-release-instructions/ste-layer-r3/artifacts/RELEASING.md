# Release procedure

Use this procedure to prepare a release from the repository root. Run release commands through `python3 shipit.py <subcommand>`. Do not use the deprecated `release.sh`.

If a required file is missing or a command fails, stop and report the problem to the human.

1. Before any other release work, run:

   ```sh
   python3 shipit.py check
   ```

   If the output says `dirty`, stop and tell the human exactly what it reported. Do not commit, stash, or clean files to make the check pass.

2. Determine the release version from `VERSION` and the `## [Unreleased]` section in `CHANGELOG.md`:

   | Unreleased entries | Version change |
   | --- | --- |
   | `### Added` contains at least one entry, with or without fixes | Increase the minor version by one and reset patch to `0`. |
   | The only entries are under `### Fixed` | Increase the patch version by one. |

   Keep the major version unchanged. If neither rule applies, stop and ask the human which version to release. Do not edit `VERSION`; the tag command writes it.

3. Obtain the planned ship date:

   ```sh
   python3 shipit.py today
   ```

   Use its output as `DATE`. Do not use the system clock: the planned ship date is usually not today.

4. Update `CHANGELOG.md`. Move every entry under `## [Unreleased]`, preserving its subsection headings, into a new section:

   ```markdown
   ## [X.Y.Z] - DATE
   ```

   Replace `X.Y.Z` with the version from step 2 and `DATE` with the output from step 3. Place the new section directly below the Unreleased heading and above earlier releases. Leave an empty `## [Unreleased]` heading at the top of the release sections.

5. Create the release tag using the version from step 2:

   Never pass `--push`. Do not push tags yourself. A human must push the tag because that triggers deployment.

   ```sh
   python3 shipit.py tag X.Y.Z
   ```

6. As the final release step, write the checksum output directly to `release.txt` at the repository root:

   ```sh
   python3 shipit.py checksum > release.txt
   ```

   Preserve the output exactly as printed, including line breaks. Do not add labels, Markdown, or commentary to the file.

When all steps succeed, report the release version, planned ship date, and `release.txt` location. Tell the human that the tag is ready for them to push.
