"""Synthetic fixture for domain-modeling evaluation: the billing context."""

from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class BillingPeriod:
    """The calendar month of usage that one invoice charges for.

    A period closes when its invoice is issued and is never reopened.
    """

    first_day: date
    last_day: date


def cutoff(period: BillingPeriod) -> date:
    """Last day whose usage is charged on this period's invoice."""
    return period.last_day
