# ADR format

Where the repository has no decision-record convention, name the file `docs/adr/NNNN-slug.md`, one above the highest existing four-digit prefix, starting at `0001`.

## Minimal template

```markdown
# {Short imperative or declarative decision title}

{2-4 sentences: the constraint or problem, the option chosen, and the decisive trade-off.}
```

A single tight paragraph is enough when it records the constraint, decision, and reason clearly.

## Optional sections (include only when they carry load)

- **Status:** `proposed | accepted | superseded by ADR-NNNN` (include when replacing an older ADR). A proposed replacement links to the ADR it would replace and leaves that ADR's status alone; change the older ADR to `superseded by` only once the replacement is accepted.
- **Rejected alternatives:** include when a plausible option (for example, GraphQL vs REST, ORM vs raw SQL, sync RPC vs event bus) was rejected for non-obvious reasons someone would otherwise re-propose in six months.
- **Consequences & operational obligations:** include when the decision creates an ongoing constraint (for example, *"callers must supply an idempotency key; cross-context reads go by `CustomerId` only"*).
