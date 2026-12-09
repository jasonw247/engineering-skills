Set **`MAILBOX=test`** in the terminal where you start the worker:

```zsh
MAILBOX=test python worker.py
```

Or export it first:

```zsh
export MAILBOX=test
python worker.py
```

Then, in a second terminal, run:

```zsh
python client.py
```

Your instructions only mention the variable for the worker. If the client also reads `MAILBOX`, set it there as well. Exported variables don't carry over to other terminal sessions.
