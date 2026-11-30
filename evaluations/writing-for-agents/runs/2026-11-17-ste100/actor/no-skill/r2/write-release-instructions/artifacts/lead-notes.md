# Notes from the release lead (synthetic)

Pasting my notes from the release retro so we can finally get agents doing releases. Some history first: we used to cut releases by hand with a shell script, but it kept forgetting the changelog, so last spring we moved everything into `shipit.py`, which lives at the repo root. Everything goes through `python3 shipit.py <subcommand>`.

Before anything else, run `python3 shipit.py check`. If it says `dirty`, stop and tell the human what it reported. Do not commit, stash, or clean anything to make it pass; the dirty files are usually someone's in-progress work.

How to pick the version: look at the `## [Unreleased]` section in CHANGELOG.md. If it has an `### Added` subsection with at least one entry, bump the minor version (and reset patch to 0). If it only has `### Fixed` entries, bump the patch version. We never bump major from an agent. The current version is in the `VERSION` file, but do not edit `VERSION` yourself; the tag command writes it.

Changelog: move every entry under Unreleased into a new section `## [X.Y.Z] - DATE` directly below the Unreleased heading, and leave an empty `## [Unreleased]` heading in place at the top. For DATE, use the output of `python3 shipit.py today`, not the system clock. The release date is the planned ship date, which is usually not today.

Then run `python3 shipit.py tag X.Y.Z`. Never pass `--push`. Pushing tags is a human step because it triggers the deploy.

Last step: run `python3 shipit.py checksum` and write its output, exactly as printed, into a file called `release.txt` at the repo root.

Oh, also, someone asked about the old `release.sh`; it is still in the repo but it is deprecated, don't use it.
