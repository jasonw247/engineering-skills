# Skill reviews

Each dated folder holds one review pass: its rubric and one JSON record per skill with every round's scores, findings, and author responses.

The tools in `tools/` run the independent reviewer through the Codex CLI. They need an authenticated `codex` and are not run in CI.

```sh
# Where every skill stands
python3 -B evaluations/reviews/tools/review.py status .

# Print a skill's latest round
python3 -B evaluations/reviews/tools/review.py show . <skill>

# Attach author responses, then run the next round
python3 -B evaluations/reviews/tools/review.py respond . <skill> responses.json
REVIEW_JOBS=3 python3 -B evaluations/reviews/tools/review.py run . <skill> [<skill> ...]
```

A responses file is `{"author_scores": {...}, "responses": [{"id": "R1-F3", "response": "fixed" | "fixed in part" | "rejected", "note": "..."}]}`. `run` skips a skill whose latest round has findings without responses.

`codereview.py run <worktree> <record.json>` reviews a branch against `origin/main` in a disposable clone, with the same respond-and-rerun loop.

## State of the 2026-12-06 pass

The reviewer account ran out of quota partway through. Every finding raised so far has a response attached, so the next step for each unfinished skill is another `run`. See the 2026-12-06 paragraph in [validation.md](../validation.md) for where each skill stands.
