# Instructions for agents in ledgerctl (synthetic)

Use this procedure for every change in the ledgerctl repository. Complete the code change, the required tests, and the changelog entry.

1. Use only the Python standard library. Do not add third-party dependencies.

2. Do not edit files in `generated/` directly. The generator overwrites direct edits. It creates these files from `help.txt`.

3. If files in `generated/` need a change, edit `help.txt`.

4. If you change `help.txt`, run `python3 scripts/gen.py` to update `generated/`.

5. If you change `help.txt`, include it and the generated files in the same change.

6. Use the `emit()` helper in `tool/output.py` for all command output. This helper lets tests capture the output reliably.

7. Do not use `print()` for command output.

8. Preserve all existing output formats. Users and scripts depend on these formats.

9. If you add a new output format, require a flag to select it.

10. For each new command or flag, add a test in `tests/test_cli.py`.

11. Review the format of your code. The repository has no configured formatter.

12. Run the tests with `python3 -m unittest discover -s tests`. The repository does not depend on pytest. It might not be installed.

13. Select `### Added` for an addition or `### Fixed` for a fix in `CHANGELOG.md` under `## Unreleased`.

14. If the selected changelog subsection does not exist under `## Unreleased`, create it there.

15. Record your change in the selected changelog subsection.
