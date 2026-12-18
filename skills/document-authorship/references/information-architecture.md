# Build a path through a complex document

For each audience, write down the question they must answer, the minimum supporting evidence and the next place they will look. Assign each question a home. Drop sections without a distinct job. Keep indispensable facts inline if the target reader lacks access to a linked source.

Check the visual hierarchy for accidental associations. By Gestalt proximity a caveat below an entire table may look global. Place it beside the affected value. Use similar labels for equivalent roles, reserving distinct treatment for exceptions. This also reduces the need to combine distant fragments.

## Pick a representation only when it answers a question faster

| Reader question | Starting representation | Check |
| --- | --- | --- |
| What should we do? | Concise recommendation | Scope, consequence and decision status |
| Where is the boundary? | C4 system context, then container view if needed | People and external systems first, then applications and data stores |
| What depends on what internally? | Component architecture diagram | Label direction and responsibility |
| Who waits for what? | Sequence diagram | Distinguish send, acceptance, completion, timeout and retry |
| Which transitions are legal? | State diagram | Triggers, guards and terminal states |
| What interfaces exist? | Capability matrix | Producer, consumers, status and contract link |
| How does one behave? | Representative request and response | Pair success with the consequential failure |
| Who acts or decides? | Responsibility table | Handoff and escalation |
| Which option wins? | Decision matrix | Same criteria and evidence quality across options |
| What blocks delivery? | Dependency table or graph | Label edge direction and distinguish hard gates from preferences |
| What ships when? | Milestone table | Outcome, exit test and confidence |
| What can go wrong? | Risk register | Trigger, exposure, mitigation, owner and residual risk |
| What remains undecided? | Decision log | Question, authority, consequence and needed evidence |
| How do I do it? | Ordered procedure | Preconditions, expected state and recovery at failure points |
| What exactly is defined? | Structured reference | Stable lookup key, constraints, version and examples |

Prefer a sentence for a single relationship. Use a table for repeated comparable fields, prose for reasoning and a diagram when topology or time is hard to infer. If cells become paragraphs, label the entries and move detail there. Give diagrams a takeaway caption and distinguish observed, proposed and unknown edges. Never let a drawing imply a new guarantee. Keep names identical across diagrams, code, tables and prose.

For long-lived material, give decisions stable identifiers, link to named targets, distinguish superseded versions and identify what must be revisited when a contract changes. Test navigation from an integrator's entry point as well as from the top.
