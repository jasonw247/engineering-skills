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
| Bisection harness | The bug appeared between two known states (commit, dataset, version). | The check must exit non-zero on the symptom so `git bisect run` can drive it, and exit 125 for states that cannot be built. |
| Differential loop | An old and a new version, or two configurations, should agree. | Compare on the same inputs and normalize fields that legitimately differ. |
| Human-in-the-loop script | A person must click, sign in, or observe a device. | Drive them with [`hitl-loop.template.sh`](../scripts/hitl-loop.template.sh) so each step and captured value is recorded. |

## Tighten the loop you have

- **Faster:** cache setup, skip unrelated initialization, and narrow the test scope.
- **Sharper:** assert the specific symptom, not "did not crash".
- **More deterministic:** pin time, seed the random source, isolate the filesystem, and freeze the network.
