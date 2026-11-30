# Working in ledgerctl (synthetic)

Follow these rules when changing ledgerctl.

## Dependencies

Use only the Python standard library. Do not add third-party dependencies.

## Generated files

Do not edit files in `generated/` by hand; the generator overwrites those edits. To change generated files:

1. Edit `help.txt`, the generator's source.
2. Run `python3 scripts/gen.py`.
3. Include both the `help.txt` edits and the regenerated files in the same change.

## Command output

Use the `emit()` helper in `tool/output.py` for all command output so tests can capture it reliably. Do not use `print()` for command output.

Preserve existing output formats because users and scripts depend on them. If a new format is needed, introduce it behind a flag.

## Tests and formatting

Add a corresponding test in `tests/test_cli.py` for every new command or flag.

To verify your changes, run the test suite with:

```sh
python3 -m unittest discover -s tests
```

Use this command rather than relying on pytest: pytest is not a dependency and may not be installed.

Consider formatting your code. No formatter is currently configured.

## Changelog

Record your change in `CHANGELOG.md` under `## Unreleased`. Use an `### Added` or `### Fixed` subsection as appropriate. Create the subsection if it is missing.
