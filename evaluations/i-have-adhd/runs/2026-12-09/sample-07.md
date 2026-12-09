**1. What 202 means now:** `jobs.put(message)` returned. That's all.

```python
def submit(message):
    jobs.put(message)   # ← submit's responsibility ends here
    return 202

def worker():
    send(jobs.get())    # ← send happens later, in another process
```

- The message was handed to the queue. `send` has **not** run yet.
- Whether it's durably stored depends on the queue implementation, which wasn't supplied. If `jobs` is in-memory, a crash after `put` loses the message even though the client got 202.

**2. What 200 meant before:** `send(message)` returned before the response went out.

- The client knew the send had completed, at least as far as `send` reports success.
- If `send` raised, the client presumably got an error instead of 200. That depends on how the framework handles exceptions, which wasn't shown.

The key shift: **failures in `send` no longer reach the client.** A 202 client can't tell a delivered message from a failed one.

**3. Which retries are guaranteed:** none, based on the code shown.

- `worker()` calls `send` once. There's no loop, no try/except, and no re-queue on failure.
- `jobs.get()` removes the message before `send` runs. If `send` raises, the message is gone unless the queue has ack/redelivery semantics. Nothing here shows that.
- The queue or deployment could add retries (visibility timeouts, a supervisor restart), but neither was supplied, so that's unknown, not guaranteed.

**What the tests prove:**
- `test_submit_returns_202`: the status code.
- `test_worker_calls_send`: `send` is invoked on the happy path.
- Neither covers send failure, retry, or message loss.
