**What changed**

`submit()` no longer delivers the message itself. It used to call `send(message)` and return `200` after `send` finished. Now it puts the message on a `jobs` queue and returns `202 Accepted` right away. A separate `worker()` takes a message off the queue and calls `send`.

What this means for behavior:
- **The response no longer confirms delivery.** A `202` only means the message was queued. Callers that treated `200` as "sent" will now get success responses for messages that may later fail or never go out.
- **Delivery depends on a running worker.** If no worker process is running, messages pile up in the queue and nothing is sent.
- **As written, `worker()` handles only one message.** It calls `jobs.get()` once and returns. Unless the caller wraps it in a loop, only the first message is sent.
- **Errors in `send` no longer reach the caller.** Nothing here retries, logs, or records failures.
- **Durability depends on the queue, and no queue implementation was provided.** If `jobs` is an in-memory `queue.Queue`, it only works when `submit` and `worker` run in the same process, and anything queued is lost on restart. `worker.py` and `client.py` running as separate processes suggests a shared or external queue, but I can't confirm that from what was shown.

**What passed**

- `test_submit_returns_202`: `submit` returns `202`.
- `test_worker_calls_send`: `worker` calls `send`.

Neither test runs a message through the whole path from `submit` to the queue to the worker to `send`. Neither covers multiple messages, `send` failures, or a missing worker. I don't have deployment configuration either, so I can't tell whether a worker runs in production.

**To try it locally**

```sh
# terminal 1
MAILBOX=test python worker.py

# terminal 2
python client.py
```

**Suggested follow-ups:** have `worker` loop over the queue, add an end-to-end test that delivers more than one message, decide how failed sends are handled (retry, dead-letter, or logging), and check that callers are fine with `202` meaning "accepted" rather than "delivered."
