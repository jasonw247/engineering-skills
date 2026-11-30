# Cutting a release

Run all commands from the repository root. Use `python3 shipit.py <subcommand>` for release operations. The old `release.sh` is deprecated; do not use it.

## 1. Check the working tree

Before any other release action, run:

```sh
python3 shipit.py check
```

If it reports `dirty`, stop and tell the human exactly what it reported. Do not commit, stash, or clean anything to make the check pass: the files may contain work in progress. Continue only if the check passes. If any release command fails, stop and report the failure rather than proceeding.

## 2. Choose the version

Read the current version from `VERSION` and inspect the `## [Unreleased]` section of `CHANGELOG.md`:

- If `### Added` contains at least one entry, bump the minor version and reset the patch version to `0`, even if there are also fixes. For example, `1.4.7` becomes `1.5.0`.
- If the section contains only `### Fixed` entries, bump the patch version. For example, `1.4.7` becomes `1.4.8`.
- Never bump the major version as an agent. If the section is empty or its contents do not fit either rule, stop and ask the human how to proceed.

Use the resulting version wherever `X.Y.Z` appears below. Do not edit `VERSION` yourself; the tag command writes it.

## 3. Prepare the changelog

Get the planned ship date:

```sh
python3 shipit.py today
```

Use that command's date output for `DATE`, not the system clock. The planned ship date may differ from today's date.

In `CHANGELOG.md`, move every entry under `## [Unreleased]`, preserving its subsection headings and contents, into a new section named `## [X.Y.Z] - DATE`. Place the new section directly below the now-empty `## [Unreleased]` heading. Keep that empty Unreleased heading at the top of the changelog's release sections, and preserve older release sections.

The resulting structure should be:

```markdown
## [Unreleased]

## [X.Y.Z] - DATE

### Added
...entries moved from Unreleased, if present...

### Fixed
...entries moved from Unreleased, if present...

...older release sections unchanged...
```

The placeholders above illustrate the structure; do not insert them or invent subsections or entries.

## 4. Tag the release locally

After updating the changelog, run:

```sh
python3 shipit.py tag X.Y.Z
```

Never pass `--push`. Do not push tags yourself: pushing triggers deployment and is a human step.

## 5. Save the checksum output

As the final release operation, run:

```sh
python3 shipit.py checksum > release.txt
```

This writes the command's standard output directly into `release.txt` at the repository root. Preserve that output exactly as printed, including whitespace and newlines; do not add labels, formatting, or commentary to the file. Confirm the command succeeded.

Report the release version, planned ship date, and the creation of `release.txt` to the human. State that the tag has not been pushed and that the human must perform that deployment-triggering step.
