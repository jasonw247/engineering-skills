# Choose the method by the reader's obstacle

Start with the dominant task. In a decision, lead with the answer, then expose evidence by depth. In a lookup, stable keys beat argumentative headings. In a procedure, safe execution order beats rhetorical importance. If grouping hides a handoff, show the overlap. If disclosure separates a condition from its guarantee, keep them together. These are editorial defaults.

## Minto Pyramid Principle · the point is buried

For a recommendation or finding, give the bottom line up front (BLUF), including scope and decision status. Ask “why?” or “how?” at each level. Each parent should explain what follows from its children. Repeat this for the document, section and paragraph. Rank independent reasons by consequence, dependent ones by prerequisite, events by time and deductions by logical progression.

Use situation, complication, question, answer (SCQA) to discover motivation. For an impatient approver, put the answer first and condense the rest into the problem it solves. Keep an investigation open if the evidence cannot choose. Chronologies and instructions may need sequence first.

**Before** · “We have three regional queues. There was an outage. We discussed failover. A drill might help.”

**After** · “Authorize a regional failover drill before expansion. During the outage only two of three queues resumed. The drill would test whether the third can recover without manual replay.” Use that observation only if an incident record supports it.

**Check** · Hide the children. Does the parent state a conclusion beyond “three considerations”? Restore them. Do they support the conclusion's strength, including the leap from problem to proposed remedy?

## Progressive disclosure · the summary becomes a second specification

Use for multiple reading depths. Lead with effect, ask and decisive caveat. Explain the system in context, then walk one case before the complete contract. Put alternatives after the preferred choice and link to evidence by specific section. A short single-purpose note may need only one layer. Never defer a blocker to an appendix.

**Before** · “See schema fields 1–38. See Appendix D for possible data loss. Approval requested.”

**After** · “Approve a read-only trial. Writes remain out of scope because replay can drop updates. Follow one read through the gateway below. The event schema defines each field.”

**Check** · Stop before the first link. Would following it reverse a reasonable approval? Move that condition forward. Remove any layer that merely repeats the previous one.

## MECE · scope or accountability has holes

For a bounded inventory use mutually exclusive, collectively exhaustive groups. Define the universe and one axis per comparison. Walk a real item through the groups, including exceptions, retirement and failure. Look for gaps, mixed categories, double assignments, missing dependencies and inconsistent boundaries. Choose one authoritative location per detailed contract, decision or commitment. Summarize and link elsewhere.

**Before** · “Gateway owns ingestion. Platform owns queues. Both handle failures.”

**After** · “Gateway records a send failure before acknowledgement. Platform investigates accepted jobs that stall. For a lost acknowledgement, both teams reconcile by request ID. Escalation authority remains open.” Only assign documented roles.

**Check** · Can each capability, including an ambiguous handoff, be traced to a producer, consumer and owner or an explicit gap? Preserve genuine joint work. A shared incident is a poor candidate for forced exclusivity.

## Assertion–Evidence · headings hide the argument

For argumentative sections, make a supportable claim in the heading. Put the closest evidence, mechanism or labeled assumption directly beneath it. Match claim scope to sample and environment. Avoid verdicts masquerading as neutral option labels. Use concise names for inventories, endpoints and procedures.

**Before** · “Performance” followed by a staging chart and “Ready for production.”

**After** · “Batching reduced staging calls from 60 to 12 per import.” Follow with the matched trace and note that production latency was unmeasured.

**Check** · Read only the headings for the argument. Then inspect each heading against its evidence. A claim of causation needs more than a before/after association.

## Information Mapping · readers have to reassemble a rule

For recurring types of information, group each unit around one question. Give it a retrieval label, local context and a stable field order. Distinguish a concept, rule, process, procedure, component description and fact. Keep one explanation together when fragmentation would break reasoning.

**Before** · “Expired cursors can cause trouble. Retry instructions are below.” Several pages later, “Start over if expired.”

**After** · “Expired cursor · The server rejected a cursor past its lifetime. Start a new scan. Retrying the same cursor cannot resume it.”

**Check** · Enter directly at that unit. Can a reader identify trigger, scope and response? Compare neighboring units for consistent fields. Merge tiny blocks that answer only one question together.
