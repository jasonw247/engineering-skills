"""ledgerctl command-line entry point."""

import argparse
import json
from pathlib import Path

from generated.help_text import HELP
from tool.output import emit

LEDGER = Path(__file__).resolve().parent.parent / "data" / "ledger.json"


def load_entries(path=LEDGER):
    return json.loads(Path(path).read_text())


def main(argv=None, stream=None):
    parser = argparse.ArgumentParser(prog="ledgerctl", add_help=False)
    sub = parser.add_subparsers(dest="command")
    report = sub.add_parser("report")
    report.add_argument("--json", action="store_true", help="Print the report as JSON.")
    sub.add_parser("help")
    args = parser.parse_args(argv)
    if args.command == "report":
        entries = load_entries()
        total = sum(entry["amount"] for entry in entries)
        if args.json:
            emit(json.dumps({"count": len(entries), "total": total}), stream)
            return 0
        emit("entries: %d" % len(entries), stream)
        emit("total: %d" % total, stream)
        return 0
    emit(HELP.rstrip("\n"), stream)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
