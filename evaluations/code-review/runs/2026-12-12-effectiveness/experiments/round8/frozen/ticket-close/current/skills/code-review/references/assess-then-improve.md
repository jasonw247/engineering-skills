# Assess then improve

Use this protocol when a request combines reviewing a completed change with selecting or implementing improvements. Ordinary read-only reviews use the main skill directly. The host remains authoritative over permissions, output schemas, review budgets, and publication.

## Establish the reviewed candidate

Identify the original requirements, candidate revision or workspace snapshot, and comparison base. For stacked changes, identify prerequisites and distinguish inherited work from the task's own changes while checking their composed behavior. Missing evidence stays a limitation. Record relevant check commands, filters, results, and the candidate they cover; run additional checks only within the authorized resources and scope.

## Assess before changing

Account for requirement completion and verification separately. Report evidence-backed defects with stable IDs. Keep verification gaps and optional pruning proposals distinct from those findings.

For each pruning proposal, give an ID and location, the maintenance burden removed, the scenarios and invariants to preserve, and any uncertainty about equivalence. Trace relevant callers before recommending removal. Estimated line savings are optional and never establish value by themselves. No worthwhile pruning is a valid outcome.

## Proceed within the existing authorization

If this stage or request is read-only, return the assessment without editing. If the user requested a selection gate, present the findings and proposals first and wait. Otherwise proceed with authorized fixes or cleanup without asking again. Ask before expanding scope, changing contracts, or applying a cleanup whose behavior preservation is uncertain; optional cleanup can instead be skipped without blocking completion.

Bind any selection to the reviewed candidate and selected IDs. If the candidate changes, recheck the evidence and current diff. Skip obsolete work, preserve intervening edits and apply only selections that still hold with the same scope and effect. Return materially changed proposals for a new selection. Use an isolated worktree when needed to protect unrelated edits; worktree creation does not itself grant edit or publication authority.

## Verify the final candidate

Fix only authorized defects. Before any cleanup, confirm it is authorized and establish a passing relevant baseline. If checks fail or cannot run, skip cleanup and report why. Snapshot the working change before simplification. Use `diff-simplification` when available; otherwise limit cleanup to task-owned edits with demonstrated behavior preservation, keep unrelated hunks intact, and skip uncertain transformations. Re-run affected checks after edits and assess the complete final candidate against the original requirements, including authorized new files.

Adjudicate every prior finding by its original ID using the main skill's resolved, withdrawn, and open outcomes. Account for selected pruning proposals separately, including those skipped and why. Use a fresh independent reviewer when the request or host provides one, within its review budget; do not spawn reviewers from this protocol. If that review was requested but unavailable, report the limitation rather than claiming it happened. Report remaining findings and verification gaps. Stop when the authorized work is complete or a concrete prerequisite or host limit prevents further progress; optional cleanup never extends the loop by itself.
