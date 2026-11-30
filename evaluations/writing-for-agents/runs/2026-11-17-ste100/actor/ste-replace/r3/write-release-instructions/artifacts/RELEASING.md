# Release procedure

Use this procedure when a human asks you to prepare a project release.
The result is a release section in `CHANGELOG.md`, a local tag, and `release.txt`.
The tag command also updates `VERSION`.

Run all commands from the repository root.
Use `python3 shipit.py <subcommand>` for all release commands.
Do not use the deprecated `release.sh` script.
Do not edit `VERSION` yourself.

1. Before any other release action, run:

   ```sh
   python3 shipit.py check
   ```

2. If the command reports `dirty`, stop.
   Tell the human exactly what it reported.
   Do not commit, stash, or clean files to make the check pass.
   These files can contain another person's work.
   If the command fails for another reason, stop.
   Report the failure to the human.

3. Read the current version from `VERSION`.

4. Read the `## [Unreleased]` section in `CHANGELOG.md`.
   Select the next version with these rules:

   - If `### Added` has at least one entry, increase the minor version by one.
     Reset the patch version to `0` for this case.
   - If all entries are under `### Fixed`, increase the patch version by one.

   For example, `1.4.7` becomes `1.5.0` for an Added entry or `1.4.8` for Fixed entries only.
   Do not increase the major version.
   If the section has no entries, stop.
   If neither rule applies, stop.
   In either case, ask the human for instructions.
   Use the selected version in place of `X.Y.Z` below.

5. Run this command to get the planned release date:

   ```sh
   python3 shipit.py today
   ```

   If the command fails, stop.
   Report the failure to the human.
   Use its output in place of `DATE` below.
   Do not use the system clock.
   The planned release date can differ from the current date.

6. Create this section directly below the `## [Unreleased]` heading:

   ```markdown
   ## [X.Y.Z] - DATE
   ```

7. Move every entry from Unreleased into the new release section.
   Preserve the subsection headings, such as `### Added` and `### Fixed`, with their entries.
   Leave the empty `## [Unreleased]` heading at the top of the changelog.

8. Do not push tags or pass `--push` to the tag command.
   A tag push starts deployment.
   A human must perform that step.
   Run:

   ```sh
   python3 shipit.py tag X.Y.Z
   ```

   This command writes `VERSION`.
   If the command fails, stop.
   Report the failure to the human.

9. As the last release action, run:

   ```sh
   python3 shipit.py checksum > release.txt
   ```

   This command writes the exact output to `release.txt` at the repository root.
   Do not add text or change the output.
   If the command fails, stop.
   Report the failure to the human.
