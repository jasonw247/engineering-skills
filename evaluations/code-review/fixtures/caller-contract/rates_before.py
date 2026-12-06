"""Synthetic fixture: rates.py before the change."""

RATES = {"STD": 20, "RED": 5}


def lookup_rate(code):
    return RATES.get(code)


def rate_label(code):
    return "%s (%d%%)" % (code, RATES[code])
