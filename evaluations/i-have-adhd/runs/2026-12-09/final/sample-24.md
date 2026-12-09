**Prerequisite:** two terminals, both in the project directory.

1. **Terminal 1:** start the worker with the test mailbox:
   ```bash
   MAILBOX=test python worker.py
   ```
   Leave it running.

2. **Terminal 2:** run the client:
   ```bash
   python client.py
   ```

**What a 202 tells you:** `submit()` now returns once the message is queued, not once it's sent.

```text
client → submit: jobs.put → return 202
worker:          jobs.get → send
```

A 202 confirms the `put` succeeded. The send might be done, still running, or never happen. Check Terminal 1 or the test mailbox to confirm delivery.

**If the client gets 202 but nothing is sent:** check what `jobs` is. If it's an in-memory queue (e.g., `queue.Queue`), `client.py` and `worker.py` run as separate processes and won't share it. I can't confirm this because the queue implementation wasn't supplied.
