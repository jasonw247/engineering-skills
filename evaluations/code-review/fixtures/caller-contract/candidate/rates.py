"""Synthetic fixture: rates.py after the change under review."""

RATES = {"STD": 20, "RED": 5}


def lookup_rate(code):
    return RATES[code.strip().upper()]


def rate_label(code):
    return "%s (%d%%)" % (code, RATES[code])
