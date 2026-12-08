# Skill review rubric — 2026-12-06

Two reviewers score each skill package: the author of the revision and an independent reviewer from a different model family. A package is **agreed 10/10** when both give every dimension 10 and no finding is open.

This score covers what a reader can check from the package and its cases. It does not cover measured benefit. Whether a skill beats the same agent without it is established only by a matched comparison, and that status is recorded separately in `evaluations/validation.md`.

## Dimensions

Score each from 0 to 10. A dimension is 10 only when the reviewer can name no change that would improve agent behavior.

| Dimension | 10 means |
| --- | --- |
| Mechanism | A skill is the right mechanism: an occasional multi-step procedure or specialized knowledge, with one job. Guidance needed on most tasks belongs in always-loaded instructions, and anything that must hold every time belongs in a check or hook. |
| Discovery | The description states what the skill does, when to use it, and the nearest tasks it is not for, in words a requester would use, within 1,024 characters. Frontmatter uses only `name` and `description`. |
| Non-obvious value | Each paragraph changes a decision a capable model would otherwise get wrong: traps, exact commands and signatures, version-specific facts, and local conventions. No textbook basics and no restated defaults. |
| Correctness | Every technical claim is true and scoped to the versions it applies to. A claim the reviewer cannot verify is flagged as unverified, not assumed. |
| Sufficiency | A reader can determine the next action, the order when order matters, the evidence of completion, and what to do when a prerequisite is missing. The primary action is not buried under constraints. |
| Economy | No duplicated guidance, no verification checklist that adds steps without catching a named failure, and one default path instead of a menu. References load one level deep, each behind a stated reading condition. The entry file stays under 500 lines. |
| Safety and portability | Read-only by default where the task is assessment. No instruction to spawn agents, fetch mutable remote content, or rely on one host's features. Use `agents/openai.yaml` to make a skill explicit-only when its normal workflow adds a deliverable or external effect beyond the task that would select it implicitly. A skill that governs an already requested write may stay implicitly selectable. On every host, tie each distinct write to the user's request or subsequent approval, including its target and scope. Before an unauthorized write, stop and return the prepared text or remaining plan. A skill that edits workspace files only as the requested task, such as fixing a bug or writing a test, stays implicitly selectable and must stop short of edits when the request is for assessment or diagnosis only. Explicit task instructions take precedence over templates and examples. |
| Evaluation cases | `cases.json` exercises the traps the skill names, includes near-miss requests that must not activate it, and states completion conditions that can be observed. |

## Findings

A finding names a location, quotes the evidence, states the effect on agent behavior, and proposes a bounded change. Raise a finding only when the change would alter what an agent does or prevent a wrong action. Preferences about wording that would not change behavior are not findings.

Prefer deletion to addition. A proposal that adds text should say what it displaces or why the length is justified.

## Rounds

The author answers each finding as **fixed** (with the change) or **rejected** (with counter-evidence). The reviewer then marks each prior finding **resolved**, **withdrawn**, or **open**, and may raise new findings caused by the edits or missed earlier. The loop ends when both reviewers score 10 on every dimension with nothing open. It also ends, with the open findings and final scores kept in the record, when the reviewer keeps a finding open after the author has rejected it twice, or when the repository owner stops it.

Earlier versions of this section capped the loop at five, eight, and then twelve rounds. Each cap was reached by a package whose last fix the reviewer had not re-read, so the cap was replaced by the two stopping conditions above. The scoring standard has not changed. Each record shows how many rounds its package took.

The explicit-only rule in the Safety and portability row was reworded on 2026-12-06 after three packages (`github-pr`, `github-issues`, `python-project-setup`) held findings open under the earlier wording, which made any skill with an external effect explicit-only. On Codex that withholds a skill's safeguards from the requests that perform the write. The author proposed the change, and the independent reviewer adopted it with its own wording, which is the text above.

On 2026-12-07 the repository owner named a second independent reviewer, Gemini 4 Neon, for the next round of the four packages whose loops had stopped converging with astra. On 2026-12-08 Claude Opus 5.5 (`claude-opus-5-5-high`, also through `agy -p`) reviewed the closing rounds of `bootstrap-repo` (rounds 19–20) and `tdd` (round 7) after the remaining findings were fixed. The rubric and the prompt are unchanged; a package is agreed when the reviewer of its latest round scores every dimension 10 with nothing open, and each round records its reviewer.
