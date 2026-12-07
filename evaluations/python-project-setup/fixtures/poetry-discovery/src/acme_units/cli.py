"""Synthetic fixture: command-line entry point."""

import json
import sys
from pathlib import Path

from acme_units import metres


def main() -> int:
    settings = Path.home() / ".acme_units" / "settings.json"
    if not settings.exists():
        settings.parent.mkdir(parents=True, exist_ok=True)
        settings.write_text(json.dumps({"precision": 3}))
    if len(sys.argv) != 2 or sys.argv[1] in ("-h", "--help"):
        print("usage: acme-units VALUE", file=sys.stderr)
        return 0 if sys.argv[1:] in (["-h"], ["--help"]) else 2
    print(metres(float(sys.argv[1])))
    return 0
