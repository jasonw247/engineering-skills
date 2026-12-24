# Source provenance

Written locally on 2026-10-12. Finding criteria are a portable review methodology, not benchmarked claims about model performance. A 2026-10-12 refinement explicitly includes demonstrated compatibility breaks and material avoidable cost, not only reachable runtime failures. Model assignments, automatic delegation, fixed verification scripts, hooks, assurance profiles, and host-specific output formats were left out.

On 2026-10-19, re-review outcomes (resolved, withdrawn, open) were added after use in a multi-agent coding harness, where an accepting review could omit an earlier open finding. The harness's run records are not kept in this repository. Host-specific response fields and controller enforcement were omitted.

On 2026-10-27, the patterns-worth-tracing table in the finding criteria was written locally, drawing on the review checklists of [desloppify](https://github.com/peteromallet/desloppify/blob/3a7735d531a96b6a226bfbdc9fd662b14195f857/desloppify/languages/_framework/review_data/dimensions.json) at `3a7735d531a96b6a226bfbdc9fd662b14195f857` (OSNL-0.2, inspected 2026-10-27). Only items that map to a demonstrable defect were kept, paraphrased, and tied to the existing evidence thresholds; no text was copied. Its scores, taste dimensions (elegance, naming, organization), scan-driven fix loop, runner orchestration, attestations, and commit/PR automation were not adopted. The false-positive examples come from a mechanical trial scan of this repository and that harness the same day: none of the findings checked in either live codebase was a demonstrated defect.

On 2026-11-10, the verification-evidence section of the finding criteria was written locally from `evidence-first-review` and `independent-review` in [MiniMax-AI/mcode-stack](https://github.com/MiniMax-AI/mcode-stack/tree/d520b2b7e864b08ddd62fa3b79c95ec79ec6c2e0) at `d520b2b7e864b08ddd62fa3b79c95ec79ec6c2e0` (MIT, inspected 2026-11-10): what each check proves and misses, checks run before the final edit or narrowed by a filter, and tests sharing the implementer's blind spots. Their human-ownership steps, fixed severity scales, and the Google-derived `engineering-code-review` checklist were not adopted; the latter's style and naming items conflict with this skill's evidence thresholds.

On 2026-12-10, a user-supplied staged review recipe informed explicit requirement-to-evidence accounting, stacked-change provenance, and an optional assess-then-improve reference. The reference preserves existing edit authorization and keeps optional pruning nonblocking; it adds no mandatory human gate, reviewer agent, line-count target, or host stage. The recipe is a local design input, not effectiveness evidence. No thermonuclear-review text or file-size blockers were imported.

## Addy Osmani’s agent-skills · 2026-12-24

[constraint-driven-development](https://github.com/addyosmani/agent-skills/blob/702dac3bb2282d8c88c003acb15070e21331cd08/skills/constraint-driven-development/SKILL.md) and [code-review-and-quality](https://github.com/addyosmani/agent-skills/blob/702dac3bb2282d8c88c003acb15070e21331cd08/skills/code-review-and-quality/SKILL.md) informed the checks for lost protection and mismatched probes. Retained the local finding threshold and working-tree reviews. No diff scanner or clean-tree requirement. Written locally from the pinned MIT source. No actor trial of this revision.

## Limits

No SDK or product version claims have been freshly verified for this package. Check installed behavior or current primary documentation before using version-sensitive APIs. Behavioral acceptance fixtures and results live outside the deployable skill; synthetic trials do not establish production readiness or improvement over an unassisted baseline.
