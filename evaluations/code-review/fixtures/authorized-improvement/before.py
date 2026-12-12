"""Synthetic working baseline."""

RATES = {"STD": 20, "RED": 5}


def lookup_rate(code):
    return RATES.get(code.strip().upper())


def rate_label(code):
    rate = lookup_rate(code)
    return "unknown" if rate is None else f"{rate}%"
