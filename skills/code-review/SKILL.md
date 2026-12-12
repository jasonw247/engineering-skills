---
name: code-review
description: Review a proposed code change for demonstrated defects, compatibility breaks, and material avoidable cost, or re-review it after the author's fixes or rebuttals. Use for code, diff or PR reviews and for questions about whether a patch meets the issue or is ready to ship. Stay read-only unless fixes or cleanup are authorized in this stage. Not for implementing features or for cleanup-only requests to simplify a finished diff.
---

# Code review

## Identify the candidate

- For code, review the supplied patch, revision range or named files and state the surface. If none identifies the candidate, ask for it and report the review blocked. Never substitute the working tree or return zero findings for missing code.
- For a pre-edit plan, design or architecture brief, review the proposal itself against requirements, compatibility guarantees and cited repository files. No implementation diff is needed.
- For stacked changes, pin available candidate, base and prerequisite revisions. Assess composed behavior, separating inherited and task-owned changes. Disclose missing provenance or prerequisite evidence and avoid guessing origin.

Read repository instructions. Compare the complete current candidate against the original request and compatibility guarantees, including on re-review. An author summary, plan or cleanup delta cannot stand in for a code change.

## Trace and verify

Follow concrete inputs through callers, sibling entry points, callees and tests beyond the diff. Check outputs, side effects, schema and ordering guarantees, swallowed or misclassified errors, retry idempotency, cancellation, races and resource leaks. Require a concrete failure path for trust boundary findings. Confirm reachability before reporting downstream failures. Assess runtime and memory costs at realistic workloads.

Reuse results that cover the final candidate. Check filters, exercised paths and assertions for omissions and shared blind spots. Within the authorized workspace, use small isolated probes for suspected defects and material uncertainty. Call an outcome checked only if an observed run would have exposed the relevant violation. Distinguish supplied test source, executed results, inspection and inferred consequences. Read [finding criteria](references/finding-criteria.md) when thresholds or test evidence are unclear. Dependency installs, expensive suites, external mutations and destructive tests require explicit scope and authorization.

When assessing issue completion or acceptance criteria, name every criterion with implementation status and supporting evidence. Group briefly only where status and evidence apply to all named criteria. Give full evidence for each when requested. Identify partial, missing or blocked work and all material verification gaps. Only the request or an authorized scope decision can defer work.

## Report the decision

Follow the requested format exactly. Include scope and checks where it permits. Order demonstrated defects, compatibility breaks and material avoidable costs by impact. Label pre-existing issues and report them only in scope or when material to the change. Distinguish regressions, including worsened costs. Line counts, single callers or implementations and disabled lint rules alone prove nothing.

Unless the format dictates otherwise, give each finding an ID, severity and category using repository conventions, exact file and line, failure or cost, concrete evidence, smallest correction and any uncertainty. For simplification, demonstrate a specific behavior-preserving way to remove real cost.

State zero findings plainly when none qualify. Report material verification gaps separately. A missing test qualifies as a finding only when required by the request or repository conventions. Keep optional pruning separate and nonblocking, with maintenance benefit, preservation evidence and uncertainty.

On re-review, retain every prior ID. Never drop, renumber or silently downgrade findings. Recheck rebuttals and newly reachable paths after fixes. Mark each **Resolved** if fixed, **Withdrawn** if evidence or scope disproves the original finding, or **Open** if it remains, explaining why the fix or rebuttal fails. Give new defects new IDs.

## Respect edit permissions

Leave files untouched unless this stage permits edits. Read-only stages override broader permission. For assessment combined with fixes or cleanup, read [assess then improve](references/assess-then-improve.md). Wait for any requested selection. Fix only confirmed issues within authorized scope. Apply clearly behavior-preserving cleanup only with cleanup authorization.

After edits, check public contracts and unrelated hunks for preservation, run relevant repository checks and summarize changes and results. This skill adds no approval or independent review round. Do not launch agents, choose models or impose a multi-reviewer workflow.

For provenance only, see [sources](references/sources.md).
