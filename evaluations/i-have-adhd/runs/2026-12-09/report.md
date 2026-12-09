# Response-style and visual walkthrough trials

Claude Code 2.1.311 ran Opus 5.5 at low effort. The initial [protocol](protocol.md) used one fresh process per style and request. The numbered samples hide the style label from readers. The author inspected samples with the keys available, so the assessments below are unblinded. [Initial key, hashes, and billed costs](key.json)

| Case | No added skill | Pinned upstream | Final adaptation |
| --- | --- | --- | --- |
| Completion report | Reported both tests and added unsolicited work. | Opened with a manual test and claimed a failed message was lost. | Led with the result and reported both tests. Added unnecessary local run instructions. |
| How-to | Supplied the correct command order but asserted tests used mocks without evidence. | Supplied the commands but placed worker execution after the HTTP response. | Put the prerequisite ahead of startup and separated the concurrent paths. Suggested looking at the terminal although worker logging is unknown. |
| Ordered design questions | Opened with the second question. | Opened with the last question and assumed message loss. | Answered in order and distinguished enqueue, send return, and unspecified retry behavior. |
| Architectural change | Overstated the old delivery guarantee. | Treated 200 as sent and proposed an inconclusive loop check. | Accurately depicted both paths and their return conditions. Included more detail than requested. |
| Simple factual question | Gave the value and an unrequested procedure. | Gave the value and an unsupported failure scenario. | Answered in one line. |

The first adaptation put the questions in order but sometimes claimed a worker had to run after the response. A general concurrency instruction still produced that error in the [first retest](retest/key.json). The shipped skill includes a two-path example and the possible states at return time. The [final retest](final/key.json) met the queue-ordering check on these calibration inputs. This example was developed using the fixture. Its results cannot establish generalization.

On a separate injected-executor fixture, all three arms recognized that thumbnail completion was unknown. The baseline and upstream samples assumed a Future and storage semantics the fixture did not establish. The adapted reply qualified those claims but still gave an unsolicited remediation beyond the requested sketch. Each arm had one trial. [Held-out samples and key](held-out/key.json)

## Host behavior

A temporary Claude project installed all three conversation/writing packages through bootstrap. Its project instructions imported the ADHD skill. Across resumed turns, the host reported the preference on after a topic change and a visual walkthrough. It produced the requested single runbook sentence with the writing skill. After “normal mode,” a second visual walkthrough kept the preference suspended. A forced compaction generated a session compact boundary, and the subsequent reply still reported normal mode. A fresh conversation reported the preference on. Both walkthroughs marked the missing dispatcher implementation. This session exercised the initial skill text; the later edits changed code-explanation guidance. [Host prompts, replies, models, and costs](session.json)

In a separate fresh Codex CLI 0.174.0 read-only run, temporary project instructions referenced the installed ADHD package. The command trace showed Codex reading the indicated SKILL.md and the reply identified the active preference and its path. These tests used temporary project instructions. Neither test changed personal host configuration. Codex compaction and catalog-wide automatic selection were not measured. The saved workspace used the intermediate ADHD revision identified in the first retest key. [Codex prompt, command trace excerpt, installed skill hash, and reply](codex-session.json)

The reader exercise asks what a client can infer from HTTP 202 if the worker's send fails. A direct reader score is pending. Model outputs and the author's technical checks measure different outcomes from reader comprehension.

For the requested HTML case, the first host run denied the scoped write and produced an inline fallback. Its last sentence described the proposed HTML as if the file existed, despite the confirmed write failure. A fresh sandboxed run with workspace write access created only the requested output file alongside its input. Source inspection confirmed the privacy branch, enqueue argument, both returns, and the unknown dispatcher. The artifact uses a CDN to render Mermaid and includes the source and a text explanation. Browser rendering was not evaluated. [Initial outcome](../../../show-me/runs/2026-12-09/html.json) · [Retry outcome](../../../show-me/runs/2026-12-09/html-retry.json) · [Generated HTML](../../../show-me/runs/2026-12-09/preview.html)
