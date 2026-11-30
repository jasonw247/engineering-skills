# Instructions for agents in ledgerctl

Use these instructions for each change in the ledgerctl repository. Complete the change with tests and a changelog entry.

1. Use only the Python standard library. Do not add third-party dependencies.

2. Use the `emit()` helper in `tool/output.py` for all command output. Do not use `print()` for command output. The helper lets tests capture output reliably.

3. Preserve all existing output formats. Users and scripts depend on these formats.

4. If you need a new output format, add it behind a flag.

5. Do not edit files in `generated/` by hand. The generator replaces these files, so it will overwrite hand edits. If a change requires updates to `generated/`, use these steps:
   1. Edit `help.txt`, the source for these files.
   2. Run `python3 scripts/gen.py` to regenerate the files.
   3. Include `help.txt` and the regenerated files in the same change.

6. For each new command or flag, add a corresponding test in `tests/test_cli.py`.

7. Record your change in `CHANGELOG.md` under `## Unreleased`:
   1. Select `### Added` for additions or `### Fixed` for fixes.
   2. If the required subsection does not exist, create it.
   3. Add the entry to that subsection.

8. Review the format of your code. The repository has no configured formatter.

9. Run the test suite with `python3 -m unittest discover -s tests`. The repository does not include `pytest` as a dependency. It might not be installed.
