**Before you start:** Use two terminals, both in the project directory.

1. **Terminal 1: start the worker.**
   ```zsh
   export MAILBOX=test
   python worker.py
   ```
   Leave it running. It waits on `jobs.get()` and calls `send()` for each message.

2. **Terminal 2: run the client.**
   ```zsh
   python client.py
   ```
   Expect a `202`. This means the message was queued, not sent.

**Where each side's work ends:**
```python
def submit(message):
    jobs.put(message)   # client's job ends here
    return 202          # returns before send() runs

def worker():
    send(jobs.get())    # worker takes over here, in terminal 1
```
A `202` only confirms the message was queued. Look at terminal 1 or the test mailbox to confirm delivery.

**If terminal 1 never shows a send:**
- Check that `MAILBOX=test` was set in **terminal 1**. It must be set where the worker runs.
- Check the queue type. I haven't seen how `jobs` is created. If it's an in-memory `queue.Queue`, the client and worker are separate processes and can't share it. Messages would be dropped without any error. That would explain why both tests pass, since they don't exercise the queue across processes.
