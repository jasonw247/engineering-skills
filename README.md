# Engineering skills for coding agents

Thirty self-contained `SKILL.md` packages for software engineering tasks: reviewing diffs, setting up verification for agent-written changes, writing Rust and async Python services, building terminal UIs, diagnosing retrieval loss, auditing agent harnesses, and preparing commits, issues, and session handoffs. Each folder under [`skills/`](skills/) works on its own: standard `SKILL.md` frontmatter, relative links only, and no runtime dependencies, so any harness that loads skill folders (for example `.agents/skills/` or `.claude/skills/`) can use it.

## What sets these skills apart

- **Focused on traps that pass naive builds.** Capable models already know language syntax and common workflows. Most `SKILL.md` files run 30 to 80 lines (loading deeper references only when relevant) and targets bugs that survive happy-path tests: `asyncio.create_task` weak references getting garbage-collected mid-`await`, `let _ = guard;` dropping a Rust guard immediately, terminal `Release` key events firing actions twice, or `Closes #N` misfiring on stacked pull requests.
- **Conservative with your repo and Git state.** Review and audit skills stay read-only unless you ask for fixes. Setup skills (`python-project-setup`, `rust-project-setup`) inspect existing package managers, linters, and compiler versions before touching configuration. GitHub skills draft text without pushing or opening PRs unasked, omit AI and tool `Co-Authored-By` trailers, and preserve human DCO sign-offs.
- **Portable folders with optional SHA-256 locking.** Copy any skill directory by hand, or use [`bootstrap.py`](skills/bootstrap-repo/scripts/bootstrap.py) (Python 3.9+ standard library) to preview changes, pull in required sibling skills, record file hashes in `skills.lock.json`, and block overwrites if a managed file has local edits.
- **Evaluation suites that report limits and null results.** Every package has routing and behavioral test cases under [`evaluations/`](evaluations/). Suites where earlier fixtures informed edits separate `training` calibration cases from uncontaminated `held-out` checks, pin run records to exact file hashes, and publish flat comparisons plainly—including [`technical-document-review` 0.1.1 matching an unassisted baseline 12/12](evaluations/technical-document-review/runs/2026-10-29/report.md) at higher token use.

## Quick start

### Install with `bootstrap.py` (locked, preview-first)

Preview an installation from a local checkout (writes nothing; Python 3.9+ stdlib only):

```sh
python3 skills/bootstrap-repo/scripts/bootstrap.py --target ../your-repository --profile engineering
```

Apply once the preview shows no conflicts:

```sh
python3 skills/bootstrap-repo/scripts/bootstrap.py --target ../your-repository --profile engineering --apply
```

Common install patterns:

- **Pick specific skills:** omit `--profile` or layer extras onto one:
  ```sh
  python3 skills/bootstrap-repo/scripts/bootstrap.py --target ../your-repository --skill code-review --skill rust-idioms --apply
  ```
- **Claude Code or shared host directories:** `--target` writes to `<repo>/.agents/` (`skills/` + `skills.lock.json`). Use `--host <dir>` to write `<dir>/skills/` and `<dir>/skills.lock.json` directly—for example `--host ../your-repository/.claude` or `--host ~/.codex`:
  ```sh
  python3 skills/bootstrap-repo/scripts/bootstrap.py --host ../your-repository/.claude --profile engineering --apply
  ```
- **Inspect available profiles and metadata:** run `python3 skills/bootstrap-repo/scripts/bootstrap.py --list` or read [`registry.json`](skills/bootstrap-repo/references/registry.json). Inside this checkout, `.agents/skills/bootstrap-repo` also exposes `$bootstrap-repo` directly. It is a Git symlink, so on Windows clones without `core.symlinks` enabled it checks out as a text file; run the script by its `skills/` path instead.

### Set up a user account for Claude Code, Codex, and Copilot CLI

`tools/global_setup.py` gives every host on one machine the same instructions and the same locked skills. It previews unless you pass `--apply`:

