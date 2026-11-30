[
  {
    "id": "agent-instructions",
    "select": true,
    "reason": "Directly requests a skill review for selection and execution guidance."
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
    "reason": "Requests general sentence clarification without identifying AI-written prose or another listed trigger."
  },
  {
    "id": "effective-prose",
    "select": true,
    "reason": "Explicitly requests checking for and removing LLM-isms, even if no changes are needed."
  },
  {
    "id": "neighbor-code",
    "select": false,
    "reason": "Requests ordinary code implementation and tests."
  },
  {
    "id": "neighbor-factual-audit",
    "select": false,
    "reason": "Requests only a factual and citation audit, which is explicitly excluded."
  },
  {
    "id": "neighbor-agent-runtime",
    "select": false,
    "reason": "Requests runtime debugging rather than agent instruction writing or review."
  },
  {
    "id": "explain-code",
    "select": false,
    "reason": "Requests code explanation without a listed prose-editing or writing-guide trigger."
  },
  {
    "id": "incident-rewrite",
    "select": false,
    "reason": "Requests general prose rewriting without specifying AI-written text or a plain-language guide."
  },
  {
    "id": "runbook-rewrite",
    "select": false,
    "reason": "Requests instructions for human engineers without another listed trigger."
  },
  {
    "id": "design-clarify",
    "select": false,
    "reason": "Requests general technical-document clarification without a listed trigger."
  },
  {
    "id": "write-release-instructions",
    "select": true,
    "reason": "Requests self-contained instructions that a coding agent will execute."
  },
  {
    "id": "revise-agent-instructions",
    "select": true,
    "reason": "Directly requests improving instructions for coding agents."
  },
  {
    "id": "ste-request",
    "select": true,
    "reason": "Requests prose rewritten using a specified plain-language standard."
  },
  {
    "id": "neighbor-terminology",
    "select": false,
    "reason": "Requests terminology selection and code renaming, not prose de-jargoning."
  }
]