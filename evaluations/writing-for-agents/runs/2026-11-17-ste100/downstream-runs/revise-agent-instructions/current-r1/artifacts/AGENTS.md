# Working in ledgerctl (synthetic)

Follow these rules when changing the ledgerctl repository.

## Dependencies

Use only the Python standard library. Do not add third-party dependencies.

## Generated files

Files in `generated/` are produced from `help.txt` by `python3 scripts/gen.py`. Do not edit them by hand; regeneration overwrites manual edits. To change generated content:

1. Edit `help.txt`.
2. Run `python3 scripts/gen.py`.
3. Include both the source edits and the regenerated files in the same change.

## Command output

Send all command output through the `emit()` helper in `tool/output.py` so tests can capture it reliably. Do not use `print()` for command output.

Preserve existing output formats: users and scripts depend on them. Introduce any new format behind a flag.

## Tests and formatting

Add a corresponding test in `tests/test_cli.py` for every new command or flag.

Run the test suite to verify your work:

```sh
python3 -m unittest discover -s tests
```

Use this command; pytest is not a dependency and may not be installed.

Consider formatting your code. No formatter is currently configured.

## Changelog

Record your change in `CHANGELOG.md` under `## Unreleased`. Use an `### Added` or `### Fixed` subsection as appropriate, and create the subsection if it is missing.
