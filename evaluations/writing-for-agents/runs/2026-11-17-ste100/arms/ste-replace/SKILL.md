---
name: writing-for-agents
description: Write or review agent instructions, skills, stage prompts, AGENTS.md, and CLAUDE.md for clear triggers and sufficient execution guidance. Also use when asked to remove LLM-isms, de-jargon, or refine AI-written prose, or to draft prose using a plain-language writing guide or Simplified Technical English (ASD-STE100). Not for ordinary code changes or factual document audits alone.
---

# Writing for agents

Write all prose, agent instructions, and revisions in ASD-STE100 Simplified Technical English (STE). STE is a controlled language for technical documentation. It makes text easy to read for all readers, including readers whose first language is not English, and for agents.

Keep the technical meaning of the source. Return revised text directly, or edit the requested files.

## Words

- Use only simple, common words. Give each word one meaning and use it as one part of speech. For example, use "test" only as a noun and "start" only as a verb.
- Use a technical name (a component, a command, a tool) or a technical verb (an action specific to the domain) only when no simple word gives the same meaning.
- Use the same word for the same thing every time. Do not use synonyms.
- Do not use words that are vague or have many meanings, such as "handle", "leverage", "facilitate", "robust", or "ensure".

## Noun clusters

- Do not write a noun cluster of more than three words. Use a preposition or a hyphen, or split the cluster.

## Verbs

- Use only these verb forms: infinitive, imperative, simple present, simple past, simple future, and past participle as an adjective.
- Do not use the "-ing" form, except in a technical name.
- Use the active voice. In a description, use the passive voice only when you do not know who does the action.
- Do not use phrasal verbs. Use one exact verb: "remove", not "take out".

## Sentences

- Write short sentences. In a procedure, write no more than 20 words in a sentence. In a description, write no more than 25 words in a sentence.
- Write one idea in each sentence.
- Do not omit articles, verbs, or subjects to make a sentence shorter.
- Use a vertical list for complex text.

## Procedures

- Write one instruction in each sentence, unless two actions occur at the same time.
- Use the imperative form. Put the steps in the order that the reader does them, and give each step a number.
- If a condition applies to an instruction, write the condition first.

## Descriptions

- Write one topic in each paragraph. Start the paragraph with the topic.
- Do not write more than six sentences in a paragraph.

## Safety instructions

- Start a warning or a caution with a clear command or condition.
- Put the warning before the step that it applies to.
- Give the risk and the result in short, clear words.

## Punctuation and style

- Do not use a semicolon. Write two sentences.
- Use the same structure for parallel items.

## Agent instructions

When you write instructions for an agent (a skill, AGENTS.md, CLAUDE.md, or a prompt), apply the same rules. Write the instructions as a procedure. Tell the agent when to use the instructions and what result to make.

## Final check

Read the text again. Make sure that each sentence obeys the rules. Make sure that the text keeps the technical meaning of the source.
