---
name: code-review
description: Review a proposed code change for demonstrated defects, compatibility breaks, and material avoidable cost, or re-review it after the author's fixes or rebuttals. Use when asked to review code, a diff, or a pull request; stay read-only unless fixes are requested. Not for implementing features or for cleanup-only requests to simplify a finished diff.
---

# Code review

Establish the requirements, changed files or revision range, compatibility guarantees, and checks already run. For a code-change review with no supplied diff, review the files or revision the request names and state that surface. If no patch, revision range, or named file surface identifies the code-change candidate, ask for the patch or revision and report the review as blocked; do not review the working tree in its place or return zero findings.

For a pre-edit plan, design, or architecture-brief review, the supplied plan or brief is the candidate. Evaluate its requirements, proposed behavior, and compatibility against the cited repository files. A missing implementation diff does not block that review.

Read relevant repository instructions, and read callers, callees, and tests outside the diff: changed lines alone miss unmigrated callers, sibling entry points that bypass a new guard, and return-value conventions broken across module boundaries.

Compare the complete current candidate against the original request rather than relying on the author's summary, plan, or latest cleanup commit.

## Trace behavior and cost

Follow concrete inputs and failure paths through the change, focusing on:

- Wrong outputs, unmet requirements, or broken caller, schema, and ordering guarantees.
- Swallowed or misclassified errors, non-idempotent retries, unpropagated cancellation, concurrency races, and leaked connections, locks, or file handles.
- Untrusted input crossing an authentication, authorization, path, query, or deserialization boundary with a concrete failure or exploit path.
- Material runtime or memory regressions under realistic workloads, or duplicated logic, dead shims, and unnecessary indirection that a specific behavior-preserving simplification removes.

Read [finding criteria](references/finding-criteria.md) when a category threshold or what a cited test establishes is uncertain. When practical within the authorized workspace, reproduce a suspected bug with a small isolated calculation or scratch check, separating observed results from inferred consequences. Do not install dependencies, run expensive suites, mutate external systems, or execute destructive tests without explicit scope and authorization.

## Watch for common review mistakes

- Before reporting two bugs along one execution path, check whether an earlier defect makes the downstream branch unreachable today, and re-evaluate downstream branches once the upstream bug is fixed.
- Distinguish pre-existing technical debt or runtime cost from regressions introduced or worsened by the patch. Report pre-existing problems only when they fall within the requested scope or materially affect the change, and label their origin accurately.
- Verify that cited test runs ran against the final candidate without a filter that skipped affected suites, and check whether author-written tests share the implementation's blind spot.
- One caller, one implementation, function length, or an unenabled lint rule is not a defect on its own; demonstrate a broken contract or a concrete behavior-preserving simplification that removes real cost.

## Format qualifying findings

Report only demonstrated defects, compatibility breaks, or material avoidable costs, ordered by impact. When the request specifies an output format, such as inline comments or a schema, apply the same threshold and produce exactly that format. Otherwise give for each finding:

1. Identifier, severity, and category (using repository conventions when present).
2. Exact file and line location with a plain description of the failure or cost.
3. Concrete evidence: reachable input and path, contract mismatch, reproduction, or behavior-preserving simplification.
4. Smallest corrective direction and any missing fact that conditions confidence.

If nothing meets the threshold, report zero findings plainly. Report material untested behavior separately as a verification gap; it is a finding only when the requirements or repository conventions require the test.

## Re-review after author responses

Inspect the complete revised candidate against the requirements again rather than checking only the author's reply. Keep every prior finding's original ID (never drop, renumber, or silently downgrade an item) and assign an explicit status:

- **Resolved:** the current candidate no longer has the problem.
- **Withdrawn:** counterevidence or contract scope shows the earlier finding was mistaken.
- **Open:** the problem remains in the current candidate; explain why the fix or rebuttal does not hold.

Re-check earlier rebuttals against the repaired code: fixing one defect can make a previously unreachable path reachable and invalidate an earlier rebuttal. Report defects introduced by the repair under new IDs.

## Finish within the authorized mode

Unless fixes are requested, leave source files untouched and state the scope reviewed and the checks performed, where the requested format allows. When fixes are requested, edit only confirmed issues within scope, preserve public contracts and unrelated hunks, run relevant repository checks, and summarize the changes and results. Do not launch other agents, choose model families, or impose a multi-reviewer workflow from this skill.

For provenance questions only, see [sources](references/sources.md).
