# Source provenance

Written locally on 2026-10-12 and tightened on 2026-11-12. Revised on 2026-12-06 after independent review.

## Scope notes

- FastAPI and Pydantic are treated as optional examples alongside other Python web and validation libraries.
- Separation of active concurrency, task creation, queued input, ordered-result buffering, and return-list accumulation reflects a 2026-10-12 local refinement.
- Standard-library `asyncio` semantics (`create_task` weak references, `CancelledError` inheriting from `BaseException` since Python 3.8, `TaskGroup` and `timeout` in Python 3.11+, `AsyncExitStack` unwind) were verified against Python 3.11–3.13 documentation on 2026-11-12. Check installed framework and SDK versions directly before relying on third-party dispatch details.
- Checked by script on CPython 3.12.11 and 3.13.6 on 2026-12-06: closes after a lifespan `yield` are skipped when startup raises; a `TaskGroup` child ending in `CancelledError` leaves siblings running and the group exits normally; a non-`Exception` child failure raises `BaseExceptionGroup` and `SystemExit` is re-raised bare; a discard-only task set drops a child's exception; with one executor worker, further `to_thread` calls queue and cancelled queued calls never run; `async with semaphore` around `to_thread` exceeds its limit after awaiter cancellation; the reference's `call_blocking` pattern kept items handed to the executor at the limit across 40 cancelled replacements, skipped the cancelled queued call, kept a `ContextVar` visible in the worker, returned its permit when `submit` raised on a shut-down executor, when a worker initializer failed (`BrokenThreadPool`), and when `shutdown(cancel_futures=True)` discarded a queued item, and reported a worker exception raised after its awaiter was cancelled without a `Future exception was never retrieved` log; the heartbeat check with an `asyncio.Event` entry signal passed an offloaded handler and failed a blocking one under a one-worker default executor; `push_async_callback` with a synchronous `close` raises `TypeError` at unwind.

## Related documentation

- **Tasks, cancellation, and threads:** Python [`asyncio` Coroutines and Tasks](https://docs.python.org/3/library/asyncio-task.html) and [`asyncio` Exceptions](https://docs.python.org/3/library/asyncio-exceptions.html).
- **Queues and resource lifetimes:** Python [`asyncio` Queues](https://docs.python.org/3/library/asyncio-queue.html), [`contextlib.AsyncExitStack`](https://docs.python.org/3/library/contextlib.html#contextlib.AsyncExitStack), and framework lifespan hooks such as [FastAPI Lifespan Events](https://fastapi.tiangolo.com/advanced/events/).
- **Runtime validation:** Python [`typing`](https://docs.python.org/3/library/typing.html) and [`dataclasses`](https://docs.python.org/3/library/dataclasses.html) do not validate payloads at runtime; boundary validators include [Pydantic](https://docs.pydantic.dev/latest/), [msgspec](https://msgspec.dev/), and [cattrs](https://catt.rs/).
