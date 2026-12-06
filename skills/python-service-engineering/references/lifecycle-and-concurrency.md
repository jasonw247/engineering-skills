# Lifecycle and concurrency diagnostics

Read the rows matching the symptom under investigation.

| Symptom | Path to trace | Deterministic check |
| --- | --- | --- |
| Memory grows with input despite a semaphore | Source iterator, `create_task` fan-out, queue `maxsize`, ordered-result buffer, return-list contract | Hold workers at an `asyncio.Event` barrier and assert the source iterator and live task count stop advancing at the configured bound. |
| Concurrent requests stall each other | Synchronous SDK/disk calls in `async def`, GIL-bound CPU work, contended locks, exhausted connection pools | Use a synchronous fake that sets a `threading.Event` on entry, then waits on a second one with a timeout and records whether the wait succeeded. A heartbeat coroutine waits for the entry event (`await asyncio.to_thread(entered.wait)`) and sets the second. Assert the fake's wait succeeded. When the loop is blocked the heartbeat cannot run, the wait times out, and the fake still returns, where an asyncio timeout could not fire; an awaitable fake would hide the defect. |
| Work or sockets survive cancellation | Unowned `create_task`, swallowed `CancelledError`, orphan `to_thread` calls, unclosed async generators | Cancel a task suspended at a barrier; assert owned child tasks exit and streams/clients close once. |
| Blocking calls or their queue exceed the limit after cancellations | Permit released by the cancelled awaiter while its thread still runs or its item still sits in the executor queue | Hold a synchronous fake on a `threading.Event`, cancel the awaiters after the fake signals entry, start more replacements than the limit, and before releasing the fake assert that calls running plus items submitted to the executor stay at the limit; release and assert a later call completes. |
| Partial startup leaks open clients | Lifespan setup order vs teardown coverage (`AsyncExitStack` vs closes after `yield`) | Force resource #2's initializer to raise and assert resource #1 closes exactly once. |
| Duplicate writes after a timeout | Operation idempotency key, remote reconciliation, whole-workflow vs single-step retry | Simulate remote commit followed by a lost response; verify retry reconciles or deduplicates without a second side effect. |
| Client disconnect leaks upstream streams | Streaming response generator `aclose()`, request scope vs shared `AsyncClient` lifetime | Abort iteration partway through a response stream and verify the upstream stream closes while the shared client pool stays open. |

## Diagnostic notes

- **Deterministic concurrency tests:** Use `asyncio.Event`, `asyncio.Barrier`, fake transports, and peak in-flight counters instead of `asyncio.sleep` races. Use timeouts only as a fail-safe against hung tests.
- **`TaskGroup` failure semantics:** `asyncio.TaskGroup` cancels the remaining children when a child raises anything other than `CancelledError`, then raises `ExceptionGroup`, or `BaseExceptionGroup` when a member is not an `Exception`; `KeyboardInterrupt` and `SystemExit` are re-raised bare. A child that ends cancelled on its own does not fail the group: siblings finish and the block exits normally with that result missing, so when every result is required, check `task.cancelled()` on each child after the block. Keep the group's cancellation when partial results are invalid; catch expected per-item exceptions inside the worker when siblings must finish independently.
- **Thread admission under cancellation:** Python cannot kill a running thread, a cancelled queued item stays in the executor queue with its arguments until a worker reaches it, and `asyncio.to_thread` gives no hook for either. Charge the permit until the worker finishes or skips the item:

  ```python
  async def call_blocking(fn, *args):
      loop = asyncio.get_running_loop()
      await permits.acquire()
      abandoned = threading.Event()

      def run():
          try:
              return None if abandoned.is_set() else fn(*args)
          finally:
              loop.call_soon_threadsafe(permits.release)

      try:
          # copy_context keeps ContextVars (tenant, trace) visible, as to_thread does
          cf = executor.submit(contextvars.copy_context().run, run)
      except BaseException:
          permits.release()  # no future exists to release it
          raise
      try:
          return await asyncio.shield(asyncio.wrap_future(cf))
      except asyncio.CancelledError:
          abandoned.set()  # the worker may already be past the check
          raise
  ```

  Bound the blocking call itself with client or socket timeouts. After cancellation, treat the call as possibly executed: do not claim that task cancellation stopped a queued call or aborted a dispatched remote write.
- **Readiness vs liveness:** Keep downstream dependency failures out of liveness probes so transient outages stop traffic via readiness or admission policies (bounded wait, fast reject, or durable queue handoff) instead of triggering container restart loops.