```sh
python3 tools/global_setup.py                             # preview: writes nothing
python3 tools/global_setup.py --apply
python3 tools/global_setup.py --apply --expect-plan <plan>   # apply only if nothing changed since that preview
```

- **Instructions:** `~/.agents/AGENTS.md` is created once from [`tools/global-AGENTS.md`](tools/global-AGENTS.md) and is yours to edit. Codex and Copilot CLI get a symlink to it (`~/.codex/AGENTS.md`, `~/.copilot/copilot-instructions.md`). Claude Code gets a `~/.claude/CLAUDE.md` holding the one line `@~/.agents/AGENTS.md`. Fresh installs include test design in the shared instructions. On existing installs, merge the paragraph beginning “Before writing a test” from the starter into your active instructions if missing. Updating locked skills alone leaves your instructions untouched.
- **Skills:** the skills named in the manifest, and their dependencies, are installed by `bootstrap.py --host` into `~/.agents/skills/`, which Codex and Copilot CLI read. Claude Code reads only `~/.claude/skills/`, so it gets its own copy of the same packages. Each catalog has its own hash lock, so an update stops at a package you edited. A run limited to Claude Code leaves the packages in `~/.agents/skills/` alone, and a catalog that is already current is not rewritten.
- **What it never does:** apart from installing and updating lock-managed packages, the tool only creates entries that are missing. It does not edit, replace, or delete a file or link, it removes no package, and it keeps no state. An entry that already has the exact target wiring (a symlink to `~/.agents/AGENTS.md`, or a `CLAUDE.md` holding solely the one import line) is reported as `ok`; `ok` describes the current wiring and carries no creation history. Any other existing `CLAUDE.md` or instructions file is left untouched and reported as `kept`, with the line to add or link to make, even if it already imports `~/.agents/AGENTS.md` alongside other text. It reports a conflict, and writes nothing, when `~/.agents` or a host directory is a symlink or overlaps the checkout.
- **Which skill folders it manages:** every package recorded in a catalog's `skills.lock.json`, including one installed separately with `bootstrap.py --host`. A folder you copied in by hand is left alone unless it carries the name of a manifest skill or of one of their dependencies: with identical files it is adopted into the lock (`adopt-identical` in the preview) and is updated from then on; with different files it is a conflict.
- **Changing the setup:** copy [`tools/global-setup.json`](tools/global-setup.json) anywhere, edit its `skills` or `hosts`, and pass it with `--manifest`. Rerun after pulling this repository to update the locked skills. Adding a name installs it. Removing a name keeps the package and lists it under `not_in_manifest`: to drop it, delete its folder from each catalog's `skills/` directory and its record from that catalog's `skills.lock.json`, keeping any package another record lists as a dependency.
- **Hosts:** a host whose directory does not exist is skipped unless you name it with `--host <name>`, which also limits the run to the hosts you name.
- **Another machine:** clone this repository there and run the same command with the same manifest. To carry your instructions too, keep `~/.agents/AGENTS.md` in your dotfiles.
- **Interrupted apply:** if an apply is killed inside `bootstrap.py`, that catalog may be left with a `.engineering-skills.lock` marker or a `.engineering-skills-stage-*` directory that blocks later runs. Follow the [recovery steps](skills/bootstrap-repo/references/recovery.md) before rerunning rather than deleting staging.
- **Undoing it:** the tool has no removal command and tracks no creation history (`ok` reports current wiring, not who created the file). Check which entries were listed as `create` in the preview you applied, delete only entries you know the setup tool created or independently want removed, and remove packages as described under "Changing the setup".

The tool covers user-level setup only. Use `bootstrap.py --target` for a repository's own catalog. Host plugins and hooks are outside its scope, and it does not support Windows.

### Copy folders directly

