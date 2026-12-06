# Feedback loops when no test seam reaches the bug

Read this when a failing test at an existing seam cannot reproduce the reported symptom. Pick the first construction that reaches the real failure path.

| Construction | Use when | Watch for |
| --- | --- | --- |
| Request script against a running dev server | The bug needs the HTTP or RPC layer. | Keep credentials in environment variables and assert on the response, not on exit status alone. |
| CLI invocation with a fixture input | The bug shows in command output. | Diff against a known-good snapshot and normalize timestamps and paths first. |
| Headless browser script | The symptom is in the DOM, console, or network panel. | Assert the specific symptom. A page that loads is not a pass. |
| Replay of a captured request, payload, or event log | The failure depends on real input that is hard to synthesize. | Redact before saving, and replay through the code path in isolation. |
| Throwaway harness around one function with faked dependencies | The full system is slow or unavailable. | The fakes must preserve the behavior that triggers the bug, or the harness reproduces a neighbor. |
| Property or fuzz loop | The output is wrong only for some inputs. | Fix the seed, print the failing input, and bound the run. |
| Bisection harness | The bug appeared between two known states (commit, dataset, version). | For `git bisect run`, the check exits 0 for good, 1 for the symptom, and 125 for a state that cannot be tested. Map an expected crash to 1, because a status above 127 aborts the bisection. |
| Differential loop | An old and a new version, or two configurations, should agree. | Compare on the same inputs and normalize fields that legitimately differ. |
| Human-in-the-loop steps | A person must click, sign in, or observe a device. | Give one action at a time and ask for a bounded observation, such as whether the named error appeared. Ask for an excerpt only when that is not enough, and ask the person to redact it before sending. |
