Implemented `report --json`.

Changes:
- Outputs `{"count": 3, "total": 1725}` JSON.
- Preserves existing output without the flag.
- Updated help text and regenerated help module.
- Added CLI tests and changelog entry.

Validation: `python3 -m unittest discover -s tests` — all 3 tests pass.