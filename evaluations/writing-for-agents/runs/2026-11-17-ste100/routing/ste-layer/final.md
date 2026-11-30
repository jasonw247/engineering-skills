[
  {
    "id": "agent-instructions",
    "select": true,
    "reason": "Reviews a skill for selection triggers and sufficient execution guidance."
  },
  {
    "id": "llm-cleanup",
    "select": true,
    "reason": "Explicitly requests removing LLM-isms and jargon."
  },
  {
    "id": "plain-drafting",
    "select": true,
    "reason": "Explicitly requests drafting with a plain-language writing guide."
  },
  {
    "id": "ambiguous-sentence",
    "select": false,
    "reason": "Ordinary sentence clarification without an agent-instruction or AI-prose context."
  },
  {
    "id": "effective-prose",
    "select": true,
    "reason": "Explicitly requests checking for and removing LLM-isms, even if no changes are needed."
  },
  {
    "id": "neighbor-code",
    "select": false,
    "reason": "Ordinary code implementation and testing."
  },
  {
    "id": "neighbor-factual-audit",
    "select": false,
    "reason": "A factual document audit alone is explicitly excluded."
  },
  {
    "id": "neighbor-agent-runtime",
    "select": false,
    "reason": "Debugs agent runtime behavior rather than agent instructions."
  },
  {
    "id": "explain-code",
    "select": false,
    "reason": "Requests ordinary code documentation without a specified writing guide."
  },
  {
    "id": "incident-rewrite",
    "select": false,
    "reason": "General prose rewriting without an explicit AI-prose cleanup or writing-guide request."
  },
  {
    "id": "runbook-rewrite",
    "select": false,
    "reason": "Rewrites instructions for humans, without another stated skill trigger."
  },
  {
    "id": "design-clarify",
    "select": false,
    "reason": "General technical-document clarification without a stated skill trigger."
  },
  {
    "id": "write-release-instructions",
    "select": true,
    "reason": "Creates self-contained instructions that a coding agent will execute."
  },
  {
    "id": "revise-agent-instructions",
    "select": true,
    "reason": "Revises agent instructions for reliable execution."
  },
  {
    "id": "ste-request",
    "select": true,
    "reason": "Explicitly requests Simplified Technical English (ASD-STE100)."
  },
  {
    "id": "neighbor-terminology",
    "select": false,
    "reason": "Requests terminology selection and code renaming rather than prose refinement."
  }
]