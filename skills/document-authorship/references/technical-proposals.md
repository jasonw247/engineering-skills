# Cross-team proposals

Trace one consumer goal across boundaries before expanding the specification. At each boundary connect the behavior to a contract, responsible parties, a delivery prerequisite and an observable acceptance test. If the chain breaks, name the missing decision and what it blocks.

## Separate decisions from implementation

Give each independently approvable question its own scope, authority, requested action and consequence of deferral. Distinguish approval of a design, pilot, resourcing and general release. State current behavior first where a reader might mistake it for the proposal. Keep material dissent beside the choice. Compare alternatives, including retaining the current system when viable, on the same constraints. Record the decision and rationale once.

## Walk one operation, then own the contract

Start outside the system. Show how a consumer initiates work, what the caller can infer at return, what may happen later, and who can observe or recover failure. Distinguish rejection, uncertain outcome and failure after acceptance. Treat timeouts as ambiguous unless evidence resolves them.

For multiple operations give an inventory keyed by capability, producer, consumers, owner, delivery status and link. Give each detailed contract a single home. Capture applicable fields and explicitly label unapproved examples.

- **Surface** · Purpose, method or event, version, callers and producer, authentication, resource authorization and dependencies.
- **Exchange** · One realistic request/response pair, input and output types, required fields, units, limits and validation. Show a representative failure too.
- **Semantics** · State changes, ordering, completion guarantees, errors, retry conditions, idempotency scope and retention, conflict behavior, compatibility and migration.
- **Operations** · Metrics or traces, correlation keys, sensitive fields, support path and current versus proposed availability.

Test the hardest case against the example. If the client loses a response, can it tell whether the operation happened? If a required rule is unknown, keep it open. Avoid selecting a default through a code sample.

## Assign the handoff

Use a small table keyed by outcome or boundary. Separate who decides, builds, owns contract changes, operates, consumes, supports and escalates. For shared work specify who initiates, who accepts and what evidence transfers responsibility. Flag unnamed actors and incompatible claims even when all teams appear somewhere.

Use DACI for contested decisions (Driver coordinates, Approver decides, Contributors advise, Informed receive the result). Use RACI for complex execution (Responsible performs, Accountable answers for the outcome, Consulted advise, Informed receive updates). Map local governance faithfully, including required joint sign-off. Omit matrix columns that clarify nothing.

## Tie delivery to proof

Derive order from prerequisites. Check for cycles, missing producers and incompatible versions. Record a milestone's deliverable, outcome, accountable owner, dependencies, target window, commitment status, measurable exit and uncertainty. Split a wide table into linked entries if needed. A gate implies no calendar date. Show what each unowned gate prevents.

For each material risk give exposure, trigger, mitigation, owner and residual uncertainty where known. For each open decision identify what would resolve it, who can decide and which step must wait. Trace a changed contract back through consumer obligations, failure handling, dependencies and the rollout gate before finishing.
