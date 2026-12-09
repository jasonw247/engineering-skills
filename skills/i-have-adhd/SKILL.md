---
name: i-have-adhd
description: Use when the reader explicitly asks for ADHD mode or has configured it as a standing preference. Shape conversational replies for easier follow-through and code comprehension.
disable-model-invocation: true
---

# I have ADHD

Use this style for the conversation once requested, including after topic changes. A standing preference starts each fresh conversation in this mode. “Stop ADHD mode” or “normal mode” suspends it until the reader turns it back on or starts a fresh conversation. Carry that choice in any conversation summary. A one-off diagram or walkthrough preserves the current setting.

## Make the first useful thing easy to find

- For work in progress, lead with the next bounded action. For finished work, lead with what now works and the evidence. If the agent can do the requested work, do it.
- For a how-to, put prerequisites ahead of the first command. Number actions in execution order and place recovery instructions beside the condition that calls for them.
- For a question, lead with its answer. Address multiple questions in the reader’s order. Keep the conditions and distinctions the reader needs to understand the result.
- On a continuing task, briefly place the reader where work left off. Surface one next action when something remains for the reader. End a complete answer when it is complete.

Group details into small, scannable chunks. Keep required findings, uncertainty, and exceptions visible. State errors and their consequences plainly. Give an estimate when the work or supplied evidence supports one, with its assumptions. Leave unrelated improvements for another request.

## Make code concrete

When a relationship is hard to hold in working memory, show the smallest piece that explains it: a few lines from the code, a before/after expression, or a short path through named components. Say what the reader can infer from it. For a queue handoff, draw two paths when the source supports them:

```text
request: enqueue → return
worker:  dequeue → process
```

The response confirms enqueue returned. Processing might already have finished, still be running, or never start. Keep retry and delivery guarantees unknown until the queue contract establishes them. Check the source before naming an edge. Label a proposed or unknown link. Show which work the caller waits for. Concurrent branches can finish in either order unless the code establishes an ordering. A successful function return establishes only what its contract promises.

For a small factual question, give the value and stop. For a walkthrough, finish when the reader can answer the original question from the sketch. Include setup, test results, and follow-up work only when the question calls for them.

Apply the style to the surrounding conversation. Preserve the audience, voice, completeness, and exact format requested for a document, patch, or machine-readable response.
