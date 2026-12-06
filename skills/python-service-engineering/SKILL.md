---
name: python-service-engineering
description: Implement or diagnose Python service resource lifetimes, asynchronous execution, concurrency, backpressure, cancellation, and validation boundaries. Use for leaked clients or streams, event-loop stalls, unbounded task or queue growth, work that survives cancellation, duplicate writes after a timeout or retry, or untrusted input reaching domain code; not for ordinary pure-Python edits or project packaging setup.
---

# Python service engineering

Start from the requested behavior or reported failure. Inspect the Python version, web or worker framework, async backend, and existing tests before changing structure. The examples are asyncio; under Trio or AnyIO use that backend's equivalents, because `asyncio.TaskGroup` and `asyncio.to_thread` need a running asyncio loop. Preserve public signatures and schemas unless asked to change them, and keep assessments read-only unless fixes are requested.

## Ownership and execution model

When lifetime, execution, or cancellation bears on the request, trace the affected path from admission to output and identify what opens and closes each client, pool, stream, and background task on it, separating per-request from application or durable-job lifetimes. A validation-only request goes straight to the input boundary.

Acquire shared clients and pools inside the framework lifespan through one `contextlib.AsyncExitStack`: `client = await stack.enter_async_context(...)`, or directly after a plain constructor `stack.push_async_callback(pool.aclose)` for an awaitable close and `stack.callback(pool.close)` for a synchronous one. Each cleanup is then registered before the next acquisition starts; closes written after the lifespan's `yield` never run when a later acquisition raises before it. Keep per-request identity and database sessions out of module-level mutable state, and avoid opening network clients at import time.

`await` native async I/O, run unavoidable blocking I/O in threads (`asyncio.to_thread`), and isolate heavy CPU work in separate processes or native code that releases the GIL; `async def` does not make a synchronous driver cooperative. An executor's worker count bounds running calls only; further submissions queue without limit. Acquire an admission permit before submitting and release it when the worker finishes or skips the item, not when its awaiter returns. Cancelling the awaiter does not stop a started call, may lose the race to stop a queued one, and leaves any remote write with an unknown outcome.

## Backpressure, cancellation, and retries

Bound active calls, pending input, and buffered output separately. An `asyncio.Semaphore` acquired inside spawned tasks caps active calls while `create_task` or `gather` still materializes unbounded tasks and arguments; apply backpressure at admission with a bounded `asyncio.Queue(maxsize=...)` and fixed workers, or acquire capacity before advancing the upstream producer. When output must keep input order, charge each admitted item to the window until it is emitted in order, not until its worker finishes; otherwise completed results pile up behind one slow early item. A result list the caller requires may still grow with the input.

Tie child tasks to an owner, `asyncio.TaskGroup` on Python 3.11+. Where a group cannot be used, the owner must retrieve each child's result or exception, apply the request's failure policy, and cancel and await outstanding children on exit; a set with `task.add_done_callback(tasks.discard)` keeps tasks alive but loses their failures. Stop owned work on error or client disconnect unless handing off to a separately owned durable job. Reconcile or deduplicate an uncertain write outcome before retrying so a timeout does not duplicate the mutation.

Consult [lifecycle and concurrency diagnostics](references/lifecycle-and-concurrency.md) for memory growth, stalls, leaked streams, partial startup, missing child results, thread admission, or retry investigations.

## Boundary validation

Validate HTTP payloads, queue messages, tool arguments, and untrusted persisted records at the boundary with the project's runtime schema library (such as Pydantic, `msgspec`, or `cattrs`). Inside trusted domain code, use ordinary dataclasses, classes, or functions without re-parsing transport models or adding `Protocol` and factory layers for a single implementation.

## Asyncio and service pitfalls

- The event loop holds only weak references to tasks returned by `asyncio.create_task()`; an unreferenced fire-and-forget task can be garbage-collected mid-`await`.
- `asyncio.CancelledError` inherits from `BaseException` rather than `Exception`. Catching `BaseException` or `CancelledError` without re-raising after cleanup breaks `asyncio.timeout()`, `TaskGroup`, and server shutdown.
- `TypedDict`, `dataclass`, `Annotated`, and `typing.cast` are erased or unchecked at runtime and do not validate untrusted inputs.

## Verification

Test the affected paths with deterministic barriers, fakes, and resource counters rather than `sleep` delays; the reference table gives a check per symptom. Report the checks run and any unverified operational limits.

See [sources](references/sources.md) for provenance, scope notes, and standard-library references.
