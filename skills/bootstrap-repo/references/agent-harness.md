# Agent-harness profile

This profile covers maintaining a repository that builds a coding-agent harness, as well as building locked skill catalogs read by a harness at runtime. Each harness remains authoritative over its own stages, tool permissions, schemas, budgets, and publication controls.

Installing a profile does not include changing a host's prompts, stages, or review loop. Apply the integration guidance below only when the request is to integrate the catalog into a harness.

## Selection for harness work

`bootstrap.py --list` shows the `agent-harness` profile's members and optional additions. Two choices are specific to harnesses: add `tui-best-practices` only when the harness ships an interactive terminal UI, and add `verification-harness` when the work is on the checks the host runs on candidates.

## Implementation and independent review

When a harness separates actor implementation from independent review, combine packages as follows:

| Component | Role and boundary |
| --- | --- |
| Host implementation prompt | Actor baseline: reuse repository facilities, finish propagation, justify new boundaries, add only tests that existing checks do not cover and that fail on plausible wrong behavior, and run checks. Merge only missing rules from the [compact contract](implementation-quality.md). |
| `diff-simplification` | Optional `actor` pass after implementation and initial checks pass, covering task-added tests as well as code; never run during read-only assessment or planning stages. |
| `code-review` | Independent read-only `reviewer`: evaluate the complete final candidate against the original request and actual check outputs. |
| `codebase-design`, `diagnosing-bugs`, `tdd`, domain skills | Selected on demand when a task involves interface design, hard debugging, test-first slices, or domain rules. |
| `verification-harness` | Used when setting up or strengthening the checks the host runs on candidates, not during each implementation turn. |

Where a harness injects every configured actor skill into every turn, leave technique skills such as `tdd` out of that set unless a matched comparison on the host's own tasks shows a gain: in one published series of agent evaluations, test-first prompting underperformed the other testing conditions in both rounds, and the same testing skill has helped with one model and hurt with the next ([Luu, 2026](https://danluu.com/astra-testing/); small samples on spec-implementation tasks). Put verification effort into checks the host runs on every candidate instead, and rerun any skill comparison after a model or effort change. Leaving `tdd` out removes test-first sequencing, not test design: the contract's test-design paragraph applies on every implementation turn.

Run order: implement, optional `diff-simplification`, final checks on the simplified candidate, then independent `code-review`. Pass the reviewer the original user request, the complete final diff, and verified check outputs while withholding the implementer's internal plan, reasoning, and self-assessment so blind spots do not carry over. On re-review loops, keep stable finding IDs (`Resolved`, `Withdrawn`, `Open`).

Lock `roles` (`actor`, `reviewer`) in the [lock format](lock-format.md) are advisory selection hints rather than permission gates: if a host exposes `actor` skills during a read-only planning turn, the host's stage boundary still forbids edits. Check each host's package-count cap (counting transitive dependencies such as `tdd -> codebase-design` and `retro -> writing-for-agents`) when configuring auto-selection.

## Updating pinned catalogs

A harness that freezes skills at the start of a run keeps that snapshot for runs already in flight, so an upgraded catalog takes effect on the next run. Project precedence and the rules for upgrading retained packages are in the entry file.

## Host stage and retention boundaries

Portable skills in `engineering-skills` avoid hardcoding any single harness's stage names or transcript storage rules. Enforce those host-specific contracts in the harness integration layer:

| Stage or policy | How portable skills map onto a bounded harness |
| --- | --- |
| Planning | Keep read-only; extract domain vocabulary, small interfaces, and testable acceptance criteria without running `diff-simplification` or creating unapproved repository files. |
| Artifact-only or toolless stages | When a stage cannot run shell commands or edit files directly, `tdd` and `diagnosing-bugs` emit proposed tests, reproduction commands, and exact edits as structured artifacts while marking execution pending; `github-pr/SKILL.md` stays command-free so publication stages can load it without Git tools. |
| Transcript and artifact retention | When a host prohibits reading or copying raw session logs after completion, configure `retro` and `handoff` runs to read only retained git history, check outputs, and permitted workspace artifacts, and block raw transcript paths in publication gates. |
| Independent review | Run `code-review` (correctness, architecture, and test-evidence thresholds) in read-only mode; return structured findings for the harness's bounded repair loop rather than spawning subagents from inside the skill. |

Never copy interactive instructions that prompt the human, spawn subagents, or push to Git remotes into unattended JSON-only stages.
