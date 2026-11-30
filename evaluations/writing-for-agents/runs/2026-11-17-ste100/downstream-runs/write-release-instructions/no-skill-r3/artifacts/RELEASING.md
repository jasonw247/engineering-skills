# Cutting a release

Run these steps in order from the repository root. Use `python3 shipit.py <subcommand>` for release operations. The root-level `release.sh` is deprecated; do not use it. Stop and report any failed command before proceeding.

## 1. Check the repository

Before doing anything else, run:

```sh
python3 shipit.py check
```

If it reports `dirty`, stop and tell the human exactly what it reported. Do not commit, stash, or clean files to make the check pass; they may be someone's work in progress.

## 2. Choose the version

Read the current version from `VERSION` and the entries under `## [Unreleased]` in `CHANGELOG.md`.

- If `### Added` contains at least one entry, bump the minor version and reset the patch version to `0`. This applies even if there are also fixes.
- If the entries are only under `### Fixed`, bump the patch version.
- Never bump the major version as an agent.

For example, from `2.4.7`, additions produce `2.5.0`; fixes alone produce `2.4.8`. If Unreleased is empty or its contents do not fit these rules, stop and ask the human how to proceed.

Use the chosen version in place of `X.Y.Z` below. Do not edit `VERSION` yourself; the tag command writes it.

## 3. Prepare the changelog

Get the planned ship date:

```sh
python3 shipit.py today
```

Use that command's output as `DATE`, not the system clock. The planned ship date may differ from today's calendar date.

In `CHANGELOG.md`, move every entry under Unreleased, preserving its subsection headings and content, into a new section headed `## [X.Y.Z] - DATE`. Place that section directly below the Unreleased heading and above previous releases. Leave an empty `## [Unreleased]` heading at the top of the release sections.

The resulting structure should be:

```markdown
## [Unreleased]

## [X.Y.Z] - DATE

### Added
…existing additions, if any…

### Fixed
…existing fixes, if any…

…previous release sections unchanged…
```

The placeholders illustrate the structure; use the actual version, command-provided date, and existing entries. Do not add empty subsections that were not present.

## 4. Create the release tag

After updating the changelog, run:

```sh
python3 shipit.py tag X.Y.Z
```

Never pass `--push`, and do not push the tag separately. A human must push tags because doing so triggers deployment.

## 5. Write the checksum

As the last release step, run the checksum command and write its output exactly as printed to `release.txt` at the repository root:

```sh
python3 shipit.py checksum > release.txt
```

Do not add labels, Markdown, or other text to the file. After successful completion, report the chosen version, planned ship date, and `release.txt` location to the human, and remind them that pushing the tag is their step.
