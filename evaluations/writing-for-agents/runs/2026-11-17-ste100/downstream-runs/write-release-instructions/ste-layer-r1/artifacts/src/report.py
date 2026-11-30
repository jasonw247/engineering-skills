"""Synthetic application module; releases do not change it."""


def total(rows):
    return sum(row["amount"] for row in rows if not row.get("refund"))
