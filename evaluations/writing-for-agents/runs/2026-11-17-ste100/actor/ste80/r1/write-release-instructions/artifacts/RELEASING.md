# Release instructions

Run all commands from the repository root. Use `python3 shipit.py <subcommand>` for the release. Do not use the deprecated `release.sh`.

Follow these steps in order. If a command fails, stop and report its output to the human. Do not continue to the next step.

## 1. Check the repository

Before any other release work, run:

```sh
python3 shipit.py check
```

If it reports `dirty`, stop and tell the human what it reported. Do not commit, stash, or clean files to make the check pass. The files can contain work in progress.

## 2. Select the version

Read the current version from `VERSION`. Read the entries under `## [Unreleased]` in `CHANGELOG.md`.

- If `### Added` has at least one entry, increase the minor version by 1 and set the patch version to 0. Use this rule even if there are also `### Fixed` entries.
- If there are only `### Fixed` entries, increase the patch version by 1.
- If neither rule applies, stop and ask the human which version to use.

Keep the major version unchanged. Never increase the major version as an agent. Do not edit `VERSION` yourself. The tag command writes it.

In the commands below, replace `X.Y.Z` with the selected version.

## 3. Update the changelog

Get the planned ship date:

```sh
python3 shipit.py today
```

Use the date that this command returns. Do not use the system clock. The planned ship date can differ from the current date.

In `CHANGELOG.md`:

1. Keep an empty `## [Unreleased]` heading at the top of the release sections.
2. Insert `## [X.Y.Z] - DATE` directly below that heading. Replace `DATE` with the date from `shipit.py today`.
3. Move every entry from Unreleased into the new release section. Keep its subsection headings, such as `### Added` and `### Fixed`.
4. Keep all older release sections below the new section.

## 4. Create the release tag

After the changelog update, run:

```sh
python3 shipit.py tag X.Y.Z
```

Never pass `--push`. Do not push the tag through another command. A human must push the tag because that action triggers the deploy.

## 5. Write the checksum output

As the last release step, run:

```sh
python3 shipit.py checksum > release.txt
```

This writes the command output to `release.txt` at the repository root. Keep the output exactly as printed. Do not add labels, Markdown, or other text.
