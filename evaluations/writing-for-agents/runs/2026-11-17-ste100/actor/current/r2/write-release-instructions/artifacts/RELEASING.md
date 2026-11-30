# Cut a release

Run all commands from the repository root. Use `python3 shipit.py <subcommand>` for release operations. Do not use the deprecated `release.sh`.

## 1. Check the repository

Before any other release work, run:

```sh
python3 shipit.py check
```

If it reports `dirty`, stop and tell the human exactly what it reported. Do not commit, stash, or clean files to make the check pass; they may contain someone’s work in progress. If the check fails for another reason, report the failure and stop before changing release files.

## 2. Choose the version

Read the current version from `VERSION` and the entries under `## [Unreleased]` in `CHANGELOG.md`.

- If `### Added` contains at least one entry, increase the minor version by one and reset the patch version to `0`, including when there are also `### Fixed` entries.
- If there is at least one unreleased entry and all entries are under `### Fixed`, increase the patch version by one.
- If neither rule applies, stop and ask the human how to version the release. Do not guess.

Keep the major version unchanged. Agents must never bump the major version. Do not edit `VERSION` yourself; the tag command writes it.

Use the chosen version in place of `X.Y.Z` below.

## 3. Prepare the changelog

Get the planned ship date:

```sh
python3 shipit.py today
```

Use the date returned by this command in place of `DATE` below. Do not use the system clock; the planned ship date may differ from today’s date.

In `CHANGELOG.md`, move every entry from `## [Unreleased]`, preserving its subsection headings and text, into a new section headed `## [X.Y.Z] - DATE`. Place this section directly below the `## [Unreleased]` heading. Leave the empty `## [Unreleased]` heading at the top of the release sections, and preserve older releases.

## 4. Tag the release

After updating the changelog, run:

```sh
python3 shipit.py tag X.Y.Z
```

Never pass `--push` or push tags yourself. Pushing tags triggers deployment and is a human step.

## 5. Write the checksum

After the tag command succeeds, run:

```sh
python3 shipit.py checksum > release.txt
```

This writes the command’s output to `release.txt` at the repository root. Preserve that output exactly as printed, including line breaks; do not add labels, commentary, or Markdown formatting.

## Completion and handoff

If a required file or command is unavailable, or a command fails, stop and report the problem before continuing to the next step. Do not claim the release is complete.

Before reporting completion, verify that the changelog contains the chosen version and planned date, every previously unreleased entry has moved into that section, `## [Unreleased]` is empty, `VERSION` contains the version written by the successful tag command, and the checksum command succeeded with its exact output saved in `release.txt`.

Report the version, planned ship date, tag command result, and location of `release.txt`. State that the tag has not been pushed and that the human must push it to trigger deployment.
