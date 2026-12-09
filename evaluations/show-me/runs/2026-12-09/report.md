# Visual walkthrough checks

Claude Code 2.1.311 used Opus 5.5 at low effort. Each review probe started a fresh tool-free session. The behavioral probes received the skill and the source fixture. The routing probe received only the name, description, and request. The JSON records include skill and fixture SHA-256 hashes, prompts, replies, and costs. There was one trial per case per tested version and no baseline or upstream arm.

| Case | 0.1.0 | 0.1.1 |
| --- | --- | --- |
| Branch walkthrough | Passed. Both return paths and the conditional exception were grounded in the source. | Passed. The explanation distinguished the argument to enqueue from any downstream payload. |
| Unknown worker | Failed. The diagram labeled the worker as unknown, but the prose said it had to reload the draft by ID. | The unsupported reload claim was corrected. The verified trace ends at the dispatcher, although the sketch still lists possible downstream stages marked unknown. |
| Plain factual question | Metadata check passed. The evaluator skipped the skill. | Metadata unchanged. No new host-selection test. |
| Requested HTML file | Initial write blocked. The fallback incorrectly described an unwritten file. A sandboxed retry produced only the requested HTML alongside the fixture. Source checked, browser rendering untested. | HTML case not rerun on this version. |

[Original review probes](review-checks.json) · [Revised walkthroughs](review-retest.json) · [Blocked HTML trial](html.json) · [Successful HTML retry](html-retry.json) · [Artifact](preview.html)

The historical HTML runs used the 0.1.0 skill. Their original logs did not capture a hash. The subsequently verified SHA-256 of that source is recorded in the original review probes. The combined-session test also used this version of show-me and an earlier revision of the ADHD instructions. [Session evidence](../../../i-have-adhd/runs/2026-12-09/session.json)

## Combined use at the shipped revisions

A fresh Claude Code personal configuration directory contained both installed packages and a personal instruction file importing the ADHD skill. The separate project contained the checkout and publish fixtures. Claude Opus 5.5 traced the three-file checkout path from the endpoint through pricing and the external charge call, then back to both client statuses. It correctly attributed status selection to receipt truthiness. Its parenthetical “any object” was too broad because objects can define falsy truth values.

The host reported ADHD mode active at startup, after a topic change, and after the checkout walkthrough. Following “normal mode,” it stayed suspended through two walkthroughs and a logged compaction. A fresh session loaded the standing preference again. In the write-disabled trial the response reported the missing HTML accurately. When given write access, it created the requested file. We checked the file contents and return paths. Browser rendering and human comprehension were not tested. [Prompts, actual replies, file observations, and installed hashes](combined-0.1.2.json) · [Generated HTML](preview-0.1.2.html)
