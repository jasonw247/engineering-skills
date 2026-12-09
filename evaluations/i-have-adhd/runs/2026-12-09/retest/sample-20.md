**The caller no longer waits for delivery.** A `202` now means "accepted into `jobs`," not "sent."

**Before:** the caller waited for `send`.

```
client → submit → send(message) → return 200
         └──── caller waits for all of this ────┘
```

**After:** the caller waits only for `put`.

```
client → submit → jobs.put(message) → return 202
                         ┊ (later, separately)
                  worker → jobs.get() → send(message)
```

`submit`'s responsibility ends at `jobs.put`. Delivery is now the worker's job.

**What follows from this:**

- **Send failures don't reach the caller.** Previously an exception in `send` could surface to the client. Now it happens in the worker, after the 202 is already returned. No status, retry, or error path is shown.
- **Delivery can lag or never happen.** If no worker is running, or the worker crashes, messages sit in `jobs` (or are lost). The client still got a 202.
- **Durability depends on `jobs`, which wasn't supplied.**
  - In-memory queue: messages are lost on restart.
  - Separate process: `submit` and `worker` must share the same queue. If `jobs` is a plain in-process object, `python worker.py` would see a *different* queue than the server. This is unknown here.
- **Ordering:** the shown `worker` handles one message per call, so it's not a loop. If it's run once, only one message is sent. With multiple workers, sends can finish in either order.
- **Latency:** `submit` gets faster because it no longer includes `send` time.

**What the passing tests do and don't show:**

| Test | Establishes | Doesn't establish |
|---|---|---|
| `test_submit_returns_202` | `submit` returns 202 | the message was enqueued to the queue the worker reads |
| `test_worker_calls_send` | worker calls `send` on a dequeued item | end-to-end delivery, failure handling, looping |

The end-to-end path (`client → queue → worker → send`) is untested.

**To exercise it locally:**

1. Terminal 1: `MAILBOX=test python worker.py`
2. Terminal 2: `python client.py`
3. Check that the message arrives in the `test` mailbox. If it doesn't, the first suspect is the two processes not sharing `jobs`.
