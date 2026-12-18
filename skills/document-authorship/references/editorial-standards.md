# Edit at the point of ambiguity

- Replace generic introductions, hype, inflated vocabulary and corporate filler with the actor, concrete action and result. Prefer active voice. If the actor is unknown and consequential, name the gap. Passive voice is useful when the affected object is the lookup key.
- Give a paragraph one controlling idea. Keep conditions with consequences. Combine choppy fragments, use parallel forms for comparable items and define unfamiliar terms at first use. Keep technical terms stable even when repetition sounds less elegant.
- Keep hierarchy shallow. Reserve emphasis for consequential distinctions. Cut artificial contrasts, formulaic transitions, gratuitous bullets, duplicate summaries and prose that just narrates a table. Keep a repeated warning if readers enter at different steps.
- Prefer supported measurements. State unit, denominator, time window, environment and comparison basis as relevant. Recheck arithmetic and whether the evidence actually supports the inference. Mark an estimate with its assumptions. Do not turn “unmeasured” into zero.
- Use an example to settle ambiguity. Trace it against the declared interface, including identifiers, types, units, defaults, null versus absent, side effects, response and error path. Label hypothetical data. Distinguish inspection from execution.

## Normative language

Preserve the source's conformance convention. Where a specification expressly adopts BCP 14, RFC 2119 as updated by RFC 8174 gives the designated uppercase words special meanings. MUST binds, MUST NOT forbids, SHOULD allows justified exceptions after weighing implications, and MAY permits. Lowercase text can still impose a requirement by context. Never capitalize ordinary suggestions to imply a new obligation or assume a draft is binding because it uses MUST.

## Compare propositions before polishing

For changed high-risk statements, pair the source and revision by actor, trigger, action, strength, limit, exceptions, status and evidence. Try to find an implementation that passes one and fails the other.

**Source** · “Under §4, the relay SHOULD retry `BUSY` once after 2 s unless the lease has expired.”

**Unsafe cut** · “Retry failed requests after 2 s.” This changes actor, triggering errors, strength, count and exception.

**Safe edit** · “For `BUSY`, the relay SHOULD retry once after 2 s unless the lease has expired (§4).” If the original already fits, leave it alone.
