# Instructions for agents in ledgerctl

Use this procedure for each change in the `ledgerctl` repository.

## Change the code

1. Use only the Python standard library.
2. Do not add third-party dependencies.
3. Send all command output through the `emit()` helper in `tool/output.py`.
   This helper lets tests capture output reliably.
4. Do not use `print()` for command output.
5. Preserve the current output formats.
   Users and scripts depend on these formats.
6. If you add a new output format, require a flag to select it.

## Change generated files

Do not edit files in `generated/` by hand. The generator overwrites manual edits.
The generator uses `help.txt` to produce these files.

If your change requires different content in `generated/`, use these steps:

1. Edit `help.txt`.
2. Run `python3 scripts/gen.py`.
3. Include `help.txt` and the generated files in the same change.

## Add tests and a changelog entry

1. For each new command or flag, add a test in `tests/test_cli.py`.
2. Select `### Added` or `### Fixed` for your change under `## Unreleased` in `CHANGELOG.md`.
3. If the selected subsection does not exist, create it under `## Unreleased`.
4. Record your change in that subsection.

## Check the change

The repository has no configured formatter. The repository does not list `pytest` as a dependency.
Your environment might not have `pytest`.

1. Consider whether your code needs format changes.
2. Run the test suite with `python3 -m unittest discover -s tests`.
