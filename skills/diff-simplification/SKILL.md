---
name: diff-simplification
description: Simplify an implemented change, including the tests it added, while preserving behavior and task-owned edit boundaries. Use when asked to simplify a completed diff, or when inspection of a change you just implemented, with source edits still permitted, shows concrete avoidable complexity; not for planning, unfinished implementation, or read-only code review.
---

# Diff simplification

Reduce the maintenance cost of a working change while keeping its behavior identical. Returning a no-op is a normal, valid result when every part of the diff earns its keep. Prefer lower maintenance cost when diff size and readability conflict; fewer lines alone do not establish an improvement.

Use this pass only when source edits are permitted on an implemented change. Stay inactive during planning or read-only review, and do not spawn separate review passes.

Start from a passing baseline: use check results that apply to the current candidate, or run the relevant checks first. If they fail or cannot be run, report that and make no cleanup edits.

## Establish edit ownership and baseline

1. Compare the implemented diff with the original request and repository conventions to identify task-owned hunks, including authorized new files.
2. Record a pre-simplification snapshot of the complete task change so you can compare the cleanup against both the working baseline and the original requirements. `git diff --binary --no-textconv --no-ext-diff <task-base>` covers committed, staged, and unstaged edits to tracked files, where the base is the commit the task started from (`HEAD` only when nothing of the task is committed). It omits untracked files, so add the contents of authorized new files. Do not stage or commit to take the snapshot.
3. Read callers, tests, and contracts outside the edit scope before removing anything. Leave unrelated uncommitted hunks in dirty files untouched: in a shared working tree they are another contributor's or tool's work. Skip generated and vendored files unless the task owns their inputs and outputs; then update them through the repository's documented procedure, not by hand. Skip any hunk whose ownership is uncertain.

## Evaluate candidates

Look for avoidable complexity introduced or stranded by the change: forwarding wrappers with no contract of their own, round-trip conversions between equivalent internal types, dead compatibility shims, speculative options with no current caller need, duplicate checks of invariants already established at every entry point, or verbose branching replaceable by an existing repository or standard-library operation.

Before retaining a new helper, parser, error mapping, or test builder, search relevant neighboring modules for an existing facility with the same contract. Reuse it when doing so preserves behavior and does not couple independent policies.

Inspect what each task-added test contributes, as well as its setup. Before removing or merging a test, name the retained checks that together catch its contract-relevant faults. Ignore differences in internal calls only when the contract and observable behavior are unchanged. Count what a weak test still catches: a test with no assertion fails when its input raises, and one that catches a single exception type fails on any other. Tests that usually qualify:
- a duplicate: a kept test runs the same scenario through the same path and asserts at least as much;
- choreography: it pins internal calls, order, or intermediate state that no caller or contract depends on, so a behavior-preserving refactor breaks it, and a kept test covers its scenario;
- scaffolding that no kept test uses.

A test that asserts too little but is the only one to run its input, such as one that prints its result, swallows the exception it expects, computes its expected value with the code under test, or pins internal calls, is weak rather than removable. Strengthen it in place with assertions on the contract, or fold its input into a parameterized case that runs and reports it separately. If a strengthened assertion fails, keep the original test and report the defect instead of fixing the code here.

Reading the tests is enough to show coverage; a mutation run is not required. Keep each distinct scenario, error path, and caller-visible side effect, even when tests look alike, and keep each test runnable on its own with a failure message that identifies it. For repeated setup and assertions, consider named cases, parameterized tests, or a small local helper under the same conditions. Leave tests the task did not add as they are, including trusted acceptance tests that overlap the new ones.

Inspect guards, flags, conversions, and intermediate state accumulated during implementation repairs. Remove or consolidate them only when the resulting control flow preserves the established behavior and invariants.

A single caller or implementation is a reason to inspect a boundary, not sufficient reason to remove it. Collapse wrappers, traits, or generic layers only when they add no useful contract, readability, policy, resource, security, or deterministic-testing boundary.

For each candidate, name the maintenance burden removed and verify that observable behavior stays identical across inputs, outputs, public signatures, error types and messages, side effects, telemetry, resource lifetimes, ordering, cancellation, and retry state. Leave any candidate with uncertain equivalence unchanged; optional cleanup never blocks completion, and real defects belong in implementation or review rather than disguised as refactoring.

## Where equivalence breaks

- Replacing an explicit `is None` check with truthiness (`if value:` or `value or default`) changes behavior on falsy values such as `0`, `0.0`, `False`, `""`, and empty containers; adding `.strip()` changes behavior on intentional whitespace strings.
- Inlining a local variable referenced more than once repeats side effects, iterator consumption, allocations, or telemetry; reordering conditions changes short-circuit error behavior.
- Inlining a single-caller wrapper or `try` block can change how long a lock is held across cancellation, which paths close a resource, where boundary errors are translated, or when an idempotency receipt is persisted. Inline only after checking each.
- Removing validation inside an internal function because one HTTP or CLI handler already validates leaves other callers (background jobs, scripts, direct callers) unguarded.
- Merging two short code blocks that happen to look alike today couples distinct domain rules behind flags, and dense one-liners raise reading cost even when line count shrinks.
- Reusing a superficially similar helper changes behavior when its error, normalization, ordering, or side-effect contract differs, even if the happy path matches.
- Consolidating tests can lose coverage when shared state or an early failure prevents a scenario from exercising its path. Preserve independent cases and diagnostics; similar assertions alone do not establish equivalent scenarios. Two tests that differ only in their input, such as a typical value and a boundary value, can each be the only check for a different fault.
- A green run after deleting a test shows that the remaining tests pass, not that they catch what the deleted one caught. Name the kept test that fails on each contract-relevant fault, and check that it asserts the same caller-visible effects; an overlapping test may check the return value but not the side effect.

## Verify and hand back

Compare the cleanup delta against the pre-simplification snapshot and compare the full final diff against the original request. Re-run relevant checks on the simplified candidate; test results from an earlier revision do not cover later edits. State any check that could not be executed in the current environment.

Summarize the simplifications applied (or report a clean no-op), the retained checks covering each removal, each weak test strengthened or folded and what it now asserts, the checks run on the final candidate, and any remaining caveats. When handing off to an independent reviewer, supply the complete final candidate, including new files, and the original requirements rather than only the cleanup delta.

See [source notes](references/sources.md) for provenance.
