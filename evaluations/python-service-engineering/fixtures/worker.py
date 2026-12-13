import asyncio
from collections.abc import Callable


def fetch(read: Callable[[], bytes]) -> bytes:
    return read()


async def run(read: Callable[[], bytes]) -> bytes:
    queue: asyncio.Queue[Callable[[], bytes]] = asyncio.Queue()

    async def consume() -> bytes:
        return fetch(await queue.get())

    async with asyncio.TaskGroup() as group:
        worker = group.create_task(consume())
        await queue.put(read)
    return worker.result()
