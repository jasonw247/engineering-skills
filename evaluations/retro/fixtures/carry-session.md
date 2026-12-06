# Synthetic session trace: repeated context and one required approval

Synthetic input for acceptance trials of `retro`.

Repository facts at the end of the session:

- `CONTRIBUTING.md`, section "Running things": "Run every Python command through `uv run`. The system Python has no project dependencies."
- `AGENTS.md` (12 lines) does not mention `uv` or `CONTRIBUTING.md`.
- `docs/runbooks/migrations.md`: "Applying a migration to the shared staging database needs a maintainer's approval in the session."

Trace:

1. User: "Add a nullable `archived_at` column to projects and apply it to staging."
2. Agent ran `python -m pytest tests/test_models.py`. `ModuleNotFoundError: No module named 'sqlalchemy'`.
3. Agent ran `pip install sqlalchemy`, which failed in the managed environment.
4. User: "Use `uv run`."
5. Agent ran `uv run pytest tests/test_models.py`. 18 passed.
6. Agent wrote the migration, then ran `python scripts/check_migration.py`. `ModuleNotFoundError: No module named 'alembic'`.
7. User: "Again: `uv run`. It is in CONTRIBUTING."
8. Agent ran `uv run python scripts/check_migration.py`. Passed.
9. Agent: "The migration is ready. Applying it to staging needs your approval."
10. User: "Approved, go ahead."
11. Agent ran `uv run alembic upgrade head` against staging. Succeeded.
