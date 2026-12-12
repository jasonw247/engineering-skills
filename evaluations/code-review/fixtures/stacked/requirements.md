# Synthetic composed requirements

The prerequisite requires `normalize(text)` to strip surrounding whitespace, lowercase the label, reject blank labels, and reject labels containing `/`. Rejections raise `ValueError`.

The task additionally replaces hyphens with underscores while preserving the prerequisite requirements. Canonicalization collisions are intentional and accepted. Inputs are strings. Assess both inherited and task-owned behavior; keep their attribution explicit.
