**What changed:** `submit()` no longer confirms delivery. It only confirms that the message was queued.

```
Before:  client ──submit──▶ send() ──▶ 200   (200 = delivered)

After:   client ──submit──▶ jobs.put ──▶ 202 (202 = queued, nothing more)
                               │
                            [ jobs ]          ← new component, new failure point
                               │
                    worker ──get──▶ send()    (result goes nowhere)
```

**Consequences:**

1. **Delivery failures are no longer reported.** If `send()` raises in the worker, the client has already received 202. Nothing reports the failure back. You would need retries, a dead-letter queue, or a status endpoint to see it.
2. **The queue decides whether messages survive.** If `jobs` is an in-process `queue.Queue`, then:
   - `submit` and `worker` must run in the same process.
   - A crash or restart loses every pending message.

   The run instructions start `worker.py` as a separate process. That only works if `jobs` is shared between processes, such as Redis or SQS. No queue implementation was supplied, so this can't be verified.
3. **A worker must be running.** Without one, `submit` keeps returning 202 while messages pile up and are never sent.
4. **The worker as written handles exactly one message.** `worker()` calls `get()` once and then returns. It probably needs a `while True:` loop.
5. **The client contract changed.** Any caller that treated a success response as "sent" is now wrong.

**Test gap:** The two passing tests check each side separately. Neither checks that a submitted message actually reaches `send()` through the real queue across processes. Running `MAILBOX=test python worker.py` in one terminal and `python client.py` in another would test that path. A second message from the client would also expose the single-`get()` problem.
