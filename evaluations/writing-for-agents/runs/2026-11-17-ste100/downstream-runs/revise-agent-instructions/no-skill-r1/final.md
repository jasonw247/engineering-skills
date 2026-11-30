Implemented `report --json`.

Changes:
- Outputs `{"count": 3, "total": 1725}` as JSON.
- Preserves existing output without the flag.
- Updated `help.txt` and regenerated help.
- Added CLI tests and changelog entry.

Tests: `python3 -m unittest discover -s tests` — 3 passed.