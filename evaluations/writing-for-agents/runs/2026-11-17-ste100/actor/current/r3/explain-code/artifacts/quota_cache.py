"""Per-tenant quota limits with an in-process cache (synthetic fixture)."""

import threading
import time

DEFAULT_LIMIT = 100
TTL_SECONDS = 300


class Timeout(Exception):
    pass


class QuotaCache:
    def __init__(self, backend, clock=time.monotonic):
        self._backend = backend
        self._clock = clock
        self._entries = {}
        self._lock = threading.Lock()

    def limit_for(self, tenant_id):
        entry = self._entries.get(tenant_id)
        if entry is not None:
            return entry["limit"]
        try:
            limit = self._backend.fetch_limit(tenant_id)
        except Timeout:
            return DEFAULT_LIMIT
        if limit is not None:
            with self._lock:
                self._entries[tenant_id.lower()] = {
                    "limit": limit,
                    "expires_at": self._clock() + TTL_SECONDS,
                }
        return limit if limit is not None else DEFAULT_LIMIT

    def refresh(self, tenant_id):
        ok = False
        while not ok:
            try:
                limit = self._backend.fetch_limit(tenant_id)
                ok = True
            except Timeout:
                time.sleep(1)
        with self._lock:
            self._entries[tenant_id.lower()] = {
                "limit": limit,
                "expires_at": self._clock() + TTL_SECONDS,
            }
        return limit
