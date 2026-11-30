# Working in ledgerctl (synthetic)

Follow these rules when changing the ledgerctl repository.

## Dependencies

Use only the Python standard library. Do not add third-party dependencies.

## Generated files

Files in `generated/` are produced from `help.txt`. Do not edit them by hand; regeneration overwrites manual edits. To change them:

1. Edit `help.txt`.
2. Run `python3 scripts/gen.py`.
3. Include both the `help.txt` edits and regenerated files in the same change.

## Command output

Route all command output through the `emit()` helper in `tool/output.py`, rather than `print()`, so tests can capture output reliably.

Preserve existing output formats because users and scripts depend on them. Introduce any new output format behind a flag.

## Tests and formatting

Add a corresponding test in `tests/test_cli.py` for every new command or flag.

Run the test suite with `python3 -m unittest discover -s tests` to verify your changes. pytest is not a dependency and may not be installed.

Consider formatting the code you change. No formatter is currently configured.

## Changelog

Record each change in `CHANGELOG.md` under `## Unreleased`. Use an `### Added` or `### Fixed` subsection as appropriate, and create the subsection if it does not exist.
