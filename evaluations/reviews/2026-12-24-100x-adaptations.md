# Verification and blinded comparisons · 24 December 2026

Three adaptations of [100x at 48e3769](https://github.com/DeadInternetStudios/100x-engineer-skill/tree/48e37690f28e5705def3f4b787430ba2af3c42c3) on top of `adapt-migration-verification` at `9f5d6e0`. The earlier comparison used an older checkout. This branch keeps the newer installer and verification guidance. All six added scenarios are training cases. Existing cases, selection policy, profiles and dependencies are unchanged.

## Independent assessment and agreed design

Before seeing the earlier conclusions, Gemini Neon High independently selected candidate identity, judge controls and stronger property checks from a packet of upstream and local sources. Each review used a fresh sandboxed Antigravity session with the model recorded as `gemini-4-neon-high`. Neon read supplied text only. The author ran the checks.

| Decision | Implementation and calibration |
| --- | --- |
| Bind results to the requested candidate | [Verification](../../skills/verification-harness/SKILL.md) covers reuse. [Diagnosis](../../skills/diagnosing-bugs/SKILL.md) separates a failed launch and spontaneous recovery from evidence of a fix. The [report test](../experiments/test_evidence.py) rejects partial formatting, correct text with a bad exit, changes during or after a check, and unknown identity. A fresh run on the updated target passes. |
| Test transitions where an action could succeed | [Oracle guidance](../../skills/verification-harness/references/oracles.md) covers rejection, state and limits. Both [seat contracts](../verification-harness/fixtures/seats/contract.md) pass on original and equivalent code. [Five mutations](../verification-harness/test_seats.py) fail under each contract, covering rounded fractions, incorrect status, silent refusal, a write on refusal and lost ID. |
| Calibrate subjective judges | [RAG comparison guidance](../../skills/rag-evaluation/references/comparison-protocols.md) and the [offline procedure](../README.md) cover both presentation orders and hidden controls. [Synthetic votes](../experiments/test_blind.py) exercise wins, ties, contradictions, missing orders, identification, protocol changes and failed controls. |

## Review record

Scores use the [eight dimensions](2026-12-06/rubric.md) in rubric order for this change. These scores cover the adoption changes only. Measuring gains in model performance requires separate trials.

- Design round 1 scored 10, 10, 9, 8, 7, 8, 8, 7. F1 specified enabled states, timeout attribution and mixed votes. F2 isolated trusted checks and generated files. F3 separated the controller procedure from portable skill advice. F4 required observable training cases alongside helper tests.
- Design round 2 closed F1–F4. Both reviewers gave 10 on every dimension. The implementation includes the three package bumps and the bootstrap registry bump.
- Implementation round 1 scored 10, 10, 9, 10, 8, 9, 10, 9. I1 added the reading condition for preference audits. I2 made the installed RAG rules self-contained for judge identity, leaks, invalid votes, drift and inconsistent orders. I3 allowed any comparable fractional-acceptance fault and specified the passing control. The author also bound each task to its shuffled answers and checked task text for labels.
- Implementation round 2 closed I1–I3. Neon and the author each scored all eight dimensions **10/10** with no open findings. The two optional suggestions were incorporated. The answer key stays on the controller, and the missing-tree test isolates a successful check followed by loss of the observation. Neon left the final test run and this record for the author to verify.

## Verification scope

The author ran the [CI suites](../../.github/workflows/ci.yml) locally on Python 3.9.6 and 3.12.11. Each passed 148 unit tests (136 before this work) and the retained snapshot check covering 37 artifacts. A disposable four-package installation matched the source files after excluding generated Python caches, and a repeat preview had no pending changes.

Two additional author probes on each interpreter covered 4,096 assignments apiece. With one real pair and two controls, vary each of six votes among left, right, tie and missing. Controls rejected 4,080 assignments. The remaining 16 gave seven incomplete, six discordant, one tie and one win per variant. For evidence reuse, vary requested, before, after, final requested and current identities across two revisions, a changed protocol and unknown. Try True, False, None and integer 1 as the result. Only three assignments passed, each with five matching known identities and boolean True.

The offline checks exercise synthetic fixtures and voting logic. They do not measure live routing, judge quality or changes in agent effectiveness. Candidate snapshots require stable inputs and trusted observation. The label scan covers known strings in text. The host must separately inspect rendered material.
