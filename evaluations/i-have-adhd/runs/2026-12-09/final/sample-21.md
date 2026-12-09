**What now works:** `submit()` hands the message off and returns `202` without waiting for delivery. Both tests passed.

## What changed

Before, the caller waited for `send`:

```text
request: send(message) → return 200
```

Now the caller waits only for the enqueue:

```text
request: jobs.put(message) → return 202
worker:  jobs.get()        → send(message)
```

**What `202` tells the caller now:** only that `jobs.put` returned. Delivery is not confirmed. `send` may have already finished, may still be running, or may never run.

**Still unknown, because no queue implementation or deploy config was supplied:**
- Whether `jobs` persists messages across a restart.
- Retry behavior if `send` raises. As written, `worker()` has no error handling.
- Delivery guarantees (at-most-once, at-least-once).
- Whether `worker()` loops. As shown, it processes one message and returns.

## What passed

- `test_submit_returns_202` ✅
- `test_worker_calls_send` ✅

These cover each side on its own. Neither test shows a message going from `submit` all the way through to `send`.

## To run it locally

1. In terminal 1:
   ```sh
   MAILBOX=test python worker.py
   ```
2. In terminal 2:
   ```sh
   python client.py
   ```
