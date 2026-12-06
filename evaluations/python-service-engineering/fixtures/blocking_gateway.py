"""Synthetic fixture: async wrapper over a blocking client with an admission limit."""

import asyncio


class Gateway:
    def __init__(self, client, limit=2):
        self._client = client
        self._slots = asyncio.Semaphore(limit)

    async def lookup(self, key):
        async with self._slots:
            return await asyncio.to_thread(self._client.lookup, key)
