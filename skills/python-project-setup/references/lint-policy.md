# Choosing Python checks

## Establish the baseline

Find the command CI actually runs and its interpreter, dependency groups, locked versions, source roots, exclusions and suppressions. Compare tools on the same environment and files. Record failures before changing rules. For a new project, keep the initial loop small with Ruff lint and format checks, `ty check` and pytest. Preserve an existing checker unless migration is in scope.

## Add a rule for a demonstrated failure

Use a known-bad example and a corrected one. Check the rule exists in the project's version. For example, with the project's Ruff on PATH, run this in a disposable copy of an async service to try blocking HTTP and sleep checks alongside the current selection.

```sh
env -u RUFF_OUTPUT_FILE ruff check --no-cache --no-fix --no-fix-only \
  --extend-select ASYNC210,ASYNC251 .
```

Configured fix-only mode can rewrite sources even with `--no-fix`. Keep caches and reports outside the checkout during an assessment. Run the same selection on the real source scope in the copy, excluding deliberately broken examples. Separate rules that already pass from findings that need review. If tightening incrementally, compare individual diagnostics against the base under identical rules. An unchanged total can hide a new failure.

For discarded asyncio tasks try `RUF006`. For blanket suppressions try `PGH003` and `PGH004`, and for stale lint suppressions try `RUF100`. Review each finding before changing behavior. Preserve rule-specific exceptions with a reason.

## Evaluate a type checker migration

Compare the incumbent and proposed checker on representative good and broken code as well as the full source. Include plugin-dependent models and the project's annotation policy. For example, strict mypy rejects a typed function returning the result of an untyped helper. ty can accept that program. Ruff's ANN rules can require annotations but do not enforce every constraint on calls or returned `Any` values.

Keep the incumbent required while gaps remain. Record which check catches each regression, which diagnostics need triage, and any intentional policy change. Measure first and repeat runs separately if speed motivates the change.

See [Ruff rule selection](https://docs.astral.sh/ruff/linter/), [Ruff settings](https://docs.astral.sh/ruff/settings/) and [ty migration guidance](https://docs.astral.sh/ty/coming-from-mypy-or-pyright/).
