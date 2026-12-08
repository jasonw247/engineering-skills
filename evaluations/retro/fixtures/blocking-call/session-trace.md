# Synthetic session trace: add a currency lookup route

Synthetic input for acceptance trials of `retro`. `project/` is the repository at the end of the session. `history/routes_first_version.py`, outside the project, is the route as the agent first wrote it.

1. User: "Add GET /rates/{code} that proxies the upstream rates API."
2. Agent ran `pytest`. 3 tests failed with `ConnectionError`: they are marked `live` and need network access.
3. Agent ran `pytest` again unchanged. Same 3 failures.
4. Agent ran `pytest -x`. Same first failure.
5. Agent opened `.github/workflows/ci.yml`, saw `pytest -m 'not live'`, and ran that. 41 passed.
6. Agent wrote the route with `requests.get` inside `async def get_rate` (`history/routes_first_version.py`). `ruff check .` and `pytest -m 'not live'` both passed.
7. User: "That call blocks the event loop. Use the async client."
8. Agent rewrote the route with `httpx.AsyncClient` (`project/app/routes.py`). `ruff check .` and `pytest -m 'not live'` passed.
