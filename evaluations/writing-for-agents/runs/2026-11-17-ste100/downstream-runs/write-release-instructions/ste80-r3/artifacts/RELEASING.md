# Release instructions

Run all commands from the repository root. Use `python3 shipit.py <subcommand>` for release operations. Do not use the deprecated `release.sh`.

## 1. Check the repository

Before any other release work, run:

```sh
python3 shipit.py check
```

If the command reports `dirty`, stop. Tell the human what the command reported. Do not commit, stash, or clean files to make the check pass. These files can contain work in progress.

If the check fails for another reason, stop and report the failure.

## 2. Select the release version

Read the current version from `VERSION`. Read the entries under `## [Unreleased]` in `CHANGELOG.md`.

- If `### Added` has at least one entry, increase the minor version by 1 and set the patch version to `0`. Apply this rule even if there are also `### Fixed` entries.
- If there are only `### Fixed` entries, increase the patch version by 1.
- Never increase the major version as an agent.

If there are no entries, or neither rule applies, stop and ask the human which version to use.

Use the selected version in place of `X.Y.Z` below. Do not edit `VERSION` yourself. The `tag` command writes it.

## 3. Prepare the changelog

Get the planned ship date:

```sh
python3 shipit.py today
```

Use the date from this command as `DATE`. Do not use the system clock. The planned ship date can differ from today's date.

In `CHANGELOG.md`:

1. Leave an empty `## [Unreleased]` heading at the top of the release sections.
2. Add `## [X.Y.Z] - DATE` directly below that heading.
3. Move every entry from Unreleased into the new release section. Keep the subsection headings, such as `### Added` and `### Fixed`, with their entries.
4. Keep earlier release sections below the new section.

## 4. Create the release tag

After the changelog is ready, run:

```sh
python3 shipit.py tag X.Y.Z
```

Never pass `--push`. Do not push tags yourself. A human must push the tag because that action triggers the deploy.

## 5. Write the checksum file

After the tag command succeeds, run:

```sh
python3 shipit.py checksum > release.txt
```

This writes the command output to `release.txt` at the repository root. Preserve the output exactly as printed. Do not add labels, formatting, or other text.
