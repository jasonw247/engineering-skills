# Working in ledgerctl (synthetic)

## Dependencies

Use only the Python standard library. Do not add third-party dependencies.

## Generated files

Do not edit files in `generated/` by hand; manual edits will be overwritten. To update them:

1. Edit `help.txt`, the source for the generated files.
2. Run `python3 scripts/gen.py`.
3. Include both the `help.txt` changes and the regenerated files in the same change.

## Command output

- Route all command output through the `emit()` helper in `tool/output.py` so tests can capture it reliably. Do not use `print()` for command output.
- Preserve existing output formats; users and scripts depend on them.
- Introduce any new output format behind a flag.

## Tests and formatting

- Add a corresponding test in `tests/test_cli.py` for every new command or flag.
- Run the test suite with `python3 -m unittest discover -s tests`. Do not rely on pytest; it is not a dependency and may not be installed.
- Review code formatting. No formatter is configured.

## Changelog

Record each change in `CHANGELOG.md` under `## Unreleased`. Use an `### Added` or `### Fixed` subsection as appropriate, and create the subsection if it does not exist.
