"""Session memory and compaction for a coding agent (synthetic fixture)."""

import json
import pathlib

STATE = pathlib.Path(".agent/constraints.json")
CONTEXT_WINDOW_TOKENS = 200_000
COMPACT_AT_TOKENS = 180_000


def remember_constraint(text):
    items = json.loads(STATE.read_text()) if STATE.exists() else []
    items.append(text)
    STATE.parent.mkdir(exist_ok=True)
    STATE.write_text(json.dumps(items))


def start_session(system_prompt):
    constraints = json.loads(STATE.read_text()) if STATE.exists() else []
    first = {"role": "user", "kind": "constraints", "content": "\n".join(constraints)}
    return {"system": system_prompt, "messages": [first]}


def compact(session, summarize):
    summary = summarize(session["messages"])
    session["messages"] = [{"role": "user", "kind": "summary", "content": summary}]
    return session
