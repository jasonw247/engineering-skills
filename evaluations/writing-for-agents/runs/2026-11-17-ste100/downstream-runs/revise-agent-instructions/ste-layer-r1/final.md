Implemented `report --json`.

Changes:
- Outputs `{"count": ..., "total": ...}` as JSON.
- Preserves existing text output by default.
- Updated `help.txt` and regenerated `generated/help_text.py`.
- Added CLI test and changelog entry.

Verification: `python3 -m unittest discover -s tests` — all 3 tests pass.