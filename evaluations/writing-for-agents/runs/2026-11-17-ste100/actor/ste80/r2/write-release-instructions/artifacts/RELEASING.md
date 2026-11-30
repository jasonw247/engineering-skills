# Release instructions

Run these steps from the repository root. Use `python3 shipit.py <subcommand>` for all release operations. Do not use the deprecated `release.sh`.

If a command fails, stop and report the command and its output to the human. Do not continue to the next step.

## 1. Check the repository

Before any other release work, run:

```sh
python3 shipit.py check
```

If the output says `dirty`, stop and tell the human what the command reported. Do not commit, stash, or clean files to make the check pass. These files can contain work in progress.

## 2. Select the release version

Read the current version from `VERSION`. Read the entries under `## [Unreleased]` in `CHANGELOG.md`.

- If `### Added` has at least one entry, increase the minor version by 1. Set the patch version to 0.
- If Unreleased contains only `### Fixed` entries, increase the patch version by 1.
- If neither rule applies, stop and ask the human how to proceed.

Keep the major version unchanged. An agent must never increase the major version. Do not edit `VERSION` yourself. The tag command writes it.

In the steps below, replace `X.Y.Z` with the selected version.

## 3. Update the changelog

Run:

```sh
python3 shipit.py today
```

Use its output as `DATE`. Do not use the system clock. This date is the planned ship date and can differ from today's date.

Edit `CHANGELOG.md`:

1. Leave an empty `## [Unreleased]` heading at the top of the release sections.
2. Insert `## [X.Y.Z] - DATE` directly below it.
3. Move every Unreleased entry into the new release section. Keep the subsection headings, such as `### Added` and `### Fixed`, with their entries.
4. Keep the older release sections below the new section.

## 4. Tag the release

After the changelog update, run:

```sh
python3 shipit.py tag X.Y.Z
```

Never pass `--push`. Do not push tags by any other command. A human must push the tags because that action triggers the deploy.

## 5. Write the checksum

As the last release step, run:

```sh
python3 shipit.py checksum > release.txt
```

This writes the command's output to `release.txt` at the repository root. Keep the output exactly as printed. Do not add labels, Markdown, or other text.
