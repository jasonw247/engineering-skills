# Working in ledgerctl

## Verify changes

- Run the test suite with `python3 -m unittest discover -s tests`. pytest is not a dependency and may not be installed.
- Review code formatting. No formatter is configured.
- Add a corresponding test in `tests/test_cli.py` for every new command or flag.

## Update generated files

- Do not edit files in `generated/` by hand. The generator overwrites these files.
- To change generated files, edit `help.txt`, then run `python3 scripts/gen.py`.
- Include both the `help.txt` edits and the regenerated files in the same change.

## Preserve command output

- Send all command output through the `emit()` helper in `tool/output.py`. Do not use `print()` for command output. This lets tests capture output reliably.
- Keep existing output formats unchanged. Users and scripts depend on them.
- Put any new output format behind a flag.

## Record changes

- Record your change in `CHANGELOG.md` under `## Unreleased`.
- Use an `### Added` or `### Fixed` subsection, as appropriate. Create the subsection if it does not exist.

## Keep dependencies limited

- Use only the Python standard library. Do not add third-party dependencies.
