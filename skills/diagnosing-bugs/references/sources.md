# Source notes

This package is adapted from `mattpocock/skills` (`skills/engineering/diagnosing-bugs`, MIT; see `LICENSE`). The 2026-12-06 revision adds a cause-verification method written locally from the source below. No upstream text was copied.

| Source | Adopted | Left out |
| --- | --- | --- |
| [`microsoft/hve-core` root-cause-analysis skill at `749afa6ab594a879f49695de5e93be0bc127991e`](https://github.com/microsoft/hve-core/tree/749afa6ab594a879f49695de5e93be0bc127991e/.github/skills/root-cause-analysis) (MIT) | Competing mechanisms stated with a prediction and a refutation condition; choosing the probe that separates the leading cause from its strongest competitor; the rule that evidence which shaped a hypothesis cannot confirm it; silence as negative evidence only when the probe is known to fire; a completion gate that requires an executed discriminating test; non-complete report states; separating trigger, root cause, and contributing factors; a measurement artifact as a standing candidate. | Incident-telemetry procedure (query construction, source lineage, time-window alignment), the statistical-testing and likelihood-band companion skills, numbered investigation records, loop budgets, human sign-off states, action registers, and Azure SRE mode. These serve production incident review, which this package does not cover. |

## Addy Osmani’s agent-skills · 2026-12-24

[performance-optimization](https://github.com/addyosmani/agent-skills/blob/702dac3bb2282d8c88c003acb15070e21331cd08/skills/performance-optimization/SKILL.md) informed the timing comparison for regressions. No optimization workflow or fixed significance threshold. Written locally from the pinned MIT source. No actor trial of this revision.

## Evidence and limits

- The upstream project records its own comparisons of that skill against a skill-free baseline on service-incident cases (`evals/rca-real-world` at the same revision). Those results concern incident telemetry, a different task from code-level debugging. They were not reproduced here and are not evidence about this package.
- See `evaluations/validation.md` and `evaluations/diagnosing-bugs` in the source repository for this package's cases and recorded trials.

On 2026-12-24 we adapted [100x guidance on matching before and after runs](https://github.com/DeadInternetStudios/100x-engineer-skill/blob/48e37690f28e5705def3f4b787430ba2af3c42c3/lib/proof.mjs#L279-L302) in local wording (MIT).
