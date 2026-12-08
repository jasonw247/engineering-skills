---
name: agent-harness-audit
description: Audit or design how a coding-agent harness manages context, prompt caching, tool catalogs, long-running shell commands, and session compaction or memory. Use when building or reviewing an agent harness, diagnosing context bloat or low cache hit rates, or fixing command hangs and lost constraints after compaction. Not for domain agent workflows, single-session retrospectives, or ordinary coding tasks.
---

# Agent harness audit

Establish the target and deliverable first. The default is a read-only audit report with a verification plan; write a design proposal or change the harness only when the request asks for it. Do not start services, stop a session, or spend model calls on trials unless the request asks for that and names an environment where it is allowed.

Read only the reference files matching the areas under audit:

- Bloated or overlapping tool schemas, wrong tool or argument selection, or oversized tool outputs: [tool catalog](references/tool-catalog.md).
- Every-turn prompt overhead, system-prompt churn, or poor prefix-cache hit rates: [request context](references/request-context.md).
- Hanging dev servers or builds, duplicate background runs, or orphaned child processes: [long commands](references/long-commands.md).
- Constraint loss after compaction, pruning or clearing of old tool results, or session memory design: [long sessions](references/long-sessions.md).

Take evidence from the harness code that owns the area and from captured requests or execution traces, not from README descriptions. Score each applicable checklist item `pass`, `fail`, or `unknown` with file and function, config key, or request-trace evidence. Record an item absent from the code and traces as `unknown` rather than estimating. Skip inapplicable items and state why.

Provider rules (prompt-cache lifetime, minimum cacheable prefix length, cache breakpoints, tool-call/result pairing) differ by provider and version. Check them in documentation supplied with the task or available for the identified provider and version, and look them up externally only when the task permits it. Otherwise mark the rule `unknown` and name the documentation question.

## Order fixes by leverage

Simplify or relocate existing pieces before adding new machinery:

1. Merge, rename, or group overlapping tools before building deferred tool-search or programmatic composition layers.
2. Move volatile fields to the end of the turn (or send them only when changed) before tuning cache breakpoints.
3. Make request assembly reload active constraints and task state from their store after compaction before introducing subagent handoff layers (see `agent-workflow-engineering` when subagent topology is in scope).

For each recommendation give the checklist item, evidence, exact change, trade-off, and verification metric while keeping permission prompts, input validation, hooks, and user-visible chat history intact.

## Confirm changes experimentally

Give this as the verification plan by default, and run it when the request asks for trials and names the environment. Test one harness change at a time on a pinned model, toolset, and repository snapshot across an end-to-end task suite with independent checks, running multiple trials per task. Compare per-task pass rates, tasks that flipped between pass and fail (reading the trajectory of each flip), model round trips, input and output tokens, cache hit rate, and elapsed time. Never claim a measured improvement from code inspection alone, and re-test scaffolding after model upgrades.

See [source provenance](references/sources.md) for origin and unverified provider assumptions.
