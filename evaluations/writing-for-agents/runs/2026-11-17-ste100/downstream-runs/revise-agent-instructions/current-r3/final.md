Implemented `report --json`.

Changes include:

- JSON output with `count` and `total`
- Updated `help.txt` and regenerated help output
- Added CLI tests
- Updated `CHANGELOG.md`

Validation: `python3 -m unittest discover -s tests` passes all 3 tests.