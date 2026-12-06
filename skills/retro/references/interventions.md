# Interventions

Use when the user had to step into the agent's work repeatedly. Respect repository retention rules and keep raw session transcripts out of tracked files.

## Classify each intervention

An intervention is an action the user had to take inside work the agent could have completed on its own. Recurring interventions mark a missing check, pointer, or trigger.

| Role | What the user did | Typical signs |
| --- | --- | --- |
| Retry | Prompted the agent to continue after a stall or recoverable error | "Try again", "keep going" |
| Judge | Evaluated output quality because no check existed | "Too verbose", "Did you run the integration test?" |
| Approve | Unblocked a routine step the agent paused on unnecessarily | "Yes, run the local tests" |
| Carry | Supplied context already present in the repo or docs | "Check the migration script in `db/`", "Use `uv run`" |
| Trigger | Manually kicked off the same recurring chore across sessions | Identical opening prompts across runs |
| Stand in | Ran a command, copied files, or inspected state the agent could reach | Pasting local command output the agent could run itself |

Record each recurring intervention with its role, a one-line summary of what happened, and its root cause.

## Fixes specific to interventions

State the outcome wanted and the deterministic signal (exit code, lint, schema check, diff size) that can verify it without human grading. Choose the remedy with the table in step 3 of the skill, so the same root cause gets the same fix whether a diff or a user's correction revealed it. These cases are not in that table:

- A stale instruction or broken configuration caused the stall: delete or repair it before adding anything.
- The user started the same chore by hand across sessions: automate the trigger with a git hook, CI job, or scheduled task.
- The same multi-step workflow recurred across sessions (typically three or more times) and does not belong in always-loaded instructions: create a skill.
- The pattern spans several repositories: update global user instructions. Otherwise keep the fix in the repository.
- The gap came from an underspecified request, such as an unstated target branch or output constraint: change how the task is requested.

An approval the repository or the user requires is not friction. Classify a pause as Approve only when no rule called for it.

## Verify improvement

Track whether the intervention stops recurring and whether output quality held. Fewer interventions with worse output is a regression, not an improvement.

Adapted and reworded from `lifting-loops` in [MiniMax-AI/mcode-stack](https://github.com/MiniMax-AI/mcode-stack/tree/d520b2b7e864b08ddd62fa3b79c95ec79ec6c2e0/stacks/jiachen/skills/lifting-loops) (MIT, inspected 2026-11-10). Cross-tool transcript scanning, private ledgers, proposal files, and memory cleanup were omitted.
