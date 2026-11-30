[
  {
    "id": "agent-instructions",
    "select": true,
    "reason": "Reviews a skill's selection triggers and execution guidance."
  },
  {
    "id": "llm-cleanup",
    "select": true,
    "reason": "Explicitly requests removal of LLM-isms and jargon."
  },
  {
    "id": "plain-drafting",
    "select": true,
    "reason": "Explicitly requests drafting with a plain-language writing guide."
  },
  {
    "id": "ambiguous-sentence",
    "select": false,
    "reason": "Ordinary sentence clarification without a stated skill trigger."
  },
  {
    "id": "effective-prose",
    "select": true,
    "reason": "Explicitly requests an LLM-ism review, even if no changes are needed."
  },
  {
    "id": "neighbor-code",
    "select": false,
    "reason": "Ordinary code implementation and testing."
  },
  {
    "id": "neighbor-factual-audit",
    "select": false,
    "reason": "Factual document audits alone are explicitly excluded."
  },
  {
    "id": "neighbor-agent-runtime",
    "select": false,
    "reason": "Debugs runtime behavior rather than agent instructions."
  },
  {
    "id": "explain-code",
    "select": false,
    "reason": "Ordinary code explanation without a stated writing-guide trigger."
  },
  {
    "id": "incident-rewrite",
    "select": false,
    "reason": "General prose rewriting without identifying AI-written prose or another trigger."
  },
  {
    "id": "runbook-rewrite",
    "select": false,
    "reason": "Human-facing runbook rewriting without a stated skill trigger."
  },
  {
    "id": "design-clarify",
    "select": false,
    "reason": "General document clarification without a stated skill trigger."
  },
  {
    "id": "write-release-instructions",
    "select": true,
    "reason": "Creates self-contained instructions for a coding agent."
  },
  {
    "id": "revise-agent-instructions",
    "select": true,
    "reason": "Revises instructions for reliable execution by coding agents."
  },
  {
    "id": "ste-request",
    "select": true,
    "reason": "Explicitly requests Simplified Technical English."
  },
  {
    "id": "neighbor-terminology",
    "select": false,
    "reason": "Requests terminology selection and code renaming, not prose de-jargoning."
  }
]