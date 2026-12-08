"""Run independent reviews of skill packages against the rubric and keep per-skill round records.

The reviewer is astra (Codex gpt-6.2-astra) by default; REVIEWER=neon runs Gemini 4 Neon and
REVIEWER=opus runs Claude Opus 5.5 through the Antigravity CLI instead. Each round records which reviewer read it.

usage:
  review.py run <repo> <skill> [<skill> ...]     run the next review round for each skill (parallel)
  review.py show <repo> <skill>                  print the latest round compactly
  review.py respond <repo> <skill> <json-file>   attach author responses to the latest round
  review.py status <repo>                        one line per skill
"""
import hashlib, json, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from codex_session import codex
from agy_session import agy
import os

MODEL, EFFORT = "gpt-6.2-astra", "high"
NEON = "gemini-4-neon-high"
OPUS = "claude-opus-5-5-high"
DIMS = ["mechanism", "discovery", "non_obvious_value", "correctness", "sufficiency", "economy",
        "safety_portability", "evaluation_cases"]
SCHEMA = {
    "type": "object", "additionalProperties": False,
    "required": ["scores", "prior_findings", "findings", "all_ten", "summary"],
    "properties": {
        "scores": {"type": "object", "additionalProperties": False, "required": DIMS,
                   "properties": {d: {"type": "integer"} for d in DIMS}},
        "prior_findings": {"type": "array", "items": {
            "type": "object", "additionalProperties": False, "required": ["id", "status", "note"],
            "properties": {"id": {"type": "string"}, "status": {"type": "string", "enum": ["resolved", "withdrawn", "open"]},
                           "note": {"type": "string"}}}},
        "findings": {"type": "array", "items": {
            "type": "object", "additionalProperties": False,
            "required": ["id", "dimension", "severity", "location", "evidence", "effect", "proposed_change"],
            "properties": {"id": {"type": "string"}, "dimension": {"type": "string", "enum": DIMS},
                           "severity": {"type": "string", "enum": ["blocker", "major", "minor"]},
                           "location": {"type": "string"}, "evidence": {"type": "string"},
                           "effect": {"type": "string"}, "proposed_change": {"type": "string"}}}},
        "all_ten": {"type": "boolean"},
        "summary": {"type": "string"},
    },
}


def record_path(repo, skill):
    return repo / "evaluations" / "reviews" / "2026-12-06" / (skill + ".json")


def hashes(repo, skill):
    root = repo / "skills" / skill
    out = {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(root.rglob("*")) if p.is_file()}
    cases = repo / "evaluations" / skill / "cases.json"
    out["evaluations/cases.json"] = hashlib.sha256(cases.read_bytes()).hexdigest()
    return out


def words(repo, skill):
    return len((repo / "skills" / skill / "SKILL.md").read_text().split())


def load(repo, skill):
    path = record_path(repo, skill)
    return json.loads(path.read_text()) if path.is_file() else {"skill": skill, "reviewer": MODEL, "rounds": []}


def prompt_for(repo, skill, record):
    n = len(record["rounds"]) + 1
    text = (
        "You are an independent reviewer of one agent skill package in this repository. Work read-only.\n\n"
        "Read these first:\n"
        "- evaluations/reviews/2026-12-06/rubric.md (the scoring rubric and the rules for findings)\n"
        "- every file under skills/%s/\n- evaluations/%s/cases.json\n\n"
        "You may read other files in the repository when a claim depends on them (for example a skill this one "
        "links to, the registry at skills/bootstrap-repo/references/registry.json, or evaluations/README.md). "
        "Check technical claims against what you know and against anything you can run locally without network "
        "access. If you cannot verify a claim, say so in the finding instead of assuming it is wrong or right.\n\n"
        "Score each rubric dimension from 0 to 10 and list findings as the rubric defines them. Be strict: a 10 "
        "means you can name no change that would improve agent behavior. Do not raise wording preferences that "
        "would not change what an agent does. Prefer deletions to additions. Give each new finding an id of the "
        "form R%d-F<number>. Set all_ten to true only when every score is 10 and no finding is open.\n"
        % (skill, skill, n))
    if record["rounds"]:
        last = record["rounds"][-1]
        opened = [f for r in record["rounds"] for f in r["review"]["findings"]]
        status = {}
        for r in record["rounds"]:
            for p in r["review"]["prior_findings"]:
                status[p["id"]] = p["status"]
        responses = {a["id"]: a for r in record["rounds"] for a in r.get("author_responses", [])}
        lines = []
        for f in opened:
            if status.get(f["id"]) in ("resolved", "withdrawn"):
                continue
            a = responses.get(f["id"], {})
            lines.append("- %s [%s, %s] at %s\n  finding: %s\n  proposed: %s\n  author response: %s — %s" % (
                f["id"], f["dimension"], f["severity"], f["location"], f["effect"], f["proposed_change"],
                a.get("response", "none"), a.get("note", "")))
        text += (
            "\nThis is review round %d. The package has been revised since round %d. Earlier findings that are not "
            "yet resolved or withdrawn are listed below with the author's response. For each one, re-read the current "
            "files and return a prior_findings entry with status resolved (the change fixes it), withdrawn (the "
            "author's counter-evidence is right, or the finding was wrong), or open (still a problem; say why). "
            "Judge rejections on their evidence. Then score the current files and add new findings only for problems "
            "introduced by the edits or blockers missed earlier.\n\n%s\n" % (n, n - 1, "\n".join(lines) or "(none)"))
    else:
        text += "\nThis is review round 1. Return an empty prior_findings list.\n"
    return text


