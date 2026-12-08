---
name: writing-for-agents
description: Write or review agent instructions, skills, stage prompts, AGENTS.md, and CLAUDE.md for clear triggers and sufficient execution guidance. Also use to rewrite, tighten, or clarify existing prose (remove LLM-isms or jargon, fix an unclear or ambiguous sentence) or to draft a note in plain language. Not for ordinary code changes or for checking a document's facts, math, or citations.
---

# Writing for agents

Help an agent find the right guidance and act on it. Write prose that a reader can understand on the first pass. Apply the shared writing guidance while drafting and when refining an existing draft.

## Choose the work

Infer the audience, purpose, requested action, and output destination from the request and existing material. Preserve established terminology, voice, and format. Ask only when missing information would materially change the result.

- **Agent instructions:** read [instruction design](references/instruction-design.md) before drafting or reviewing, then apply the prose guidance below. For skill packaging or invocation settings, also read [skill mechanics](SKILL-MECHANICS.md).
- **Selection only:** when the question is whether a name and description match the right requests, read [skill mechanics](SKILL-MECHANICS.md) and compare the metadata with those requests and the neighboring skills. Leave the body's execution guidance out of the assessment.
- **Prose drafting or cleanup:** apply the shared prose guidance. A request such as “remove LLM-isms” calls for a revision of the supplied text; it does not require converting it into agent instructions. Consult [editing examples](references/editing-examples.md) when a difficult passage needs more than word substitution.
- **Assessment:** report consequential problems and proposed corrections. Edit files when revision is requested; an assessment alone leaves them unchanged.

For pasted prose, return the revised text by default. For file edits, update the requested files and briefly report material changes and unresolved ambiguities. Keep editorial commentary outside the finished prose unless requested.

## Write clear prose

Lead with the point, action, or result the reader needs. Develop each paragraph around one idea, with concrete subjects and verbs. Put causes, conditions, and consequences in an order that makes their relationship clear.

Revise recurring problems by meaning, rather than applying a word blacklist:

| Problem | Revision |
| --- | --- |
| Staged contrasts such as “it's not X, it's Y” or “not merely X, but Y” | State the useful claim directly. Retain a distinction when it corrects a real misconception or defines consequential behavior. |
| Dense jargon, invented labels, and stacks of abstract nouns | Name who does what to which object. Retain precise technical terms the audience needs; explain unfamiliar ones where used. |
| Sentences with unclear subjects, pronouns, or logical connections | Resolve the referent and split the sentence at the change in action or idea. If the intended relationship is unknown, flag it instead of guessing. |
| Defensive caveats and repeated hedging | Keep qualifications that change a decision, claim, or operating limit. State the specific condition once, beside the claim it limits. |
| Inflated claims, stock transitions, and generic praise | Give the supported fact or recommendation and its reason. Remove staging such as “it's worth noting” when it adds no information. |
| Repetition, canned conclusions, forced lists, and excessive emphasis | Keep each point where it helps most. Choose paragraphs, lists, tables, and headings to fit the information and requested format. |

Read the passage as a whole after editing. Rebuild an awkward paragraph around its main point when local replacements leave the structure unclear. Neither brevity nor a lower jargon count alone establishes clarity. Leave already effective text alone.

Preserve meaning during cleanup:

- Keep facts, quantities, units, citations, conditions, exceptions, and the original strength of evidence. A plausible explanation is not permission to add a claim.
- Preserve required prohibitions and exact technical distinctions. “Do not retry after an unknown write outcome” carries information that a general instruction to “retry safely” loses.
- Preserve code, commands, identifiers, link targets, and quoted text unless their revision is in scope. For instruction-writing tasks, metadata and examples may be the requested edit targets.
- Match the requested voice without inventing personal experience, opinions, humor, or certainty to sound human. These patterns are editing cues, not proof of AI authorship.

## Finish the pass

For prose, compare the revision with the source for changed meaning, missing qualifications, and unsupported additions. Read the finished text continuously for unclear references and broken reasoning.

For agent instructions whose body was in scope, also check whether a fresh reader can select the guidance, find its references, perform the task, and tell when it is done. Report untested behavioral claims as untested. Use realistic trials when warranted; syntactic validation and an author's walkthrough do not establish selection rates or improvement over an agent without the skill.

For attribution or source provenance only, see [source notes](references/sources.md).
