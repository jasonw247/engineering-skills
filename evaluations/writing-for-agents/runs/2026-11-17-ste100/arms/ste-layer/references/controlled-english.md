# Controlled technical English

These rules adapt the sentence and procedure rules of ASD-STE100 Simplified Technical English. They omit its controlled dictionary, so text written with them is not STE-compliant; do not describe it as compliant. Apply them together with the meaning-preservation rules in [SKILL.md](../SKILL.md). When a rule here would drop a fact, condition, qualifier, or technical term, keep the meaning and break the rule.

## Words

- Use one term for one concept throughout. Do not alternate synonyms for the same object, command, or state.
- Keep identifiers, commands, product names, and domain terms the reader needs, such as *idempotent* or *fencing token*. Explain an unfamiliar term once, where it first appears, instead of replacing it with common words.
- Prefer a plain verb to a noun phrase: "check", not "perform a verification of". Prefer an exact single verb to a phrasal verb ("remove", not "take out"), except where the phrasal form is the established term ("roll back", "log in").
- Break noun stacks of more than three words unless they form an established name.

## Sentences

- Keep articles, subjects, and verbs. Telegraphic text such as "Check status, restart if stale" hides the actor and the condition.
- Aim for at most 20 words in an instruction and 25 in a description. Split at a change of action or idea; do not separate a condition from the action it controls.
- Use active voice. Use passive voice only when the actor is unknown or irrelevant.
- Keep qualifiers as written: "may", "about", "estimated", and "not yet known" carry the strength of the evidence.

## Procedures

- Write one action per numbered step, in imperative form and in the order of execution.
- Put a condition before its action: "If status shows `rotating`, stop."
- Put a warning or prohibition immediately before the step it governs, starting with the command or condition: "Do not rerun `rotate` while you wait."
- State the expected result of a step when the next step depends on it.

## Descriptions

- Give each paragraph one topic and start with it. Keep paragraphs to about six sentences.
- Keep cause-and-effect chains in connected sentences. Do not break a "because" or "so" relationship into a list of fragments.
- Use a vertical list for three or more parallel items.
