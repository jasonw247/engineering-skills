# Predeclared comparison — 2026-11-17

Question: should ASD-STE100 Simplified Technical English govern agent writing in `writing-for-agents`, as a layer, as a replacement, or not at all? Scope covers prose agents write for people and instructions agents write for other agents. Acceptance conditions, facts, and the decision rule are in `expected.json`, written before any trial output existed. `baseline.json` records input, arm, and workspace hashes.

## Arms

| Arm | What the actor receives |
| --- | --- |
| `no-skill` | Request and inputs only. |
| `current` | Frozen copy of `skills/writing-for-agents` at this branch's base (`arms/current/`). |
| `ste-layer` | `current` plus a conditional reference, `references/controlled-english.md`: STE sentence, procedure, and description rules paraphrased without the dictionary, subordinate to the meaning-preservation rules. The description adds "Simplified Technical English (ASD-STE100)". |
| `ste-replace` | The whole skill replaced by a paraphrase of the STE rules (all nine rule sections, strict vocabulary discipline without the dictionary) under the same name and the `ste-layer` description. |
| `ste80` | No skill; workspace `AGENTS.md` with a one-line "about 80% of the way to ASD-STE100" rule, as circulated after Karpathy's October 2026 post. |

No arm ships ASD dictionary text. All STE wording is a local paraphrase.

## Cases

Nine behavioral cases (`expected.json`): four human-facing (code explanation, incident summary, runbook, design note with technical terms), two agent-facing (write release instructions from notes; revise an AGENTS.md draft), and three regressions carried from the existing suite (`llm-cleanup`, `effective-prose`, `ambiguous-sentence`). Routing adds an STE-request positive and keeps existing neighbors (`cases.json`).

## Execution

- Actor: Codex CLI 0.169.0, `gpt-6.1-sol`, high reasoning effort, workspace-write sandbox, web search disabled, temporary `CODEX_HOME` with only a private auth copy, host skill discovery disabled, 420-second timeout. Three repeats per case and arm (135 sessions).
- Downstream: each agent-facing output is placed in a fresh copy of a synthetic workspace (`downstream/release` as `RELEASING.md`, `downstream/repo` as `AGENTS.md`), and a fresh session follows it. Executor: `gpt-5.6-luna`, low effort. The unrevised source notes run three times as a `source` control.
- Hidden checks (`check_downstream.py`) run outside the executor's workspace.

## Pilot (before arm trials)

Unrevised source notes passed every downstream check: once with `gpt-6.1-sol` at low effort, and 3/3 per workspace with `gpt-5.6-luna` at low effort. The downstream stage therefore cannot show a gain from clearer instructions on these tasks; it measures harm, where a rewrite drops or distorts a rule the executor needed. This is reported as a result, not hidden by adding traps after the fact.

## Grading

- Facts: a fresh Claude session (`claude-opus-5-5`, no tools) grades each output against the source and the predeclared facts as kept, lost, or distorted, and lists unsupported additions and hedge changes. It does not see the arm label.
- Readability: per case and repeat, the same grader ranks the five arms' outputs, shuffled and relabeled, for the stated reader, ignoring fact coverage.
- Mechanical: prose word count, sentence count, and mean words per sentence (code blocks and inline code removed); verbatim strings and term retention from `expected.json`.
- The author spot-checks grader decisions on a sample and reports disagreements.

## Limits

One actor model and one executor model; three repeats; synthetic fixtures written by the author, who also wrote the arms. The grader is a model, from a different family than the actor. No human non-native reader is measured. Results do not establish production effects.

## Retention

Absolute home-directory paths in retained prompts, commands, traces, and final messages were replaced with `~`, and the local account name in listings with `user`, after grading. No other retained bytes were edited. Temporary authentication copies were deleted with their sessions and are not retained. Raw session traces (`trace.jsonl`) and stderr logs are excluded from version control to keep the record small; each session's prompt, command, execution metadata, final message, and workspace artifacts are committed, and these are the inputs to grading and downstream checks.
