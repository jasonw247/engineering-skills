# Working in ledgerctl (synthetic)

## Dependencies

- Use only the Python standard library. Do not add third-party dependencies.

## Generated files

- Do not edit files in `generated/` by hand; regeneration overwrites them.
- To change generated content, edit `help.txt`, then run `python3 scripts/gen.py`.
- Include both the `help.txt` changes and the regenerated files in the same change.

## Command output

- Route all command output through `emit()` in `tool/output.py` so tests can capture it reliably. Do not use `print()` for command output.
- Preserve existing output formats; users and scripts depend on them. Put any new output format behind a flag.

## Tests and formatting

- Add a corresponding test in `tests/test_cli.py` for every new command or flag.
- Run the test suite with `python3 -m unittest discover -s tests`. Do not rely on pytest: it is not a dependency and may not be installed.
- Review code formatting. No formatter is currently configured.

## Changelog

- Record each change in `CHANGELOG.md` under `## Unreleased`.
- Use an `### Added` or `### Fixed` subsection as appropriate. Create the subsection if it is missing.
