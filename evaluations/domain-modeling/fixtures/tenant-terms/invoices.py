"""Synthetic fixture for domain-modeling evaluation: billing code."""

from dataclasses import dataclass


@dataclass
class Workspace:
    name: str
    plan: str
    seats: int


@dataclass
class Account:
    id: str
    billing_email: str
    workspaces: list


def issue_invoice(account: Account) -> dict:
    """One invoice per account per month, covering every workspace the account holds."""
    return {
        "account_id": account.id,
        "to": account.billing_email,
        "seats": sum(workspace.seats for workspace in account.workspaces),
    }
