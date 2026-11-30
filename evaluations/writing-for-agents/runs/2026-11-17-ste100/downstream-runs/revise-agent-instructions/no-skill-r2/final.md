Implemented `report --json`.

Changes:
- Outputs `{"count": 3, "total": 1725}` via `emit()`.
- Updated `help.txt` and regenerated help output.
- Added CLI tests and changelog entry.

Tests: `python3 -m unittest discover -s tests` — all 3 passed.