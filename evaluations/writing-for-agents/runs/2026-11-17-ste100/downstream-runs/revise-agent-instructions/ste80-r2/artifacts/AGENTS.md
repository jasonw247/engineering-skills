# Working in ledgerctl (synthetic)

## Tests and formatting

- Run the test suite with `python3 -m unittest discover -s tests`.
- Do not rely on pytest. It is not a dependency and may not be installed.
- Check code formatting. No formatter is configured.
- Add a corresponding test in `tests/test_cli.py` for every new command or flag.

## Generated files

Files in `generated/` come from `help.txt`. Manual edits will be overwritten.

To change these files:

1. Edit `help.txt`. Do not edit files in `generated/` by hand.
2. Run `python3 scripts/gen.py`.
3. Include `help.txt` and the generated files in the same change.

## Command output

- Send all command output through the `emit()` helper in `tool/output.py`. This lets tests capture output reliably.
- Do not use `print()` for command output.
- Preserve existing output formats. Users and scripts depend on them.
- Put any new output format behind a flag.

## Changelog

Record every change in `CHANGELOG.md` under `## Unreleased`.
Use an `### Added` or `### Fixed` subsection as appropriate.
Create the subsection if it does not exist.

## Dependencies

Use only the Python standard library. Do not add third-party dependencies.
