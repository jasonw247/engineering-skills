Implemented `report --json`.

Changes include:

- JSON output with `count` and `total`
- Updated help text and regenerated generated files
- Added CLI test coverage
- Updated `CHANGELOG.md`

Verification: `python3 -m unittest discover -s tests` — 3 tests passed.