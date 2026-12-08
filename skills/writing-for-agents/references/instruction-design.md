# Instruction design

Read this before writing or reviewing agent instructions: a skill, a stage prompt, `AGENTS.md`, or `CLAUDE.md`. The prose rules stay in [SKILL.md](../SKILL.md).

## Make the guidance discoverable

A skill description or a conditional link must identify both the job and when to use it. The agent must be able to select it before reading its body. Include the distinct tasks it handles and a boundary for likely neighboring tasks. Use recognizable task language; compressing a trigger into a clever label can obscure its meaning.

For a reference link, state the condition and use a descriptive label: `For uncertain remote write outcomes, read [recovery](recovery.md).` Check that the target is available in the installed package or actual environment. Material with no usable pointer may never be read.

Judge selection wording against realistic positive and negative requests, including informal paraphrases. A description review can identify likely misses and collisions; actual activation reliability requires trials with the host and catalog in use.

## Supply enough to execute

An instruction document should let the agent determine the next action and recognize completion. Include what the task needs:

- **Scope and inputs:** what to change or inspect, required artifacts, and how to obtain missing context.
- **Decisions and actions:** the constraints, ordering, or decision rules that change how the work proceeds. Use ordered steps when order matters; reference guidance can stand alone.
- **Completion and evidence:** the observable result and checks needed to support it. Replace “understand the system” with an outcome such as “trace the request from entry point to persistent write and identify the owner of retries.”
- **Failure handling:** what to do when a prerequisite, tool, or source is missing, where that is a realistic obstacle. Keep any stopping rule proportional to the consequences.
- **Deliverable:** the artifact or report the requester should receive, including material unresolved issues.

These are sufficiency checks, not required headings for every document. Spend instruction space on concrete domain traps, non-obvious edge cases, and verifiable defaults that a capable model misses on its own rather than restating textbook basics or padding sections with defensive scope disclaimers. Include examples when they resolve a likely ambiguity. More demanding adjectives such as “relentless” do not substitute for a verifiable outcome.

State desired behavior directly. Use explicit prohibitions when they express a real boundary, and pair them with the appropriate next action when useful. Treat claims about model attention, negation, or keyword effects as hypotheses to test rather than universal laws.

## Organize and prune

Keep purpose, shared constraints, and the main action path in the entrypoint. Move substantial guidance needed only for a particular task into a linked reference, with its reading condition beside the link. A short, coherent skill can remain one file. Split into separate skills when the jobs need independent discovery.

Keep a concept's definition, rule, example, and exception together. Give each maintained rule one authoritative home. Prefer existing project configuration and commands over restating facts the agent can cheaply inspect; document the conventions, reasons, and pitfalls those sources omit.

Remove repetition, stale instructions, and generic advice that does not change decisions. Preserve enough explanation for the next agent to apply the rule correctly. Optimize for reliable execution and maintenance rather than the fewest tokens.
