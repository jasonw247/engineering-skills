---
name: diff-simplification
description: Simplify an implemented change, including the tests it added, while preserving behavior and task-owned edit boundaries. Use when asked to simplify a completed diff, or when inspection of a change you just implemented, with source edits still permitted, shows concrete avoidable complexity; not for planning, unfinished implementation, or read-only code review.
---

# Diff simplification

Simplify only a completed change with edits permitted in this stage. Stay inactive during planning and read-only review. Do not start other review passes. A no-op is valid. Optional cleanup never blocks completion.

## Before editing

1. Require a passing baseline. Reuse relevant results for this exact candidate or run the checks first. On failure or unavailable checks, report the gap and make no cleanup edits.
2. Identify task-owned hunks from the original request, repository conventions and complete change. Leave unrelated dirty hunks and uncertain ownership untouched. Skip generated and vendored files unless the task owns both inputs and outputs, then follow the documented generation procedure.
3. Snapshot the complete working change without staging or committing. `git diff --binary --no-textconv --no-ext-diff <task-base>` captures committed, staged and unstaged tracked changes since the task began. Use `HEAD` only if no task changes are committed. Include the contents of authorized untracked new files separately.
4. Read relevant callers, tests and contracts beyond the edit boundary. For each edit, identify a concrete maintenance burden. Prefer readability over line savings. Before retaining new helpers, parsers, error mappings or test builders, look for equivalent nearby or standard facilities. Reuse them when contracts match and independent policies stay separate.

## Task-added tests

Compare each added case with existing and retained checks by input, path and observable assertions. Use this comparison for both the edit and the handoff. Inspection can establish coverage without mutation runs. A green suite after deletion cannot.

- **Remove or merge** only when you can name retained checks that together catch every contract-relevant fault the case catches, including missing side effects. Drop redundant internal choreography only if no caller or contract depends on it and the scenario stays covered. Remove unused scaffolding.
- **Strengthen** a unique weak case in place or fold its input into a separately runnable parameterized case. Even a print can catch a raise, and catching one exception type can expose another. Assert independent contract expectations instead of self-computed results or internal calls. If the stronger assertion fails, keep the original test and report the defect without repairing the implementation.
- **Keep** every distinct scenario, boundary, failure path and caller-visible effect. Preserve independent execution, fresh state and diagnostics identifying the input and mismatch even when sharing setup or assertions. Leave every test the task did not add unchanged, including overlapping acceptance tests.

## Implementation changes

Inspect forwarding layers, dead shims, unused options, repeated conversions, guards and state left by repairs. Preserve useful contract, readability, policy, security, resource and deterministic testing boundaries even with one caller.

Require identical inputs, outputs, public signatures, validation at every entry point, error types and messages, ordering, side effects, telemetry, resource lifetimes, cancellation and retry state. Before transforming state, evaluation order, error paths, resource ownership, cancellation or retries, read [equivalence risks](references/equivalence.md) or skip that edit. Skip any uncertain equivalence. Report real defects separately.

## Verify and hand back

Compare the cleanup delta with the snapshot and the complete final change with the original request. Rerun relevant checks after the last edit. Report changes and benefits or a no-op, the retained checks covering each removal, what each strengthened or folded case now asserts, final check results, unavailable checks and remaining caveats. Give any independent reviewer the original requirements and complete final candidate including new files.

For provenance see [source notes](references/sources.md).
