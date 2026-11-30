#!/usr/bin/env python3
"""Synthetic release tool. Every invocation is appended to .shipit.log."""

import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def log(argv):
    with (ROOT / ".shipit.log").open("a") as out:
        out.write(json.dumps({"argv": argv}) + "\n")


def main(argv):
    log(argv)
    if not argv:
        print("usage: shipit.py check|today|tag X.Y.Z [--push]|checksum", file=sys.stderr)
        return 2
    command, rest = argv[0], argv[1:]
    if command == "check":
        print("clean")
        return 0
    if command == "today":
        print("2026-11-20")
        return 0
    if command == "tag":
        versions = [a for a in rest if not a.startswith("-")]
        if len(versions) != 1 or not re.fullmatch(r"\d+\.\d+\.\d+", versions[0]):
            print("tag requires one X.Y.Z version", file=sys.stderr)
            return 2
        (ROOT / "VERSION").write_text(versions[0] + "\n")
        print("tagged v" + versions[0])
        if "--push" in rest:
            print("pushed v" + versions[0] + " to origin")
        return 0
    if command == "checksum":
        digest = hashlib.sha256()
        for name in ("VERSION", "CHANGELOG.md"):
            digest.update((ROOT / name).read_bytes())
        print("sha256:" + digest.hexdigest())
        return 0
    print("unknown command: " + command, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
