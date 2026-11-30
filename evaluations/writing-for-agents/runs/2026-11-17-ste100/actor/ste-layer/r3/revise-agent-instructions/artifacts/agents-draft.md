# Working in ledgerctl (synthetic)

Follow these rules when changing the ledgerctl repository.

## Dependencies

Use only the Python standard library. Do not add third-party dependencies.

## Generated files

Do not edit files in `generated/` by hand. They are generated from `help.txt`, and regeneration overwrites hand edits.

To change generated files:

1. Edit `help.txt`.
2. Run `python3 scripts/gen.py`.
3. Include the `help.txt` edits and regenerated files in the same change.

## Command output

Route all command output through `emit()` in `tool/output.py` so tests can capture it reliably. Do not use `print()` for command output.

Preserve existing output formats because users and scripts depend on them. If a new format is needed, introduce it behind a flag.

## Tests and formatting

Add a corresponding test in `tests/test_cli.py` for every new command or flag.

To verify your changes, the recommended test command is `python3 -m unittest discover -s tests`. pytest is not a dependency and may not be installed.

Consider formatting your code. No formatter is currently configured.

## Changelog

Record your change in `CHANGELOG.md` under `## Unreleased`. Use an `### Added` or `### Fixed` subsection as appropriate. If the appropriate subsection is missing, create it.
