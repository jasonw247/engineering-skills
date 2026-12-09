# Skill mechanics

The packaging-specific reference for [writing-for-agents](SKILL.md).

## Discovery and invocation

In this repository, frontmatter holds `name` and `description`, plus `disable-model-invocation: true` for explicit-only skills, and the description stays within 1,024 characters. Describe the job and the conditions that make it relevant; avoid broad trigger words that attract unrelated tasks. A host can expose those metadata first and load the body only when selected.

Preserve the host's supported invocation policy. For Codex, normal implicit selection is the default. In this repository, set `policy.allow_implicit_invocation: false` in `agents/openai.yaml` when a skill's normal workflow adds a deliverable or external effect beyond the request that would select it, such as a handoff file written when the user only paused. Keep implicit selection for assessments, requested workspace edits, and a skill that governs a write the request already names, such as opening a pull request: explicit-only would withhold its checks from the requests that perform the write. In either mode, have the skill tie each write to the user's request or approval, with its target and scope, and stop with the prepared text otherwise. Explicit invocation remains available either way. For explicit-only skills, pair the Codex policy with `disable-model-invocation: true` in SKILL.md for Copilot CLI and Claude Code. Users can still invoke the slash command.

An unavailable skill or a URL does not guarantee executable discovery. For a local shared reference, point directly to its file and include it in the installed package or declare the sibling skill as a registry dependency. Use the host's actual loading mechanism rather than assuming a tool named Skill exists.

## Check selection separately from execution

Before loading the body, compare the name and description with requests that should select the skill and neighboring requests that should not. Include the user's actual language, not just the skill's terminology. After loading it, evaluate whether the agent produces a sufficient result and preserves the task's constraints. These are different failure modes.

Use the actual surrounding catalog when testing collisions. A local metadata exercise does not measure the host's automatic selection rate.

## Splitting and routing

Split when a distinct task needs independent discovery, or when a supporting reference materially reduces the main instruction path. Keep rules needed by every branch in the entrypoint and disclose branch-specific details behind conditional pointers.

A router is useful only when there are enough choices to justify one. A small registry and a bootstrap skill can select and install repository-specific packages; the registry should identify actual local folders, dependencies, and intended use.

Installing interactive skills does not integrate them into a custom harness. Inspect the harness's prompt assembly and execution contract before claiming integration. Non-interactive or read-only pipelines need guidance adapted to the tools and outputs they actually expose.

Before changing discovery or invocation configuration, check the setting against the installed host's own documentation or schema. When that is unavailable, report the host behavior as unverified.
