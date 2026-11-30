Implemented `report --json`.

Changes:
- Outputs `{"count": 3, "total": 1725}` via `emit()`.
- Preserves existing output without the flag.
- Updated `help.txt` and regenerated help text.
- Added CLI test and changelog entry.

Tests: `python3 -m unittest discover -s tests` — 3 passed.