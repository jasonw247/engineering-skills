# Working in ledgerctl (synthetic)

## Tests and formatting

- Run the test suite with `python3 -m unittest discover -s tests`.
- Use unittest for this check. pytest is not a dependency and may not be installed.
- Add a test in `tests/test_cli.py` for every new command or flag.
- Consider formatting your code. No formatter is configured.

## Generated files

The files in `generated/` come from `help.txt`. Do not edit them by hand. The generator overwrites manual edits.

To change these files:

1. Edit `help.txt`.
2. Run `python3 scripts/gen.py`.
3. Include the changes to `help.txt` and the generated files in the same change.

## Command output

- Send all command output through the `emit()` helper in `tool/output.py`. This lets tests capture output reliably.
- Do not use `print()` for command output.
- Keep existing output formats unchanged. Users and scripts depend on them.
- If you need a new output format, put it behind a flag.

## Changelog

Record your change in `CHANGELOG.md` under `## Unreleased`.
Use an `### Added` or `### Fixed` subsection, as appropriate.
Create the subsection if it does not exist.

## Dependencies

Use only the Python standard library. Do not add third-party dependencies.
