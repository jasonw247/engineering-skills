"""Synthetic order cancellation. A paid order has status 'paid'."""


def cancel_order(order, ledger):
    return dict(order, status="cancelled")
