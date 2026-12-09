**202 now:** `jobs.put(message)` returned. That's all.

```text
request: jobs.put → return 202
worker:  jobs.get → send
```

- The caller waits only for the enqueue, not for `send`.
- When the client sees 202, `send` might be:
  - already finished
  - still running
  - never started (worker down, crash, queue lost)
- Delivery success or failure isn't reported to the caller anymore.

**200 before:** `send(message)` returned before the response.

```text
request: send → return 200
```

- 200 meant `send` completed without raising, assuming an exception didn't map to 200 somewhere unshown.
- What "completed" means (delivered, or just accepted by a mail server) depends on `send`'s contract, which wasn't supplied.

**Guaranteed retries: none.**

- `worker()` calls `send(jobs.get())` once, with no retry loop.
- If `send` raises, the message has already been taken off the queue. Whether it's lost or redelivered depends on the queue implementation, which wasn't supplied.
- Persistence, at-least-once vs at-most-once, and redelivery stay **unknown** until the `jobs` contract is known.

**What the passing tests show:**
- `test_submit_returns_202`: submit returns 202.
- `test_worker_calls_send`: worker calls send.
- Neither shows end-to-end delivery or failure handling.
