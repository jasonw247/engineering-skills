# Release procedure

Use this procedure when a human asks you to prepare a release of this project.
The result is a release tag, an updated changelog, and `release.txt` at the repository root.
A human pushes the tag to start the deploy.

Use `python3 shipit.py <subcommand>` for all release commands.
The `shipit.py` file is at the repository root.
Do not use the deprecated `release.sh` script.
Do not push tags.
Do not pass `--push` to the tag command.

If a command fails, stop and report the command and its output to the human.

1. Before any other release action, run this command from the repository root:

   ```sh
   python3 shipit.py check
   ```

   If the output says `dirty`, stop and tell the human what the command reported.
   Do not commit, stash, or clean files to make the check pass.
   The files can contain work that another person has not completed.

2. Read the current version from `VERSION`.

   Do not edit `VERSION` yourself.
   The tag command writes this file.

3. Read the `## [Unreleased]` section in `CHANGELOG.md`.

4. Select the next version from the entries in that section:

   - If `### Added` has at least one entry, increase the minor version by one.
     Set the patch version to `0`.
     For example, `1.4.7` becomes `1.5.0`.
   - If the section has only `### Fixed` entries, increase the patch version by one.
     For example, `1.4.7` becomes `1.4.8`.
   - If neither rule applies, stop and ask the human for the release version.

   Never increase the major version.
   In the steps below, `X.Y.Z` means the selected version.

5. Get the release date with this command:

   ```sh
   python3 shipit.py today
   ```

   Use its output as `DATE` in the next step.
   Do not use the system clock.
   This command supplies the planned ship date, which can differ from the current date.

6. Edit `CHANGELOG.md`:

   1. Insert `## [X.Y.Z] - DATE` directly below the `## [Unreleased]` heading.
   2. Move every entry from Unreleased into the new release section.
   3. Keep the subsection headings with their entries.
   4. Leave the empty `## [Unreleased]` heading at the top of the changelog.

7. Create the release tag with the selected version:

   ```sh
   python3 shipit.py tag X.Y.Z
   ```

   Never add `--push`.
   A tag push triggers the deploy and is a human step.

8. As the last release step, run the checksum command:

   ```sh
   python3 shipit.py checksum > release.txt
   ```

   This command writes its output directly to `release.txt` at the repository root.
   Preserve the output exactly as printed.
   Do not add a heading, explanation, or other text to the file.
