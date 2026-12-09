**What changed:** `submit()` no longer sends. It enqueues and returns `202` right away. A separate `worker()` does the send later.

**Where responsibility moves:**

```
Before:  submit → send(message) → return 200      (caller waits for send)
After:   submit → jobs.put(message) → return 202  (caller waits only for put)
         worker → jobs.get() → send(message)       (runs separately)
```

- **What `202` tells you now:** the message was handed to `jobs.put`. It does not mean the message was sent.
- **What `200` used to tell you:** `send` had returned.
- **Failures move too.** An error in `send` now surfaces in the worker. The caller no longer sees it.
- **Unknown:** no queue implementation was supplied. So it's unverified whether queued messages survive a restart, whether `put` can block or fail, and whether send order matches submit order.
- **As shown, `worker()` handles one message and then returns.** Nothing supplied loops it.

**What passed:**
- `test_submit_returns_202`: checks the new status code.
- `test_worker_calls_send`: checks that the worker calls `send`.

Neither test, as named, covers the full path from `submit` through the queue to `send`.

**To run it locally:**
1. Terminal 1: `MAILBOX=test python worker.py`
2. Terminal 2: `python client.py`
