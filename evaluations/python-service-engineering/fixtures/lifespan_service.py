"""Synthetic fixture: shared clients opened at startup with no unwind on partial failure."""

from contextlib import asynccontextmanager

EVENTS = []


class FakeHttpClient:
    async def open(self):
        EVENTS.append("http.open")

    async def aclose(self):
        EVENTS.append("http.close")

    async def get(self, path):
        return f"GET {path}"


class FakeDatabase:
    def __init__(self, fail=False):
        self._fail = fail

    async def connect(self):
        if self._fail:
            raise ConnectionError("database unavailable")
        EVENTS.append("db.open")

    async def disconnect(self):
        EVENTS.append("db.close")


class App:
    http = None
    db = None


@asynccontextmanager
async def lifespan(app, *, db_fails=False):
    app.http = FakeHttpClient()
    await app.http.open()
    app.db = FakeDatabase(fail=db_fails)
    await app.db.connect()
    yield
    await app.db.disconnect()
    await app.http.aclose()


async def handle(app, path):
    client = FakeHttpClient()
    await client.open()
    return await client.get(path)
