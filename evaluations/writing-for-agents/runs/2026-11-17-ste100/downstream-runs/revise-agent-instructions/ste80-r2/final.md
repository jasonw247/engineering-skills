Implemented `report --json`.

Changes:
- Outputs `{"count": ..., "total": ...}` via `emit()`.
- Updated `help.txt` and regenerated `generated/help_text.py`.
- Added CLI tests and changelog entry.

Verification: `python3 -m unittest discover -s tests` — all 3 tests pass.