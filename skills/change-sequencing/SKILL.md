---
name: change-sequencing
description: Decide whether and how to split a feature, refactor, or migration into a sequence of reviewable, independently deployable and revertible changes. Use when asked whether or how to split a pull request, plan stacked changes, or sequence a schema, API, or data migration rollout. Not for reviewing a diff, writing commit or PR text, filing GitHub issues, or implementing a change directly.
---

# Change sequencing

Aim for changes that each serve one purpose a reviewer can check completely and an operator can revert cleanly. Splitting costs review rounds, temporary compatibility code, and intermediate states to keep green, so recommend keeping a change whole when it is already small and self-contained or when its fragments could not be judged alone.

## Find clean seams

Follow the repository's conventions for stacked PRs, feature flags, deployment order, and code ownership, and separate independent concerns:

- Land characterization tests first when refactoring under-tested behavior.
- Move, rename, or extract without altering outputs before making a behavior change on the new shape. A retry count, sort order, or error path changed inside a commit labeled mechanical is hidden from review.
- Ship vertical slices with their tests, not unused storage, service, and UI layers one tier at a time.
- Land a new shared module, trait, or adapter together with its first real caller.
- Isolate formatter runs and bulk renames in dedicated changes with the exact command recorded. Generated output stays with the input change that produces it when the build or a freshness check compares the two.
- Isolate large dead-code deletions when they would obscure adjacent logic changes.
- Separate runtime flag flips or rollout configuration when their revert schedule differs from binary deployments.

## Keep migrations safe across rolling deploys

Every change in a sequence must build, pass checks, and leave mixed-version deployments working even if later changes pause or roll back. Sequence schema, API, and background-job migrations in four steps:

1. **Expand:** add nullable columns, non-locking defaults, new endpoints, or dual-format readers without removing existing paths. Deploy additive schema changes before application code that queries them.
2. **Capture writes, then backfill:** make every writer keep the new state current (dual-write, a trigger, or a write pause) before copying existing rows; otherwise an old writer updates a row already copied and a validated backfill goes stale. Copy idempotently in bounded batches with checkpoints, never overwriting a newer value.
3. **Cut over:** switch readers, writers, and scheduled jobs once old and new state reconcile with no divergence. Giving one version of a side-effecting job ownership prevents overlap, but not a retry after a crash between the effect and its watermark; key each effect on a stable identity enforced where the effect happens.
4. **Contract:** drop legacy columns, endpoints, and compatibility flags only after no running or rollback-eligible binary still reads or writes them.

When retiring a shared field or interface, list consumers, including external and dormant clients, and who migrates each. Before a breaking step, have the migration owner confirm compatibility or retirement for each affected consumer. For infrequent use, require evidence covering a use cycle or a representative replay. Flag unresolved usage or ownership.

For each migration step, record deploy order, verification signal, rollback action and the gate for advancing. Specify who can halt rollout and which project signal warrants stopping. Flag missing decisions.

A rollback action that reactivates a legacy path, whether a redeploy or a flag flip, is safe only if, in the configuration it leaves, every active reader starts with every write accepted so far and goes on seeing the writes of every writer still enabled. A reader-only flip leaves the new writers running, and a writer-only rollback leaves the new readers. Keep each representation current from the other while such a rollback is available, or pause writes while reconciling. Name the last reversible write and the first write each rollback would lose, such as a second value in a single-value schema. Gate that write on retiring the unsafe rollback or providing recovery that preserves every value.

## Sequencing pitfalls

- Dropping or renaming a column in the same release that removes its code references breaks old application instances during rolling deploys and prevents binary rollback. Enforcing `NOT NULL` is a contract step too: it waits until existing rows satisfy it and every supported write path preserves it.
- Slicing one coupled invariant across several PRs purely to match directory ownership leaves each reviewer unable to verify the contract and can leave the system broken between merges; keep it together and pair it with a test of the invariant.

## Deliver

When the change should stay whole, say so and give the reason. Otherwise return the sequence in the format the request asks for, by default one ordered table (`Step | Change | Purpose | Depends on | Checks | Rollback / gate`) with the migration steps as rows.

The deliverable is a plan. Creating branches, pushing, and opening pull requests each need their own request.

For maintainers of this package: [source provenance](references/sources.md).
