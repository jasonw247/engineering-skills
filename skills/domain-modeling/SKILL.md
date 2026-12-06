---
name: domain-modeling
description: Clarify ambiguous domain concepts, align codebase and product terminology, and maintain glossaries or Architecture Decision Records (ADRs). Use when resolving overloaded domain terms, stress-testing domain boundaries with edge cases, editing GLOSSARY.md, or recording consequential architectural trade-offs; not for simply reading an existing glossary while coding or refactoring internal module interfaces.
---

# Domain modeling

Sharpen the project's domain model when concepts are ambiguous, overloaded across modules, or undergoing a hard-to-reverse design decision.

## Clarify terms and boundaries

- Compare the user's terms against existing glossary entries, type and table names, API fields, and product documentation, and surface conflicts with exact file locations (for example, `cancelOrder` voids an entire order while a new request uses cancellation for a single line item).
- Define each glossary term from its business meaning and invariants rather than database column types, HTTP status codes, or generic plumbing names (`RetryPolicy`, `Timeout`, `DTO`, `Worker`).
- When two definitions remain plausible within one context, report both as provisional and ask a question whose answer distinguishes them. When separate contexts each establish their own meaning, report each with its source. List a word under `_Avoid_` only when the repository or a domain owner confirms it names the same concept in that context; how often a name appears is not confirmation.
- Test proposed entity boundaries against lifecycle edge cases: partial completion, duplicate or out-of-order events, ownership transfer, and expiration or deletion.

## Write only what the request asks for

- On a question or review, report terminology conflicts and proposed definitions in your reply without creating or editing files.
- When the request asks for glossary or ADR edits, first find the existing paths in repository instructions and docs (`GLOSSARY.md`, `GLOSSARY-MAP.md`, `docs/adr/`, `docs/decisions/`, RFC folders) and follow their locations, numbering, and templates. Add glossary entries using [GLOSSARY-FORMAT.md](GLOSSARY-FORMAT.md).
- When the repository has no glossary or ADR directory yet, confirm before creating one, unless the request already names the new file and its path.

Fallback paths for new files:
- Single bounded context: root `GLOSSARY.md` and `docs/adr/NNNN-slug.md`.
- Multiple bounded contexts: root `GLOSSARY-MAP.md` pointing to per-context glossaries (such as `src/billing/GLOSSARY.md`) and context-specific `docs/adr/` directories where needed.

## Gate ADRs strictly

Propose or write an ADR ([format](ADR-FORMAT.md)) only when all three conditions hold:

1. **Costly to reverse:** changing direction later requires data migration, public contract changes, or cross-team rework.
2. **Non-obvious from code alone:** a maintainer reading the code later could reasonably wonder why a simpler-looking approach was skipped and undo a deliberate constraint.
3. **Genuine trade-off:** at least two viable options existed and one was chosen for concrete reasons.
