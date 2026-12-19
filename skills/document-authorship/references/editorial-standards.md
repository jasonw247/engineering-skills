# Edit at the point of ambiguity

- Replace a generic introduction, inflated claim or passive promise with the actor and concrete action. If the actor is unknown, mark the gap. Passive voice can serve a lookup keyed by the affected object.
- Split a paragraph when a second claim hides the first claim’s exception. Keep a rule and its qualification together. Define unfamiliar terms where readers first encounter them, including direct entry to a reference. Repeat domain terms even where synonyms sound more elegant.
- Use parallel labels for peers. A prerequisite buried among options needs a separate heading, even in a shallow outline. Cut staged contrasts, formulaic transitions, excessive emphasis, unnecessary bullets and prose that merely narrates a table. Repeat a warning if readers can enter at different steps.
- Prefer supported measurements. State unit, denominator, time window, environment and comparison basis as relevant. Recheck arithmetic and whether the evidence actually supports the inference. Mark an estimate with its assumptions. Do not turn “unmeasured” into zero.
- Use an example to settle ambiguity. Trace it against the declared interface, including identifiers, types, units, defaults, null versus absent, side effects, response and error path. Label hypothetical data. Distinguish inspection from execution.

## Normative language

Preserve the source's conformance convention. Where a specification expressly adopts BCP 14, RFC 2119 as updated by RFC 8174 gives the designated uppercase words special meanings. MUST binds, MUST NOT forbids, SHOULD allows justified exceptions after weighing implications, and MAY permits. Lowercase text can still impose a requirement by context. Never capitalize ordinary suggestions to imply a new obligation or assume a draft is binding because it uses MUST.

## Compare propositions before polishing

For changed high-risk statements, pair the source and revision by actor, trigger, action, strength, limit, exceptions, status and evidence. Try to find an implementation that passes one and fails the other.

**Source** · “Under §4, the relay SHOULD retry `BUSY` once after 2 s unless the lease has expired.”

**Unsafe cut** · “Retry failed requests after 2 s.” This changes actor, triggering errors, strength, count and exception.

**Safe edit** · “For `BUSY`, the relay SHOULD retry once after 2 s unless the lease has expired (§4).” If the original already fits, leave it alone.
