Implemented `report --json`.

Changes:
- Outputs `{"count": 3, "total": 1725}`.
- Preserves existing default output.
- Updated `help.txt` and regenerated help.
- Added CLI test and changelog entry.

Verification: `python3 -m unittest discover -s tests` — 3 tests passed.