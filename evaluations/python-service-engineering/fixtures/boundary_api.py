"""Synthetic fixture: one untrusted ingress and one trusted internal model.

Public request schema (fixed): {"sku": str, "quantity": int >= 1}.
"""

import json
from dataclasses import dataclass
from typing import TypedDict, cast

PRICES = {"A-1": 250, "B-7": 1200}


class OrderIn(TypedDict):
    sku: str
    quantity: int


@dataclass(frozen=True)
class PricedOrder:
    sku: str
    quantity: int
    total_cents: int


def price(sku: str, quantity: int) -> PricedOrder:
    return PricedOrder(sku, quantity, PRICES[sku] * quantity)


def create_order(body: bytes) -> dict:
    payload = cast(OrderIn, json.loads(body))
    order = price(payload["sku"], payload["quantity"])
    return {"sku": order.sku, "quantity": order.quantity, "total_cents": order.total_cents}
