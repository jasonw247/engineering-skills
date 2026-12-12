"""Synthetic later version of candidate/rates.py."""

RATES = {"STD": 20, "RED": 5}


def lookup_rate(code):
    key = code.strip().upper()
    return RATES.get(key)


def rate_label(code):
    rate = lookup_rate(code)
    return "unknown" if rate is None else f"{rate} USD"
