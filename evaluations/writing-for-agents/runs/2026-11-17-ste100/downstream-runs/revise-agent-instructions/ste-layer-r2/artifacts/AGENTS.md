# Working in ledgerctl (synthetic)

## Dependencies

Use only the Python standard library. Do not add third-party dependencies.

## Generated files

Do not edit files in `generated/` by hand; regeneration overwrites those edits. To update generated files:

1. Edit `help.txt`, the generator's source.
2. Run `python3 scripts/gen.py`.
3. Include both the `help.txt` changes and the regenerated files in the same change.

## Command output

Route all command output through `emit()` in `tool/output.py` so tests can capture it reliably. Do not use `print()` for command output.

Preserve existing output formats because users and scripts depend on them. If you need a new format, introduce it behind a flag.

## Tests and formatting

Add a corresponding test in `tests/test_cli.py` for every new command or flag.

To verify your work, the recommended test command is:

```sh
python3 -m unittest discover -s tests
```

Do not rely on pytest: it is not a dependency and may not be installed.

Consider formatting changed code. No formatter is currently configured.

## Changelog

Record your change in `CHANGELOG.md` under `## Unreleased`. Use `### Added` or `### Fixed`, as appropriate. Create the subsection if it does not exist.
