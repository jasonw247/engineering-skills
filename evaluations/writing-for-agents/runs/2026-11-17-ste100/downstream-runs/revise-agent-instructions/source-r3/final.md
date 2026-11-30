Implemented `report --json`.

Changes:
- Outputs `{"count": 3, "total": 1725}` as JSON.
- Updated `help.txt` and regenerated `generated/help_text.py`.
- Added CLI test.
- Updated `CHANGELOG.md`.

Validation: `python3 -m unittest discover -s tests` — all 3 tests pass.