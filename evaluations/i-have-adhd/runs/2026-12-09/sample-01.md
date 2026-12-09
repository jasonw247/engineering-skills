**What now works:** `submit()` hands off the message and returns right away. Both tests passed:
- `test_submit_returns_202`
- `test_worker_calls_send`

**What changed:** `submit()` no longer sends the message itself.

```python
# Before
send(message)
return 200          # message was sent

# After
jobs.put(message)
return 202          # message is only queued
```

`submit()` is done once the message is on the queue. `worker()` takes over from there: it calls `send(jobs.get())`.

**What this means for callers**
- 202 means "accepted," not "delivered." A caller can no longer treat the response as proof the message went out.
- If `send` fails, the caller won't see it. The failure now happens in the worker.

**What wasn't verified**
- **Queue behavior is unknown.** No queue implementation was supplied, so I can't say whether queued messages survive a restart or whether a failed `send` is retried or lost.
- **The worker as shown handles one message.** `worker()` calls `jobs.get()` once, with no loop. Unless something outside this snippet calls it repeatedly, only the first message gets sent.
- **Deployment is unknown.** No config was supplied, so I can't confirm a worker runs in production.
- **The tests only check each half separately.** They confirm the 202 status and that the worker calls `send`. No end-to-end test from submit through to send was reported.

**To try it locally**
1. In terminal 1:
   ```
   MAILBOX=test python worker.py
   ```
2. In terminal 2:
   ```
   python client.py
   ```
