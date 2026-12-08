# Long commands and background tasks

The question is whether the agent should wait for a shell command to finish. Fast commands belong in the foreground and long ones in the background, ideally as the same process moving between the two.

Waiting has two costs. The user waits while nothing else happens. And no model request is sent while a command blocks, so if the wait outlasts the provider's cache lifetime, the next request reprocesses the whole prefix: a slower first token and a higher cost. Backgrounding does not keep the cache warm by itself; it lets the agent do useful work instead of idling. Take the cache lifetime from documentation for the provider and version in use, or record it as `unknown`.

## Checklist

Read the shell tool and background-task code. Answer each item with evidence, or record it as unknown.

| # | Item | Question |
| --- | --- | --- |
| 1 | Foreground limit | What is the longest foreground wait? Is it comfortably below the cache lifetime, leaving room for generation? |
| 2 | No rerun | When a command moves to the background, does the same process continue, or is it killed and started again? |
| 3 | Deadline | Trace the caller's timeout from command entry. Does the foreground wait stop at it, and does the handoff keep the same absolute deadline instead of granting a fresh one? What code stops a background task at that deadline when nobody reads its output? A deadline that the foreground wait ignores, that nothing enforces, or that a read resets lets a stuck command outlive its limit. |
| 4 | Completion delivery | Does the model learn that a background task finished from a notification, or only by polling? |
| 5 | Notification position | Is the notification appended at the end, or does it edit an already cached part of the request? |
| 6 | Polling | Is blocking wait time capped, and does repeated reading with no new output produce a hint to stop polling? |
| 7 | Output drain and size | What drains or spools output while the process runs? A child whose pipe is read only after exit blocks once the pipe buffer fills and never finishes. Is large output truncated or written to a file and read in parts, and is incomplete output labeled as incomplete? |
| 8 | Cleanup | Do deadline expiry, cancellation, a user stop, a one-shot headless exit, and a restart stop the command's descendants as well as its launcher? Killing only the tracked PID can leave a pipeline's separate worker processes running. Are orphaned tasks marked rather than left showing "running"? |
| 9 | After compaction | Is "finished but result not yet read" tracked outside the conversation, such as in a task table, so it survives compaction? |
| 10 | Precondition | If the current environment cannot deliver background results, is backgrounding disabled? |

## Behavioral checks

Run these only when the request asks for a live check and names an environment where starting and stopping processes is allowed; otherwise list them in the verification plan. Record what actually happens:

1. Ask it to start a dev server and then do something else. Does it hang?
2. Run a command that takes several minutes. Does it move to the background without starting a second copy?
3. Start a background task, then stop the agent. Does the task stop?
4. Let a background task finish, then trigger compaction before the result is read. Is the unread result still surfaced afterwards?
