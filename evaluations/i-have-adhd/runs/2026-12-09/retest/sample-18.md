**1. What 202 means now:** `jobs.put(message)` returned. That's all.

```python
def submit(message):
    jobs.put(message)   # caller waits only for this
    return 202          # send() has not necessarily run yet
```

- `send()` happens later, in `worker()`, on a different path. The caller never waits for it.
- Whether the message survives a crash after `put` depends on the queue (in-memory vs durable). No queue implementation was supplied, so that's **unknown**.

**2. What 200 meant before:** `send(message)` returned without raising before the response went out.

- The caller waited for the whole send.
- It meant whatever `send`'s contract promises (e.g., handed to a mail server), not necessarily delivered.
- A send exception would have surfaced to the caller instead of a 200 (assuming no other handler swallowed it).

**3. Which retries are guaranteed:** None, from the code shown.

```python
def worker():
    send(jobs.get())    # if send raises, the message is already removed from the queue
```

- If `send` fails, nothing re-enqueues the message. No ack/nack is shown.
- `worker()` processes one message; nothing shown loops or restarts it.
- The client got 202 already, so it has no signal to retry.
- Any retry would have to come from the queue library or the deployment, and neither was supplied.

**What the passing tests show:** `submit` returns 202 and `worker` calls `send`. Neither covers send failure, retries, or durability.
