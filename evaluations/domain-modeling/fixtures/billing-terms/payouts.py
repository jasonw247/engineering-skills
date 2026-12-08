"""Synthetic fixture for domain-modeling evaluation: the payouts context."""

from dataclasses import dataclass
from datetime import date, timedelta

HOLD_DAYS = 3


@dataclass(frozen=True)
class SettlementWindow:
    """The days between capturing one payment and paying it out to the merchant.

    A dispute opened inside the window holds the payout.
    """

    captured_on: date


def cutoff(window: SettlementWindow) -> date:
    """Last day a dispute can still hold this payment's payout."""
    return window.captured_on + timedelta(days=HOLD_DAYS)
