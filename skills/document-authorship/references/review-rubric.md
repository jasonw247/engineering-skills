# Review the document as a cold reader

Read the whole relevant source and output, including captions, examples and references. Try only relevant perspectives. An executive needs a bounded choice, a lead a feasible dependency path, a consumer a handoff, an implementer a verifiable rule and a maintainer a stable lookup. Record the passage that answers each question or the specific gap. A simulated pass is not timed reader research.

## Acceptance tests

| Test | Probe and observable failure |
| --- | --- |
| Thirty seconds | From the opening alone state change, significance and decision or action. Fail if approval scope or a decisive caveat changes later. |
| Five minutes | Skim the main path. Explain mechanism, rationale, team impact, obligations, dependencies, risks and next step. Flag answers requiring a detailed appendix. |
| Headings only | Reconstruct the argument or locate the intended task by labels alone. A reference should expose lookup keys. |
| Cold reader | Remove conversation context. Locate prerequisites, definitions, status and assumptions. Flag reliance on an undocumented agreement. |
| Implementation readiness | Trace one success and one boundary failure through actors, interfaces and dependencies. Distinguish specified behavior from decisions still blocking implementation. |
| Retrieval | Start at a plausible search term. Find the authoritative contract, responsibility, decision or milestone without reconciling conflicting copies. |
| Compression | Delete a passage mentally. Restore it if a reader loses information, safety, context or a necessary entry point. Otherwise cut or link. |
| Semantic preservation | Compare both directions against the source. Try a counterexample at a limit, failure, exception or status change. Flag every altered obligation, guarantee, decision, constraint or commitment. |

## Report evidence before scores

Lead with readiness for the requested purpose and any blocker. Report each distinct cause once, ordered by severity. Give location, specific issue, supporting passage or missing evidence, reader or implementation impact, recommended correction and example wording when useful. If none, say so and state material verification limits. Keep review read-only.

- **Critical** · Wrong meaning, unsupported commitment or consequential misinformation, including false ownership.
- **Major** · Material impediment to comprehension, decision or implementation, including missing accountability for a required action.
- **Minor** · Local readability or consistency problem.
- **Optional** · Stylistic improvement with a concrete benefit.

A critical defect blocks reliance. Any material factual, contractual or ownership gap blocks the affected decision or implementation regardless of total. Name the blocked use and evidence needed to clear it. A draft can be ready for discussion while implementation is blocked.

## Score only when useful or requested

Use 0, 1 or 2 per applicable dimension. Cite evidence for the anchor. Exclude genuinely inapplicable dimensions, never missing required content. Redistribute proportionally by computing `100 × sum(weight × score) / (2 × sum(applicable weights))`. Round to a whole number and disclose exclusions. These weights and anchors are editorial heuristics. The score cannot overrule the blockers above.

| Dimension | Weight | 0 | 1 | 2 |
| --- | ---: | --- | --- | --- |
| Technical accuracy and semantic fidelity | 20% | Contradiction or altered guarantee | Meaning retained but a material claim is unverified | Claims supported or explicitly bounded, invariants preserved |
| Comprehension and clarity | 15% | Reader cannot explain mechanism | One ambiguity needs context | Qualified stranger can explain it unaided |
| Information architecture | 15% | Prerequisites follow dependent actions | One avoidable detour | Order answers each successive question |
| Decision readiness and actionability | 15% | Ask or next step absent | Choice clear, consequence unclear | Scope, authority, tradeoff and next action explicit |
| Completeness and ownership clarity | 10% | Missing critical path or conflicting actors | Gap named but handoff incomplete | Each required action has an actor, trigger and completion signal |
| Information density and concision | 10% | Repetition obscures a key condition | Removable recap or detour | Cuts would lose meaning or useful navigation |
| Scannability and navigation | 5% | Lookup requires a full reread | Vague label or indirect path | Target reachable by meaningful heading or key |
| Evidence and traceability | 5% | Decisive assertion lacks basis | Source named, scope hard to verify | Claim maps to evidence, rationale or explicit assumption |
| Consistency and maintainability | 5% | Conflicting definitions or versions | Harmless naming drift or duplicated detail | Stable terms and one authoritative home per detail |

**Example finding** · Critical, “Release” paragraph 2. “Platform will launch in April” contradicts the minutes' “April target, owner undecided.” Finance could allocate against a nonexistent commitment. Replace with “April is a target. Launch ownership is open.” Confirm ownership before allocating funds.
