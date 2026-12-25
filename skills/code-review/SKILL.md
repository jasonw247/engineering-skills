---
name: code-review
description: Review a proposed code change for demonstrated defects, compatibility breaks, and material avoidable cost, or re-review it after the author's fixes or rebuttals. Use for code, diff or PR reviews and for questions about whether a patch meets the issue or is ready to ship. Stay read-only unless fixes or cleanup are authorized in this stage. Not for implementing features or for cleanup-only requests to simplify a finished diff.
---

# Code review

Establish the requirements, changed files or revision range, compatibility guarantees, and checks already run. For a code-change review with no supplied diff, review the files or revision the request names and state that surface. If no patch, revision range, or named file surface identifies the code-change candidate, ask for the patch or revision and report the review as blocked; do not review the working tree in its place or return zero findings.

For a pre-edit plan, design, or architecture-brief review, the supplied plan or brief is the candidate. Evaluate its requirements, proposed behavior, and compatibility against the cited repository files. A missing implementation diff does not block that review.

Read relevant repository instructions, and read callers, callees, and tests outside the diff: changed lines alone miss unmigrated callers, sibling entry points that bypass a new guard, and return-value conventions broken across module boundaries.

Compare the complete current candidate against the original request rather than relying on the author's summary, plan, or latest cleanup commit.

When assessing completion against an issue or acceptance criteria, name each criterion with its implementation status and supporting evidence. Group criteria only when they share both status and evidence. Give full evidence for each when requested. Distinguish implemented behavior from verified behavior: traced code may satisfy a criterion without an executed check. Identify partial, missing, or blocked work and verification gaps; call work deferred only when the request or an authorized scope decision permits it. Use the requested output format rather than imposing a coverage table on every review.

For stacked or dependent changes, pin the candidate, comparison base, and prerequisite revisions when available. Separate the task's own changes from inherited changes for attribution, while tracing the complete composed behavior. If provenance or prerequisite evidence is unavailable, state that limitation rather than guessing which change introduced a problem. Line counts are optional context, never a cleanup target.

## Trace behavior and cost

Follow concrete inputs and failure paths through the change, focusing on:

- Wrong outputs, missing or unintended side effects, unmet requirements, or broken caller, schema, and ordering guarantees.
- Swallowed or misclassified errors, non-idempotent retries, unpropagated cancellation, concurrency races, and leaked connections, locks, or file handles.
- Untrusted input crossing an authentication, authorization, path, query, or deserialization boundary with a concrete failure or exploit path.
- Material runtime or memory regressions under realistic workloads, or duplicated logic, dead shims, and unnecessary indirection that a specific behavior-preserving simplification removes.

Read [finding criteria](references/finding-criteria.md) when checks change, a finding threshold is unclear, or you doubt what a cited test establishes.

Before probing or crediting a run, match the tested revision and any uncommitted changes to the final candidate the user requested. If they differ or the match is uncertain, report the gap and trace the candidate or probe an isolated matching copy without disturbing the checkout. Reproduce suspected bugs with small scratch checks where practical and authorized. Separate observations from inferences. Do not install dependencies, run expensive suites, mutate external systems, or execute destructive tests without explicit scope and authorization.

## Watch for common review mistakes

- Before reporting two bugs along one execution path, check whether an earlier defect makes the downstream branch unreachable today, and re-evaluate downstream branches once the upstream bug is fixed.
- Distinguish pre-existing technical debt or runtime cost from regressions introduced or worsened by the patch. Report pre-existing problems only when they fall within the requested scope or materially affect the change, and label their origin accurately.
- Check for filters that skipped affected suites and for author-written tests that share the implementation's blind spot. Distinguish supplied assertions, inspection, observed results, and inference. Claim a run verified an outcome only if the inputs and observations would have exposed the relevant violation.
- One caller, one implementation, function length, or an unenabled lint rule is not a defect on its own; demonstrate a broken contract or a concrete behavior-preserving simplification that removes real cost.

## Format qualifying findings

Report only demonstrated defects, compatibility breaks, or material avoidable costs, ordered by impact. When the request specifies an output format, such as inline comments or a schema, apply the same threshold and produce exactly that format. Otherwise give for each finding:

1. Identifier, severity, and category (using repository conventions when present).
2. Exact file and line location with a plain description of the failure or cost.
3. Concrete evidence: reachable input and path, contract mismatch, reproduction, or behavior-preserving simplification.
4. Smallest corrective direction and any missing fact that conditions confidence.

If nothing meets the threshold, report zero findings plainly. Report material untested behavior separately as a verification gap; it is a finding only when the requirements or repository conventions require the test.

Keep optional pruning proposals separate from qualifying findings. State the concrete maintenance benefit, evidence for behavior preservation, and any uncertainty; a possible cleaner design alone does not block approval or completion.

## Re-review after author responses

Inspect the complete revised candidate against the requirements again rather than checking only the author's reply. Keep every prior finding's original ID (never drop, renumber, or silently downgrade an item) and assign an explicit status:

- **Resolved:** the current candidate no longer has the problem.
- **Withdrawn:** counterevidence or contract scope shows the earlier finding was mistaken.
- **Open:** the problem remains in the current candidate; explain why the fix or rebuttal does not hold.

Re-check earlier rebuttals against the repaired code: fixing one defect can make a previously unreachable path reachable and invalidate an earlier rebuttal. Report defects introduced by the repair under new IDs.

## Finish within the authorized mode

For a request combining assessment with selective fixes or cleanup, read [assess then improve](references/assess-then-improve.md). The protocol preserves existing authorization; it does not add a mandatory human approval or independent-review round.

Leave files untouched unless this stage permits edits. A read-only stage overrides broader repair permission. Wait for any requested selection before editing. When fixes are authorized, edit only confirmed issues within scope. Apply clearly behavior-preserving cleanup only when cleanup is authorized within that scope.

State the scope reviewed and the checks performed where the requested format allows. After edits, verify that public contracts and unrelated hunks are preserved, run relevant repository checks, and summarize the changes and results. Do not launch other agents, choose model families, or impose a multi-reviewer workflow from this skill.

For provenance questions only, see [sources](references/sources.md).
