# Lifecycle and concurrency diagnostics

Read the rows matching the symptom under investigation.

| Symptom | Path to trace | Deterministic check |
| --- | --- | --- |
| Memory grows with input despite a semaphore | Source iterator, `create_task` fan-out, queue `maxsize`, ordered-result buffer, return-list contract | Hold workers at an `asyncio.Event` barrier and assert the source iterator and live task count stop advancing at the configured bound. |
| Concurrent requests stall each other | Synchronous SDK/disk calls in `async def`, GIL-bound CPU work, contended locks, exhausted connection pools | Use a synchronous fake that signals entry on an `asyncio.Event` (`loop.call_soon_threadsafe(entered.set)`), then waits on a `threading.Event` with a timeout and records whether the wait succeeded. A heartbeat coroutine awaits `entered.wait()` and sets the second event; routed through `to_thread` it would queue behind the fake in a one-worker executor. Assert the fake's wait succeeded. When the loop is blocked the heartbeat cannot run, the wait times out, and the fake still returns, where an asyncio timeout could not fire; an awaitable fake would hide the defect. |
| Work or sockets survive cancellation | Unowned `create_task`, swallowed `CancelledError`, orphan `to_thread` calls, unclosed async generators | Cancel a task suspended at a barrier; assert owned child tasks exit and streams/clients close once. |
| Blocking calls or their queue exceed the limit after cancellations | Permit released by the cancelled awaiter while its thread still runs or its item still sits in the executor queue | With one executor worker and two permits, hold a synchronous fake on a `threading.Event`. Cancel one awaiter after the fake signals entry and another while its item is still queued, then start more replacements than the limit. Before releasing the fake, assert that the cumulative count of submissions to the executor is at most the limit (unfinished futures undercount: cancelled items still sit in the queue), and separately that the fake's peak concurrency stays within it; release and assert a later call completes. |
| Partial startup leaks open clients | Lifespan setup order vs teardown coverage (`AsyncExitStack` vs closes after `yield`) | Force resource #2's initializer to raise and assert resource #1 closes exactly once. |
| Duplicate writes after a timeout | Operation idempotency key, remote reconciliation, whole-workflow vs single-step retry | Simulate remote commit followed by a lost response; verify retry reconciles or deduplicates without a second side effect. |
| Client disconnect leaks upstream streams | Streaming response generator `aclose()`, request scope vs shared `AsyncClient` lifetime | Abort iteration partway through a response stream and verify the upstream stream closes while the shared client pool stays open. |

## Diagnostic notes

- **Localize a suspected stall.** With Ruff, try [ASYNC210](https://docs.astral.sh/ruff/rules/blocking-http-call-in-async-function/) for blocking HTTP, [ASYNC251](https://docs.astral.sh/ruff/rules/blocking-sleep-in-async-function/) for sleep, [ASYNC230](https://docs.astral.sh/ruff/rules/ASYNC230/) for blocking `open()` and [ASYNC240](https://docs.astral.sh/ruff/rules/ASYNC240/) for blocking path operations. A synchronous wrapper can hide the operation. Run the heartbeat check above even when lint passes.
- **Check task ownership.** [RUF006](https://docs.astral.sh/ruff/rules/asyncio-dangling-task/) catches discarded task references. A TaskGroup already owns its children. Awaiting a consumer inline before its producer fills the queue can deadlock. Test shutdown and error propagation.
- **Deterministic concurrency tests:** Use `asyncio.Event`, `asyncio.Barrier`, fake transports, and peak in-flight counters instead of `asyncio.sleep` races. Use timeouts only as a fail-safe against hung tests.
- **`TaskGroup` failure semantics:** `asyncio.TaskGroup` cancels the remaining children when a child raises anything other than `CancelledError`, then raises `ExceptionGroup`, or `BaseExceptionGroup` when a member is not an `Exception`; `KeyboardInterrupt` and `SystemExit` are re-raised bare. A child that ends cancelled on its own does not fail the group: the block waits for the siblings and exits normally with that result missing, so when every result is required, check `task.cancelled()` on each child after the block. A sibling that depends on the cancelled child never finishes, and the block hangs: a producer blocked in `queue.put()` once the last worker is gone, or a worker blocked in `queue.get()` once the producer is gone. Do not let a pipeline task end cancelled unless it was cancelled: where it awaits something that can be cancelled independently (a shared future, a source that raises `CancelledError`), catch `CancelledError`, re-raise it when `asyncio.current_task().cancelling()` is nonzero, and otherwise raise an ordinary exception, so the group cancels the siblings once and reports the failure. Keep the group's cancellation when partial results are invalid; catch expected per-item exceptions inside the worker when siblings must finish independently.
- **Thread admission under cancellation:** Python cannot kill a running thread, a cancelled queued item stays in the executor queue with its arguments until a worker reaches it, and `asyncio.to_thread` gives no hook for either. The recipe below covers one thing: awaiters cancelled while a service-owned executor keeps working. Charge the permit until the submitted future completes; its done callback also fires when the executor discards the item (a failed worker initializer, `shutdown(cancel_futures=True)`), where a `finally` inside the worker function never runs:

  ```python
  async def call_blocking(fn, *args):
      loop = asyncio.get_running_loop()
      await permits.acquire()
      abandoned = threading.Event()

      def run():
          return None if abandoned.is_set() else fn(*args)

      # copy_context keeps ContextVars (tenant, trace) visible, as to_thread does
      cf = executor.submit(contextvars.copy_context().run, run)
      cf.add_done_callback(lambda _: loop.call_soon_threadsafe(permits.release))
      fut = asyncio.wrap_future(cf)
      try:
          return await asyncio.shield(fut)
      except asyncio.CancelledError:
          abandoned.set()  # the worker may already be past the check
          fut.add_done_callback(report_late_failure)  # no awaiter is left to read it
          raise
  ```

  `report_late_failure(fut)` returns if `fut.cancelled()` and otherwise reads `fut.exception()` and records a failure under the service's policy for abandoned calls; left unread, it reaches the loop only as `Future exception was never retrieved`. Bound the blocking call itself with client or socket timeouts. After cancellation, treat the call as possibly executed: do not claim that task cancellation stopped a queued call or aborted a dispatched remote write.

  Two failures fall outside the recipe, and each ends admission rather than recovering from it. If `submit` raises, the permit stays charged and the call's outcome is unknown: `ThreadPoolExecutor` queues the item before it starts a thread, so the item can still run. Stop admitting to that executor and report the call as possibly executed. At shutdown, stop admission and close the client only after every accepted call has returned, or an abandoned worker resumes against a closed client. For an executor only this service uses, whose workers never wait on the event loop, call `executor.shutdown(wait=True)` synchronously before closing the client (on an exit stack, `stack.callback(executor.shutdown)` registered after the client): it blocks the loop until the last call returns, and cancelling teardown cannot cut it short. Outside that case this recipe gives no drain: a synchronous join deadlocks a worker that waits on the loop, and shutting down the loop's default executor disables `asyncio.to_thread` for every component.
- **Readiness vs liveness:** Keep downstream dependency failures out of liveness probes so transient outages stop traffic via readiness or admission policies (bounded wait, fast reject, or durable queue handoff) instead of triggering container restart loops.
