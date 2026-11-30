# Release procedure

Use this procedure to prepare a project release for a human to push.
The result is a release tag, an updated changelog, and `release.txt` at the repository root.

1. Before any other release action, run this command from the repository root:

   ```sh
   python3 shipit.py check
   ```

   If the output says `dirty`, stop and report the output to the human.
   Do not commit, stash, or clean files to make the check pass.
   These files can contain work from another person.

   If any command in this procedure fails, stop and report its output to the human.

2. Use `python3 shipit.py <subcommand>` for all release commands.
   Do not use the deprecated `release.sh` script.

3. Read the current version from `VERSION`.
   Do not edit `VERSION` yourself.
   The `tag` command writes this file.

4. Read the `## [Unreleased]` section in `CHANGELOG.md`.
   Select the new version with these rules:

   - If `### Added` has at least one entry, increase the minor version by one.
     Set the patch version to `0`.
     This rule also applies when `### Fixed` has entries.
   - If the section contains only `### Fixed` entries, increase the patch version by one.
     Keep the minor version unchanged.
   - If neither rule applies, stop and ask the human to select the version.

   Keep the major version unchanged.
   Use the selected version wherever this procedure shows `X.Y.Z`.

5. Get the release date with this command:

   ```sh
   python3 shipit.py today
   ```

   Use its output wherever this procedure shows `DATE`.
   Do not use the system clock.
   This command gives the planned ship date, which can differ from the current date.

6. Add `## [X.Y.Z] - DATE` directly below `## [Unreleased]` in `CHANGELOG.md`.
   Move every entry from `Unreleased` into the new section.
   Keep each entry under its original subsection heading.
   Keep an empty `## [Unreleased]` section above the new section.

7. Do not push tags or pass `--push`.
   If you push a tag, you start deployment.
   A human must push the tag.

   Create the release tag with this command:

   ```sh
   python3 shipit.py tag X.Y.Z
   ```

8. Run this command:

   ```sh
   python3 shipit.py checksum
   ```

   Write its output, exactly as printed, into `release.txt` at the repository root.
   Do not add labels or change the output.
