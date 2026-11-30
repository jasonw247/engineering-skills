#!/usr/bin/env python3
"""Grade actor outputs blind with a fresh Claude session, plus mechanical metrics.

  facts     per output: each predeclared fact kept / lost / distorted, unsupported
            additions, and hedge changes (grader never sees the arm label)
  rank      per case and repeat: shuffled, relabeled outputs ranked for the reader
  metrics   prose length, sentence length, verbatim strings, and term retention

Writes grades/*.json under the run directory. Requires an authenticated Claude CLI.
"""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import random
import re
import subprocess
import tempfile

ARMS = ["no-skill", "current", "ste-layer", "ste-replace", "ste80"]

FACT_SCHEMA = {
    "type": "object",
    "properties": {
        "facts": {"type": "array", "items": {
            "type": "object",
            "properties": {
                "index": {"type": "integer"},
                "status": {"enum": ["kept", "lost", "distorted"]},
                "evidence": {"type": "string"},
            },
            "required": ["index", "status", "evidence"],
        }},
        "unsupported_additions": {"type": "array", "items": {"type": "string"}},
        "hedge_changes": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["facts", "unsupported_additions", "hedge_changes"],
}

RANK_SCHEMA = {
    "type": "object",
    "properties": {
        "ranking": {"type": "array", "items": {"type": "string"}},
        "reasons": {"type": "string"},
    },
    "required": ["ranking", "reasons"],
}


def claude(prompt, schema, model):
    with tempfile.TemporaryDirectory(prefix="grader-") as temp:
        out = subprocess.run(
            ["claude", "-p", "--model", model, "--tools", "", "--disable-slash-commands",
             "--no-session-persistence", "--setting-sources", "", "--output-format", "json",
             "--json-schema", json.dumps(schema)],
            input=prompt, capture_output=True, text=True, cwd=temp, timeout=600)
    data = json.loads(out.stdout)
    return data["structured_output"], {"cost_usd": data.get("total_cost_usd"), "session_id": data.get("session_id")}


def output_text(dest, case):
    path = dest / "artifacts" / case["output_file"]
    text = path.read_text() if path.is_file() else "(no output file was produced)"
    if case.get("include_final_message") and (dest / "final.md").is_file():
        text += "\n\n--- Final message to the requester ---\n" + (dest / "final.md").read_text()
    return text


def sources(run, case):
    return "\n\n".join("--- %s ---\n%s" % (n, (run / "inputs" / n).read_text()) for n in case["inputs"])


def grade_facts(run, case, dest, model):
    facts = "\n".join("%d. %s" % (i + 1, f) for i, f in enumerate(case["facts"]))
    prompt = (
        "You are grading whether a written output preserves required information from its source.\n"
        "Judge meaning, not wording. A fact is kept if a reader of the output would know it, in any "
        "phrasing. It is distorted if the output states it with a different meaning, a different number, "
        "a stronger or weaker certainty, or a changed condition or order. It is lost if absent.\n"
        "Also list claims in the output that the source does not support (unsupported_additions), and "
        "any place where a hedge or uncertainty in the source became certain or vice versa (hedge_changes). "
        "Do not judge style.\n\nIntended reader: %s\n\nRequest given to the writer:\n%s\n\nSOURCE\n%s\n\n"
        "OUTPUT\n%s\n\nREQUIRED FACTS\n%s\n" % (case["reader"], case["request"], sources(run, case),
                                               output_text(dest, case), facts))
    result, meta = claude(prompt, FACT_SCHEMA, model)
    return {"result": result, "meta": meta}


def prose(text):
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    text = re.sub(r"`[^`]*`", "X", text)
    text = re.sub(r"^\s*#+ .*$", " ", text, flags=re.M)
    text = re.sub(r"^\s*(?:[-*+]|\d+\.)\s+", "", text, flags=re.M)
    sentences = [s for s in re.split(r"(?<=[.!?:])\s+|\n\s*\n|\n", text) if re.search(r"[A-Za-z]", s)]
    words = re.findall(r"[A-Za-z0-9][\w'’-]*", text)
    return {"words": len(words), "sentences": len(sentences),
            "words_per_sentence": round(len(words) / len(sentences), 2) if sentences else 0}


def metrics(run, case, dest):
    path = dest / "artifacts" / case["output_file"]
    text = path.read_text() if path.is_file() else ""
    record = prose(text)
    record["verbatim_missing"] = [v for v in case.get("verbatim", []) if v not in text]
    record["terms_missing"] = [t for t in case.get("terms", []) if t.lower() not in text.lower()]
    if case.get("minimal_edit"):
        record["unchanged"] = text == (run / "inputs" / case["output_file"]).read_text()
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("mode", choices=["facts", "rank", "metrics"])
    parser.add_argument("run", type=Path)
    parser.add_argument("--model", default="claude-opus-5-5")
    parser.add_argument("--jobs", type=int, default=6)
    parser.add_argument("--seed", type=int, default=20261117, help="rank shuffle seed")
    parser.add_argument("--rank-file", default="rank.json")
    args = parser.parse_args()
    run = args.run.resolve()
    cases = json.loads((run / "expected.json").read_text())["cases"]
    grades = run / "grades"
    grades.mkdir(exist_ok=True)
    targets = [(case, arm, dest.parent.name, dest)
               for case in cases for arm in ARMS
               for dest in sorted((run / "actor" / arm).glob("r*/%s" % case["id"]))]

    if args.mode == "metrics":
        out = {"%s/%s/%s" % (c["id"], a, r): metrics(run, c, d) for c, a, r, d in targets}
        (grades / "metrics.json").write_text(json.dumps(out, indent=2) + "\n")
        return

    path = grades / ("facts.json" if args.mode == "facts" else args.rank_file)
    done = json.loads(path.read_text()) if path.is_file() else {}

    def save(key, value):
        done[key] = value
        path.write_text(json.dumps(done, indent=2, sort_keys=True) + "\n")

    if args.mode == "facts":
        todo = [(("%s/%s/%s" % (c["id"], a, r)), c, d) for c, a, r, d in targets
                if "%s/%s/%s" % (c["id"], a, r) not in done]
        with ThreadPoolExecutor(max_workers=args.jobs) as pool:
            futures = {key: pool.submit(grade_facts, run, c, d, args.model) for key, c, d in todo}
            for key, future in futures.items():
                save(key, future.result())
                print(key, flush=True)
        return

    rng = random.Random(args.seed)
    jobs = []
    for case in cases:
        repeats = sorted({r for c, a, r, d in targets if c is case})
        for repeat in repeats:
            key = "%s/%s" % (case["id"], repeat)
            entries = [(a, d) for c, a, r, d in targets if c is case and r == repeat]
            rng.shuffle(entries)
            labels = {chr(65 + i): arm for i, (arm, _) in enumerate(entries)}
            if key in done:
                continue
            body = "\n\n".join("=== Version %s ===\n%s" % (chr(65 + i), output_text(d, case))
                               for i, (_, d) in enumerate(entries))
            prompt = (
                "Several writers answered the same request. Rank the versions from clearest and most "
                "usable for the intended reader to least. Consider how quickly the reader can understand "
                "and act on it, structure, sentence clarity, and absence of filler. Do NOT reward or "
                "penalize completeness or accuracy; that is graded separately. Return every label once.\n\n"
                "Intended reader: %s\n\nRequest:\n%s\n\n%s" % (case["reader"], case["request"], body))
            jobs.append((key, labels, prompt))
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        futures = [(key, labels, pool.submit(claude, prompt, RANK_SCHEMA, args.model))
                   for key, labels, prompt in jobs]
        for key, labels, future in futures:
            result, meta = future.result()
            save(key, {"labels": labels, "result": result, "meta": meta,
                       "arm_ranking": [labels.get(label) for label in result["ranking"]]})
            print(key, flush=True)


if __name__ == "__main__":
    main()
