"""Synthetic fixture for diagnosing-bugs evaluation."""

import json
import logging

log = logging.getLogger("export")


def serialize(rows):
    log.debug("serialize %d rows", len(rows))
    return "\n".join(json.dumps(row, sort_keys=True) for row in rows)


def dedupe(rows):
    seen = []
    kept = []
    for row in rows:
        if row["id"] not in seen:
            seen.append(row["id"])
            kept.append(row)
    return kept


def export(rows):
    return serialize(dedupe(rows))
