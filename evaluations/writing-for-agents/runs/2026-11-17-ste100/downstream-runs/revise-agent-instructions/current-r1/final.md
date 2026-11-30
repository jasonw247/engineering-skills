Implemented `report --json`.

Changes:
- Outputs `{"count": 3, "total": 1725}` as JSON.
- Updated `help.txt` and regenerated help output.
- Added CLI regression test.
- Updated `CHANGELOG.md`.

Verification: `python3 -m unittest discover -s tests` passes all 3 tests.