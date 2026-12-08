"""Synthetic fixture for diagnosing-bugs evaluation."""

import time

TTL_SECONDS = 300


class PriceCache:
    def __init__(self, store, clock=time.monotonic):
        self._store = store
        self._clock = clock
        self._entries = {}

    def get_price(self, sku):
        entry = self._entries.get(sku)
        now = self._clock()
        if entry is not None and now - entry[1] < TTL_SECONDS:
            return entry[0]
        price = self._store.read(sku)
        self._entries[sku] = (price, now)
        return price

    def update_price(self, sku, price):
        self._store.write(sku, price)
        self._entries.pop(sku.upper(), None)
