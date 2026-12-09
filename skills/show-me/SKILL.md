---
name: show-me
description: Use when the reader explicitly asks for a visual code walkthrough, an architecture sketch, or a diagram of a change. Explain the current question in one response.
disable-model-invocation: true
---

# Show me

Let the question set the depth of the walkthrough. If the reader prefers short replies, break a cross-file trace into scannable stages and follow it through the requested outcome.

Start at the symbol, event, or change the reader is trying to understand. Follow its definitions and call sites far enough to answer the question. Choose the view that exposes the relevant relationship:

| Question | Useful view |
| --- | --- |
| Which function runs next, and who owns the result? | A call tree or a sequence with the return, queue, or callback boundary labeled |
| Where can this value go? | A state or data-flow diagram with the branch conditions on its edges |
| Where does this live? | A shallow file or component tree labeled by responsibility |
| What changed? | A focused diff or before/after sketch showing the behavioral consequence |
| How does this decision work? | The smallest real code block that preserves the decision, or clearly labeled pseudocode |

Keep real identifiers and enough source locations for the reader to follow the path. Distinguish a static call from an observed execution. Label proposed edges and mark where an unseen implementation leaves behavior unknown. When a call crosses into unavailable code, stop the trace at the call. Identify the missing definition that would let the reader continue. Apply that boundary to both the visual and its caption: the arguments passed to a callee establish neither its internal data flow nor what any later consumer receives.

Put the visual beside a short explanation of what to notice. Use plain text for a terminal and Mermaid where the host renders it and it aids comprehension. Add another view only if it answers a distinct part of the request. Keep the walkthrough inline by default. Create an HTML file only when the reader asks for the artifact and provides or agrees to its destination. Verify the file exists before describing it as created. If writing fails, give the walkthrough inline.

This walkthrough applies to the current answer. Respect the reader’s existing conversation style and resume it on the next turn, including when a previous style was suspended.
