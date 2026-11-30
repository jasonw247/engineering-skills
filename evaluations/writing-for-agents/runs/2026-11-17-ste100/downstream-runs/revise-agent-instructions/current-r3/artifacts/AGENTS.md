# Working in ledgerctl (synthetic)

Follow these rules when making changes in the ledgerctl repository.

## Dependencies

Use only the Python standard library. Do not add third-party dependencies.

## Generated files

Files in `generated/` are produced from `help.txt`. Do not edit them by hand; regeneration overwrites manual edits. To change generated content:

1. Edit `help.txt`.
2. Run `python3 scripts/gen.py`.
3. Include the source change and regenerated files in the same change.

## Command output

Route all command output through the `emit()` helper in `tool/output.py` so tests can capture it reliably. Do not use `print()` for command output.

Preserve existing output formats because users and scripts depend on them. If a new format is needed, introduce it behind a flag.

## Tests and formatting

Every new command or flag must have a corresponding test in `tests/test_cli.py`.

Run `python3 -m unittest discover -s tests` to verify your changes. Use this command rather than relying on pytest, which is not a dependency and may not be installed.

Consider formatting the code you change. No formatter is currently configured.

## Changelog

Record your change in `CHANGELOG.md` under `## Unreleased`. Use an `### Added` or `### Fixed` subsection as appropriate, and create the subsection if it does not exist.
