# Migration and verification adaptations · 24 December 2026

Five skill revisions and 18 calibration cases follow a local portfolio review of [Addy Osmani’s MIT skills](https://github.com/addyosmani/agent-skills/tree/702dac3bb2282d8c88c003acb15070e21331cd08). The initial review used the local tree at `bef2b9f`. The PR carries the changes onto `e7a3e52`, retaining newer review and harness rules and advancing package versions from that base. All new cases use `split: training`. No held-out case changed. Author probes check the examples. **Skill effectiveness and live routing remain unmeasured.**

## Decisions and evidence

| Suite | Baseline gap and decision | Calibration evidence |
| --- | --- | --- |
| [change-sequencing](../change-sequencing/cases.json) | The earlier supplied-skill probe missed migration ownership. Require consumer evidence before a breaking write, name stop authority and preserve both independent rollback checks. | Payroll walkthrough. A four-way reader/writer simulation confirmed that mirroring preserves single-bank writes. An old writer alone strands new readers. A split strands old readers. Tax Ops replay and the ownerless restore path matter even with quiet traffic. Confirmed retirement and compatible fallback remove the wait. |
| [code-review](../code-review/cases.json) | The earlier rules covered cited runs but left comparison with replacement checks implicit. Trace concrete losses and respect the required-test threshold. | Four invalid results passed the weakened checks. The equivalent rewrite agreed on 160,000 combinations. Same losses with optional checks warrant a gap only. |
| [verification-harness](../verification-harness/cases.json) | Writable edits already signaled review. Distinguish that signal from evidence for blocking. | Four invalid results passed the weakened checks. The stronger check differed only where closed accounts now require zero reads across 3,375 combinations. |
| [diagnosing-bugs](../diagnosing-bugs/cases.json) | Comparable workloads alone leave cache and noise ambiguous. Repeat matched measurements for slowdowns and fixes. | Warm medians fell from 102 to 100.5 ms within ordinary variation, versus 70 ms with paired gains of 28–34 ms. Neither isolates parser changes from restart. |
| [agent-workflow-engineering](../agent-workflow-engineering/cases.json) | The earlier fixture supplied both outage duration and retention. Derive bounds in the recovery reference. | Latest provider checks occur at 40, 390, 1,230 and 1,530 minutes. In a simulated lost success with a 24-hour key, blind replay produced two shipments. Ledger reconciliation kept it to one. A 30-hour key covers the stated routes. |
| [technical-document-review](../technical-document-review/cases.json) | Existing evidence rules warrant a runtime freeze. Adapt only the [shallow history example](https://github.com/addyosmani/agent-skills/blob/702dac3bb2282d8c88c003acb15070e21331cd08/skills/documentation-and-adrs/SKILL.md#L268-L285). | A depth-one local clone attributed README and bootstrap.py to `bef2b9f`. Full history showed `9ba610e` and `a14cafd`. A depth-four clone retained a genuine shared change above the boundary for bootstrap.py and tdd/tests.md. Grade content agreement separately. |
| Candidate identity | Apply the match before reviewers run probes. [github-pr](../github-pr/cases.json) already limits claims to the candidate. Keep that package unchanged. | At 50 cents the proposed code returned 0 and the dirty fix returned 1. Test both scopes and draft from parent versus head results. |

## Initial verification at `bef2b9f` plus local changes

Python 3.9.6 and 3.12.11 passed 66 bootstrap/package tests, seven simplification tests and the historical document snapshot check (37 artifact checks). Python 3.9 also passed before editing. Disposable installation and repeat preview covered all seven packages plus bootstrap. Descriptions, profiles, dependency closure and invocation policy stayed unchanged.

For the finite checks, vary each invoice region independently over totals 0, 399, 400, 401 and times 99, 100, 101, 120, 121. Vary each account over balances −1, 0, 1 and reads 0–4. Compare actual verifier verdicts to the contract. Existing controls reproduced the unknown-rate error (three tests passed on a corrected copy), green smoke despite wrong cents formatting, and lowercase-only stale price before expiry.

## Initial independent review

I checked `agy --help` and `agy models`, then ran three fresh sandboxed `agy -p` sessions outside the checkout with text packets. Stream initialization identified `gemini-4-neon-high`. The first session used request-review permissions because disabling slash expansion suppressed plan mode. Later sessions used plan mode. No reviewer tools or edits.

1. **Design.** Separate the first incompatible write from final removal. Keep the stop decision in the plan and both sides of the reversible boundary. Isolate chronology from content with a third document case. Specify transit, parallel retries and approval. Keep the harness comparison despite the suggested freeze because an edit signal alone cannot distinguish a stronger check. Keep the restart confound in both timing cases to test false recovery. One measurement rule covers diagnosis and fixes.
2. **Implementation.** Accepted the six corrections. Test the historical baseline when warm results barely move. Tie lost protection explicitly to the finding threshold. Check candidate identity for cited runs and local probes, with a runnable dirty file. Permit protected retry on ABSENT unless other evidence contradicts it. Include shared fields and use project ownership before breaking steps. Compare exercised harness inputs explicitly.
3. **Verification.** Neon marked all six findings resolved and reported no remaining material issues. After review, clarified that a cold-to-warm comparison cannot establish improvement. This verdict covers the initial local candidate.

Entry files grew by 110 words in total. Conditional guidance added 94 and source notes 184. Both default profiles gained only the nine timing words when all their entry files are read. These counts measure reading volume.

## PR review against `e7a3e52`

On tree `4b23dbabc176c92f4b63340fdb6e52456c5a8189`, Python 3.9.6 and 3.12.11 each passed 80 bootstrap and package tests, 44 global setup tests, nine simplification tests, three payments checks and the retained document snapshot check. The disposable install matched all eight selected packages.

A fresh, tool-free Claude Code session at high effort returned `claude-opus-5-6` in usage despite a local model-name warning. It passed that tree with no findings. Of its four optional suggestions, I added these results, made the reviewer signal explicit in the harness and separated a source heading. I kept the revision-specific trial limit because the earlier migration probe rules out a blanket claim that the package has never been tried.

**Later trials.** Prioritize migration ownership and rollback safety, then weakened checks versus equivalent rewrites and dirty reviews versus draft-only requests. Measure false findings and writes. Follow with retry bounds and noisy regressions, comparing shorter and absent diagnosis guidance. Use fresh tasks with the same distinctions. Track activation, correct decisions and cost separately. Keep document review frozen pending a demonstrated failure.