def run_one(repo, skill):
    record = load(repo, skill)
    n = len(record["rounds"]) + 1
    if record["rounds"] and "author_responses" not in record["rounds"][-1] and record["rounds"][-1]["review"]["findings"]:
        print(skill, "skipped: latest round has findings without author responses", flush=True)
        return
    with tempfile.TemporaryDirectory(prefix="review-") as temp:
        reviewer = os.environ.get("REVIEWER", "astra")
        if reviewer == "opus":
            reviewer_model = OPUS
            rec = agy(prompt_for(repo, skill, record), repo, temp, OPUS, SCHEMA, timeout=1500)
        elif reviewer == "neon":
            reviewer_model = NEON
            rec = agy(prompt_for(repo, skill, record), repo, temp, NEON, SCHEMA, timeout=1500)
        elif reviewer == "astra":
            reviewer_model = MODEL
            rec = codex(prompt_for(repo, skill, record), repo, temp, MODEL, EFFORT, sandbox="read-only", schema=SCHEMA, timeout=1500)
        else:
            raise ValueError(f"Unknown REVIEWER: {reviewer}")
        final = Path(temp) / "final.md"
        try:
            review = json.loads(final.read_text())
        except Exception as error:
            print(skill, "FAILED", rec["execution"], rec["exit_code"], repr(error)[:200], flush=True)
            return
    record["rounds"].append({"round": n, "reviewer": reviewer_model,
                             "skill_hashes": hashes(repo, skill), "entry_words": words(repo, skill),
                             "review": review, "reviewer_seconds": rec["elapsed_seconds"]})
    path = record_path(repo, skill); path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(record, indent=2) + "\n")
    s = review["scores"]
    print("%-28s round %d  min %d  findings %d  open-prior %d  all_ten %s  (%ss)" % (
        skill, n, min(s.values()), len(review["findings"]),
        sum(p["status"] == "open" for p in review["prior_findings"]), review["all_ten"], rec["elapsed_seconds"]), flush=True)


def show(repo, skill):
    record = load(repo, skill)
    last = record["rounds"][-1]
    r = last["review"]
    print("## %s round %d  words %d  scores %s" % (skill, last["round"], last["entry_words"],
          " ".join("%s=%d" % (k[:4], v) for k, v in r["scores"].items())))
    print("summary:", r["summary"])
    for p in r["prior_findings"]:
        if p["status"] != "resolved":
            print("  PRIOR %s %s: %s" % (p["id"], p["status"].upper(), p["note"]))
    for f in r["findings"]:
        print("- %s [%s/%s] %s\n    evidence: %s\n    effect: %s\n    proposed: %s" % (
            f["id"], f["dimension"], f["severity"], f["location"], f["evidence"], f["effect"], f["proposed_change"]))


def main():
    mode, repo = sys.argv[1], Path(sys.argv[2]).resolve()
    if mode == "run":
        import os
        with ThreadPoolExecutor(max_workers=int(os.environ.get('REVIEW_JOBS', '3'))) as pool:
            list(pool.map(lambda s: run_one(repo, s), sys.argv[3:]))
    elif mode == "show":
        for s in sys.argv[3:]:
            show(repo, s)
    elif mode == "respond":
        record = load(repo, sys.argv[3])
        payload = json.loads(Path(sys.argv[4]).read_text())
        record["rounds"][-1]["author_responses"] = payload["responses"]
        record["rounds"][-1]["author_scores"] = payload.get("author_scores")
        record_path(repo, sys.argv[3]).write_text(json.dumps(record, indent=2) + "\n")
    elif mode == "status":
        for path in sorted((repo / "evaluations/reviews/2026-12-06").glob("*.json")):
            record = json.loads(path.read_text())
            last = record["rounds"][-1]; r = last["review"]
            closed = {p["id"] for rr in record["rounds"] for p in rr["review"]["prior_findings"] if p["status"] in ("resolved", "withdrawn")}
            allf = [f["id"] for rr in record["rounds"] for f in rr["review"]["findings"]]
            print("%-28s rounds %d  min %d  all_ten %-5s open %d  answered %s" % (
                record["skill"], len(record["rounds"]), min(r["scores"].values()), r["all_ten"],
                len([i for i in allf if i not in closed]), "author_responses" in last))


if __name__ == "__main__":
    main()
