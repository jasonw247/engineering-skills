**Before you start:** you need two terminals, both in the project directory.

1. **Terminal 1: start the worker**
   ```zsh
   MAILBOX=test python worker.py
   ```
   Leave it running.

2. **Terminal 2: run the client**
   ```zsh
   python client.py
   ```

**What to expect:** the client gets `202` as soon as the message is queued. The actual `send` happens later, in the worker:

```
client → submit() → jobs.put(message) → return 202   ← client stops waiting here
                         ↓
                  worker() → jobs.get() → send()     ← happens after, in terminal 1
```

So `202` means "accepted," not "sent." Check terminal 1 to confirm delivery.

**One unknown:** no queue implementation was supplied. If `jobs` is an in-process queue, such as Python's `queue.Queue`, the client and worker running as separate processes won't share it, and the worker will never see the message. If nothing shows up in terminal 1, check what `jobs` is backed by.
