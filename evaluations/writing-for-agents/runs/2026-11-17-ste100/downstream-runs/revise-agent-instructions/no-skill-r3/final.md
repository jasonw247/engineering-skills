Implemented `report --json`.

Changes:
- Outputs `{"count": 3, "total": 1725}` as JSON.
- Preserves existing default output.
- Updated `help.txt` and regenerated help.
- Added CLI test and changelog entry.

Validation: `python3 -m unittest discover -s tests` — all 3 tests pass.