Every package under `skills/<name>/` is a plain directory with no build step. Copy `skills/<name>/` into `.agents/skills/` or `.claude/skills/`. Only three skills depend on a sibling folder, which you must copy too: `tdd` requires `codebase-design`, `retro` requires `writing-for-agents`, and `github-issues` requires `change-sequencing`.

### Set a personal response style

Install either skill independently, or install both into your personal host directory. For Claude Code, preview with the command below and append `--apply` to install. For Codex, use `--host ~/.codex`. For a Copilot CLI-only install, use `--host ~/.copilot`. If you use the shared account setup above, add the two skills to your manifest and use its shared catalog. Customize these paths for your host configuration.

```sh
python3 skills/bootstrap-repo/scripts/bootstrap.py --host ~/.claude --skill i-have-adhd --skill show-me
```

For ADHD style in each new Claude Code conversation, add the following line to your personal `~/.claude/CLAUDE.md`. Copy it as plain text so Claude expands the import. For a custom install directory, adjust the import path relative to this instruction file or use an absolute path. [Claude Code instruction imports](https://code.claude.com/docs/en/memory#import-additional-files)

```text
@skills/i-have-adhd/SKILL.md
```

For Codex, add this sentence to your personal `~/.codex/AGENTS.md`, adjusting the path for a custom installation: “At the start of each conversation, read ~/.codex/skills/i-have-adhd/SKILL.md and use that response style until I request normal mode.”

**Copilot CLI.** For a personal install under `~/.copilot/skills`, add these lines to `~/.copilot/copilot-instructions.md`. Replace any previous copy of the ADHD rules and keep your other instructions. The relative import loads the full installed skill at startup and follows future package updates. [Copilot file references](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-custom-instructions#referencing-other-files)

```text
Use the following response style by default in every new conversation. “Normal mode” suspends it for the current conversation.

@skills/i-have-adhd/SKILL.md
```

With the shared account setup, the Copilot instruction file is a symlink and the skills live in `~/.agents/skills`. In the linked `~/.agents/AGENTS.md`, ask the agent to read the actual path at startup: “At the start of each conversation, read ~/.agents/skills/i-have-adhd/SKILL.md and apply it until I request normal mode.” This setup needs file-read access. Copilot's native imports are relative to its instructions directory; absolute and home-relative import directives are unsupported.

Both skills remain available as slash commands in Copilot CLI. The same explicit-only policy applies to `handoff`, `retro`, and `bootstrap-repo`. Inspect your installed skills with `copilot skill list`. On an existing setup, check the listed skill paths with `copilot skill list --json`. Update the catalog already in use. Copilot gives `~/.copilot/skills` priority over `~/.agents/skills` for duplicate names. Preview changes first. If bootstrap detects a locally edited skill, save your edits separately and follow the [installer recovery guidance](skills/bootstrap-repo/references/recovery.md).

For one conversation, invoke `/i-have-adhd` in Claude Code or `$i-have-adhd` in Codex. Say “normal mode” to suspend it. For everyday answers, ADHD mode adds a small snippet when it helps. Use `/show-me` or `$show-me` when you want to follow a code path in depth across files for one answer. The walkthrough preserves the current style setting. Both packages are optional in the engineering profile.

## Skill catalog

### Code review, testing, and design

| Skill | Use when | Key boundary |
| --- | --- | --- |
| [`code-review`](skills/code-review/SKILL.md) | Checking whether a diff or PR meets the issue, reviewing defects, compatibility and cost, or re-reviewing fixes. | Read-only unless fixes or cleanup are authorized; accounts for requirement evidence and stacked-change provenance; tracks `Resolved` / `Withdrawn` / `Open` IDs. Supports [assessment followed by authorized improvements](skills/code-review/references/assess-then-improve.md). |
| [`adversarial-review`](skills/adversarial-review/SKILL.md) | Run bounded independent review and repair rounds. | Explicit invocation only. Requires an authorized second model and agreement on the checked final version. |
| [`diff-simplification`](skills/diff-simplification/SKILL.md) | Removing avoidable complexity, including added tests that other kept tests cover, in an implemented change's task-owned hunks while preserving behavior. | Post-implementation only (never planning or read-only review); treats no-op as valid; leaves concurrent dirty hunks alone. |
| [`diagnosing-bugs`](skills/diagnosing-bugs/SKILL.md) | Isolating non-obvious bugs or performance regressions with red-capable repros and tagged probes. | Redacts credentials in captured output; strips `[DEBUG-...]` probes before finishing. |
| [`tdd`](skills/tdd/SKILL.md) | Building features or fixes in vertical red-green-refactor slices against stable behavioral seams (`codebase-design`), when test-first work is requested. | Confirms the test fails for the expected reason first; avoids tautological and mock-choreography tests. Optional: not preloaded by any profile. |
| [`verification-harness`](skills/verification-harness/SKILL.md) | Setting up or strengthening the checks agents run on their changes: one fast verify entrypoint, end-to-end drivers, property and differential oracles, mutation checks on tests, and flaky-test policy. | Builds checks in the repository rather than adding testing prose to instructions, and only when asked to set up or change checks; shows each new check failing on a known-bad example and passing on a known-good one. |
| [`codebase-design`](skills/codebase-design/SKILL.md) | Evaluating module depth (interface complexity vs hidden behavior), pass-through layers, temporal splits, and seams. | Keeps repository terminology and justified security or resource seams; avoids false-depth mega-methods. |
| [`domain-modeling`](skills/domain-modeling/SKILL.md) | Aligning ambiguous domain terms across code and glossaries, or recording architecture decision records (ADRs). | Uses existing glossary/ADR paths first and confirms before creating `GLOSSARY.md` or `docs/adr/` unless the request names the file and path. |

### Languages, services, and terminal UIs

| Skill | Use when | Key boundary |
| --- | --- | --- |
| [`python-project-setup`](skills/python-project-setup/SKILL.md) | Initializing, repairing, or modernizing `pyproject.toml`, `src/` layout, PEP 735 dependency groups, and wheel checks. | Keeps existing project tools; verifies built wheels from outside the checkout; skips packaging churn on routine edits. |
| [`python-service-engineering`](skills/python-service-engineering/SKILL.md) | Implementing or diagnosing `asyncio` lifetimes, admission backpressure, `TaskGroup` cancellation, and boundary validation. | Scoped to service concurrency, resource ownership, and trust boundaries rather than pure-Python helpers or packaging. |
| [`rust-project-setup`](skills/rust-project-setup/SKILL.md) | Configuring or ratcheting `rust-toolchain.toml`, `[workspace.lints]`, `cargo-deny`, `nextest` + doctests, and CI gates. | Keeps existing tools; checks version-gated Cargo settings against installed `rustc -V` and `cargo -V`. |
| [`rust-idioms`](skills/rust-idioms/SKILL.md) | Shaping Rust parameter types, constructors, errors, `Drop` guards, `#[non_exhaustive]`, patterns, and C FFI. | Leaves mechanical lints to Clippy; flags review findings only when they carry concrete consequences. |
| [`tui-best-practices`](skills/tui-best-practices/SKILL.md) | Building or reviewing interactive terminal UIs: raw-mode panic cleanup, key-event filtering, cell widths, and piped output. | Scoped to interactive terminal apps rather than non-interactive CLI flag parsing, web apps, or desktop GUIs. |

### Git, GitHub, and session continuity

| Skill | Use when | Key boundary |
| --- | --- | --- |
| [`change-sequencing`](skills/change-sequencing/SKILL.md) | Deciding whether and how to split a feature, refactor, or expand/contract migration into stacked PRs. | Recommends a single PR when a change is already coherent; never pushes or opens PRs without approval. |
| [`github-pr`](skills/github-pr/SKILL.md) | Writing commit messages, PR titles, and PR descriptions that match repo conventions without AI attribution. | Repo rules and commit history override Conventional Commits; preserves human DCO sign-offs; drafting writes nothing. |
| [`resolve-pr-feedback`](skills/resolve-pr-feedback/SKILL.md) | Address existing GitHub review feedback on one or more PRs. | Explicit invocation only. Tracks each thread through verified fixes and automated re-review. Merge requires explicit opt-in. |
| [`github-issues`](skills/github-issues/SKILL.md) | Drafting, sizing, and filing issues or sub-issues, and reconciling linked issues after a PR merges (`change-sequencing`). | Treats ~500 changed lines as a split-check prompt rather than a hard cap; every GitHub write requires approval. |
| [`handoff`](skills/handoff/SKILL.md) | Writing a disk-verified continuation brief with Git state, settled decisions, ruled-out dead ends, and next steps. | Uses a requested path or the repository's convention first, then `<git-common-dir>/handoffs/` so worktrees share it without dirtying `git status`; redacts secrets. |
| [`retro`](skills/retro/SKILL.md) | Tracing session friction to its earliest wrong turn and converting recurring mistakes into scripts, lints, or concise docs (`writing-for-agents`). | Prefers failing-first deterministic checks over adding prose rules to `AGENTS.md`; respects log-retention rules. |

### Agents and retrieval systems

| Skill | Use when | Key boundary |
| --- | --- | --- |
| [`agent-workflow-engineering`](skills/agent-workflow-engineering/SKILL.md) | Designing agent control flow, state ownership, scoped idempotency keys, human approvals, and remote-effect crash recovery. | Uses plain functions for simple calls; never claims `exactly-once` external mutations without a cooperating provider mechanism. |
| [`agent-harness-audit`](skills/agent-harness-audit/SKILL.md) | Auditing a coding-agent harness's tool schemas, per-turn prompt overhead, prefix caching, background commands, and compaction. | Measures from source code and captured wire payloads; verifies harness changes with multi-run task experiments. |
| [`rag-engineering`](skills/rag-engineering/SKILL.md) | Building lexical/hybrid baselines, tracing stage-by-stage retrieval or packing loss, and enforcing metadata/ACL contracts. | Locates the earliest failing pipeline stage before adding rerankers, new embeddings, or graph layers, and fixes it when a fix is requested. |
| [`rag-evaluation`](skills/rag-evaluation/SKILL.md) | Designing protocols, running executable benchmarks, or auditing confounded RAG comparisons and multi-set rubrics. | Separates `Design`, `Run`, and `Assess`; keeps abstentions out of claim-precision denominators; never extrapolates toy fixtures to production. |

### Technical writing and catalog management

| Skill | Use when | Key boundary |
| --- | --- | --- |
| [`i-have-adhd`](skills/i-have-adhd/SKILL.md) | You want focused replies, visible progress, and small code examples when they clarify a change. | Personal conversation preference. Preserves requested deliverable formats. |
| [`show-me`](skills/show-me/SKILL.md) | You want a visual walkthrough of code, architecture, or a diff. | One answer. Grounds diagrams in source and marks unknown connections. |
| [`writing-for-agents`](skills/writing-for-agents/SKILL.md) | Drafting or auditing `SKILL.md` / `AGENTS.md` triggers and instructions, or stripping LLM-isms and tightening technical prose. | Preserves exact facts, units, modal strength, and prohibitions while revising prose. |
| [`document-authorship`](skills/document-authorship/SKILL.md) | Drafting, restructuring, editing, reviewing and summarizing technical or strategic documents. | Preserves evidence and commitment status across audiences. Includes [cross-team proposal guidance](skills/document-authorship/references/technical-proposals.md) and a [review rubric](skills/document-authorship/references/review-rubric.md). Independent of rendering. |
| [`presentation`](skills/presentation/SKILL.md) | Creating editable PowerPoint decks, updating templates, or critiquing slides. | Optional with `--skill presentation`. Critique stays read-only. Task-specific guides cover narrative, visual design and reusable PowerPoint layouts. File and render checks use available host tools. |
| [`technical-document-review`](skills/technical-document-review/SKILL.md) | Assessing, editing, or reassessing specs and engineering reports for factual, math, citation, and contract accuracy. | Read-only in `Assess` and `Reassess`; keeps protected sections byte-for-byte intact; saving edits never authorizes publishing. |
| [`bootstrap-repo`](skills/bootstrap-repo/SKILL.md) | Previewing, installing, or upgrading curated skill profiles and locked catalogs in a repository or host directory. | Explicit-only. Previews before `--apply`; refuses symlinked destinations, differing unmanaged same-name folders, and local edits; reports an interrupted install instead of treating it as an edit. |

## Profiles, roles, and catalog upgrades

- **Profiles:** `--profile engineering` installs six general-purpose skills (`writing-for-agents`, `retro`, `handoff`, `diagnosing-bugs`, `codebase-design`, `domain-modeling`). `--profile agent-harness` installs the first five for harness development. Layer domain skills on top with `--skill <name>`. `tdd` is optional in both profiles: it applies when test-first work is requested, and harnesses that inject skills into every implementation turn should leave it out unless a matched comparison supports it (see [agent harness integration](skills/bootstrap-repo/references/agent-harness.md#implementation-and-independent-review)).
- **Actor and reviewer separation:** `skills.lock.json` tags each package with advisory `roles` (`actor`, `reviewer`) and `cues` ([v1 lock format](skills/bootstrap-repo/references/lock-format.md)). When running separate implementation and review turns, pair `code-review` (`reviewer`, withholding the implementer's internal plan) with optional `diff-simplification` (`actor` post-implementation pass) using the [harness integration guide](skills/bootstrap-repo/references/agent-harness.md#implementation-and-independent-review) and [compact implementation contract](skills/bootstrap-repo/references/implementation-quality.md).
- **Safe upgrades:** project catalogs (`<repo>/.agents/`) take precedence over host catalogs (`--host`) for matching skill names, so refresh project catalogs explicitly when rolling out updates ([upgrade notes](skills/bootstrap-repo/references/agent-harness.md#updating-pinned-catalogs)). Legacy `skill-repo.lock.json` files migrate atomically to `skills.lock.json`.

## Evaluations and local checks

- `skills/<name>/`: deployable package (`SKILL.md`, optional `references/`, `scripts/`, `agents/openai.yaml`, `LICENSE`, `LICENSE-<upstream>`).
- `evaluations/<name>/`: `cases.json` routing and completion specifications, synthetic `fixtures/`, and retained `runs/` snapshots.

See the [evaluation procedure](evaluations/README.md) and [validation record](evaluations/validation.md). Packaging checks verify frontmatter, registry metadata, and relative link containment; forward behavioral trials record task outcomes only at their tested file hashes. Establishing a causal gain over an unassisted agent requires matched baseline comparisons on held-out tasks.

Run the installer, lock-format, and package-integrity test suite plus snapshot verification locally:

```sh
python3 -m unittest discover -s evaluations/bootstrap-repo -p 'test_*.py' -v
python3 evaluations/technical-document-review/check_results.py evaluations/technical-document-review/runs/2026-10-29
```

## Provenance and license

[MIT](LICENSE). The `i-have-adhd` and `show-me` folders each carry their original upstream MIT license. Seven packages adapted from [`mattpocock/skills`](https://github.com/mattpocock/skills) retain their package-level `LICENSE` files and upstream copyright notices, and the two packages that restructure [`MiniMax-AI/mcode-stack`](https://github.com/MiniMax-AI/mcode-stack) checklists ship its MIT notice as `LICENSE-mcode-stack`; [UPSTREAM.md](UPSTREAM.md) documents all adapted packages and open-source prior art.
