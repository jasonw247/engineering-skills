---
name: agent-workflow-engineering
description: Design, implement, or diagnose agent application control flow, state ownership, typed tools, side-effect idempotency, retries, human approvals, crash recovery, and whether to split work across subagents or merge an over-split multi-agent pipeline. Use when building or debugging an agent-powered application workflow; not for using a coding assistant on ordinary code or auditing a coding-agent harness's prompt cache.
---

# Agent workflow engineering

Scope the design to the workload, existing stack, authority boundaries, execution lifetime, and failure modes. Plain functions and schema validation suffice for a single request-scoped model call; introduce state machines, durable checkpoints, or multi-step recovery only where branching, resumption, or external mutations require them.

## Control flow and state ownership

Keep mandatory sequencing, permission checks, and schema validation in deterministic application code, calling models where interpretation or open-ended choice adds value. Store authoritative workflow state, transition history, and action receipts separately from chat transcripts, retrieved passages, and temporary caches. On replay-based durable runtimes, isolate model calls, clocks, random IDs, and external I/O inside recorded activities or steps so orchestrator replay remains deterministic.

Default to one agent loop with tools and instructions loaded on demand; read [subagent boundaries](references/subagent-boundaries.md) before splitting work across subagents or when consolidating an existing multi-agent pipeline.

## Typed tools, approvals, and external mutations

Validate caller identity, permissions, preconditions, and tool arguments in application code; model outputs and retrieved text never grant authority. When human approval is required, bind the approval record to the actor, logical action ID, payload digest or version, and expiration window so edited or expired actions cannot reuse stale authorization.

A workflow that mutates an external system can crash before dispatch, after the remote commit but before the local receipt is stored, and during recovery. Persist a stable logical action ID and the intent before calling the provider, and make the retry safe with a provider idempotency key. A status lookup can confirm completion, but an absent record does not show that a delayed first request can no longer commit. A transactional outbox makes the local intent and enqueue atomic; its relay can still redeliver after the provider accepted, so it needs the same provider-side protection. A timeout is not proof of non-execution: record an uncertain state and reconcile. Read [side effects and recovery](references/side-effects-and-recovery.md) before designing, testing, or reviewing an external mutation, approval, retry, compensation, or cancellation.

## Execution bounds and verification

Bound attempts, wall-clock deadlines, token or cost budgets, and repeated zero-progress tool loops. Correlate late or duplicate webhook and approval signals against current state. Consult [runtime selection criteria](references/runtime-selection.md) only when choosing a runtime or when the current stack fails a concrete requirement.

Test budget exhaustion and each crash, duplicate-signal, expiry, and cancellation boundary the workload has; a workflow with no external mutation has none of the dispatch boundaries. Never claim `exactly-once` external effects without naming the cooperating provider mechanism and its retention scope.

See [sources](references/sources.md) for provenance, limits, and related documentation.
