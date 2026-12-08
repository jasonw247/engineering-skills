"""Synthetic fixture: caller outside the change."""

from rates import lookup_rate

DEFAULT_RATE = 20


def invoice_total(net_cents, code):
    rate = lookup_rate(code)
    if rate is None:
        rate = DEFAULT_RATE
    return net_cents + net_cents * rate // 100
