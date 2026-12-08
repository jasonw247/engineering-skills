"""Independent code review rounds for a branch. usage: codereview.py run|show|respond <worktree> <record.json> [responses.json]"""
import json, os, subprocess, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from codex_session import codex
from agy_session import agy

MODEL, EFFORT = "gpt-6.2-astra", "high"
NEON = "gemini-4-neon-high"
OPUS = "claude-opus-5-5-high"
SCHEMA = {
    "type": "object", "additionalProperties": False,
    "required": ["score", "prior_findings", "findings", "approve", "checks_run", "summary"],
    "properties": {
        "score": {"type": "integer"},
        "prior_findings": {"type": "array", "items": {
            "type": "object", "additionalProperties": False, "required": ["id", "status", "note"],
            "properties": {"id": {"type": "string"}, "status": {"type": "string", "enum": ["resolved", "withdrawn", "open"]},
                           "note": {"type": "string"}}}},
        "findings": {"type": "array", "items": {
            "type": "object", "additionalProperties": False,
            "required": ["id", "category", "severity", "location", "evidence", "failure_scenario", "proposed_change"],
            "properties": {"id": {"type": "string"}, "category": {"type": "string"},
                           "severity": {"type": "string", "enum": ["blocker", "major", "minor"]},
                           "location": {"type": "string"}, "evidence": {"type": "string"},
                           "failure_scenario": {"type": "string"}, "proposed_change": {"type": "string"}}}},
        "approve": {"type": "boolean"},
        "checks_run": {"type": "array", "items": {"type": "string"}},
        "summary": {"type": "string"},
    },
}
REQUEST = """The change under review was requested as follows:

"Add a helper script that installs the global (user-account) agent setup so it is easy to swap out, update, and keep portable across Claude Code, Codex, and GitHub Copilot CLI. Repository-specific setup is deferred to a separate helper."

Design constraints. Three review rounds of an earlier design (one catalog, a symlink per skill for Claude Code, an in-place edit of CLAUDE.md, a state file, and a --remove command) each found ways it could delete or overwrite a user's files, so the tool was rewritten to be create-only. After four rounds on the rewrite, package removal (--prune) was also removed from both the setup tool and bootstrap.py because removal was the main source of risk. The final constraints are:
- Apart from installing and updating lock-managed skill packages, the tool only creates entries that are missing. It never edits, replaces, or deletes a file or link, keeps no state file, and has no removal command for instructions or packages.
- Packages are installed and updated only by skills/bootstrap-repo/scripts/bootstrap.py --host under its hash lock; lock-recorded packages outside the manifest are kept and reported under not_in_manifest / not_selected.
- Codex and Copilot CLI read ~/.agents/skills natively. Claude Code reads only ~/.claude/skills, so it gets its own locked copy of the same packages instead of symlinks.
- ~/.agents/AGENTS.md is hand-written, created once from a starter. Codex and Copilot CLI get a symlink to it when their instructions file is missing; Claude Code gets a one-line CLAUDE.md that imports it when that file is missing. An existing file that already matches the exact wiring is reported as ok (conveying no creation history); any other existing file is reported as kept, with what to add by hand.
- Host paths are fixed in the script, not configurable. Preview by default; idempotent; --expect-plan holds an apply to its preview; Python 3.9+ standard library only; no network; POSIX only (not Windows). Host plugins, hooks, and repository-level setup are out of scope.
The base of this change is origin/main, which already includes the bootstrap.py rework (writer marker, staging, plan.json, recovery notes, exact JSON lock numbers, cleanup error surfacing, and non-destructive rollback); review what this branch adds on top of origin/main.
"""


def prompt_for(record):
    n = len(record["rounds"]) + 1
    text = (
        "You are an independent code reviewer. Review the change on this branch against its base: run "
        "`git diff origin/main...HEAD` (origin/main in this clone is set to the base of the change) and read the changed files in full. Apply the review standard in "
        "skills/code-review/SKILL.md and its references in this repository (evidence-thresholded findings, "
        "trace beyond the diff, verify that tests exercise the behavior). You are in a disposable clone and may "
        "run the tests and write scratch files: `python3 -B -m unittest discover -s evaluations/global-setup -p "
        "'test_*.py'` and `python3 -B -m unittest discover -s evaluations/bootstrap-repo -p 'test_*.py'`. Probe "
        "the tool against temporary home directories (`--user-home <dir>`); never run it against the real home "
        "directory and do not use the network.\n\n" + REQUEST + "\n"
        "Report findings only for observable defects, unsafe behavior, unmet requirements, misleading "
        "documentation, missing tests for a behavior the change claims, or concrete avoidable complexity, each "
        "with a failure scenario and a bounded correction. Do not raise style preferences. Give an overall score "
        "from 0 to 10, where 10 means you can name no change that would make the tool more correct, safer, or "
        "simpler for its stated purpose, and set approve to true only at 10 with no open finding. List the "
        "checks you ran. Give each new finding an id of the form R%d-F<number>.\n" % n)
    if record["rounds"]:
        status = {p["id"]: p["status"] for r in record["rounds"] for p in r["review"]["prior_findings"]}
        responses = {a["id"]: a for r in record["rounds"] for a in r.get("author_responses", [])}
        lines = []
        for r in record["rounds"]:
            for f in r["review"]["findings"]:
                if status.get(f["id"]) in ("resolved", "withdrawn"):
                    continue
                a = responses.get(f["id"], {})
                lines.append("- %s [%s] at %s\n  scenario: %s\n  proposed: %s\n  author response: %s — %s" % (
                    f["id"], f["severity"], f["location"], f["failure_scenario"], f["proposed_change"],
                    a.get("response", "none"), a.get("note", "")))
        text += (
            "\nThis is review round %d; the branch has new commits or working-tree changes since the last round. "
            "For each earlier finding below, check the current code and return a prior_findings entry: resolved, "
            "withdrawn (the author's counter-evidence holds), or open (say why). Then review the current state and "
            "add new findings only for defects introduced by the changes or missed earlier.\n\n%s\n"
            % (n, "\n".join(lines) or "(none)"))
    else:
        text += "\nThis is review round 1. Return an empty prior_findings list.\n"
    return text


def main():
    mode, worktree, path = sys.argv[1], Path(sys.argv[2]).resolve(), Path(sys.argv[3])
    record = json.loads(path.read_text()) if path.is_file() else {"reviewer": MODEL, "rounds": []}
    if mode == "run":
        n = len(record["rounds"]) + 1
        with tempfile.TemporaryDirectory(prefix="cr-") as temp:
            clone = Path(temp) / "repo"
            subprocess.run(["git", "clone", "-q", str(worktree), str(clone)], check=True)
            # Carry uncommitted work into the clone and keep origin/main as the base.
            diff = subprocess.run(["git", "diff", "HEAD"], cwd=worktree, capture_output=True, text=True).stdout
            if diff.strip():
                subprocess.run(["git", "apply", "--index"], cwd=clone, input=diff, text=True, check=True)
            # REVIEW_BASE names the branch this one is stacked on; the clone sees it as origin/main.
            base = subprocess.run(["git", "rev-parse", os.environ.get("REVIEW_BASE", "origin/main")], cwd=worktree,
                                  capture_output=True, text=True, check=True).stdout.strip()
            subprocess.run(["git", "update-ref", "refs/remotes/origin/main", base], cwd=clone, check=True)
            head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=worktree, capture_output=True, text=True).stdout.strip()
            reviewer = os.environ.get("REVIEWER", "astra")
            out_dir = Path(temp) / "out"
            if reviewer == "opus":
                reviewer_model = OPUS
                rec = agy(prompt_for(record), clone, out_dir, OPUS, SCHEMA, timeout=1800, clone_repo=False)
            elif reviewer == "neon":
                reviewer_model = NEON
                rec = agy(prompt_for(record), clone, out_dir, NEON, SCHEMA, timeout=1800, clone_repo=False)
            elif reviewer == "astra":
                reviewer_model = MODEL
                rec = codex(prompt_for(record), clone, out_dir, MODEL, EFFORT, sandbox="workspace-write", schema=SCHEMA, timeout=1800)
            else:
                raise ValueError(f"Unknown REVIEWER: {reviewer}")
            final = out_dir / "final.md"
            if not final.is_file():
                stderr_tail = (out_dir / "stderr.txt").read_text()[-1000:] if (out_dir / "stderr.txt").is_file() else ""
                raise RuntimeError(f"Review produced no structured output: {rec}\nstderr: {stderr_tail}")
            review = json.loads(final.read_text())
        record["rounds"].append({"round": n, "reviewer": reviewer_model, "head": head,
                                 "uncommitted_changes": bool(diff.strip()), "review": review,
                                 "reviewer_seconds": rec["elapsed_seconds"]})
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(record, indent=2) + "\n")
        mode = "show"
    if mode == "show":
        last = record["rounds"][-1]; r = last["review"]
        print("round %d  score %d  approve %s  (%ss)" % (last["round"], r["score"], r["approve"], last["reviewer_seconds"]))
        print("summary:", r["summary"]); print("checks:", "; ".join(r["checks_run"])[:600])
        for p in r["prior_findings"]:
            if p["status"] != "resolved":
                print("  PRIOR %s %s: %s" % (p["id"], p["status"].upper(), p["note"]))
        for f in r["findings"]:
            print("- %s [%s/%s] %s\n    evidence: %s\n    scenario: %s\n    proposed: %s" % (
                f["id"], f["category"], f["severity"], f["location"], f["evidence"], f["failure_scenario"], f["proposed_change"]))
    elif mode == "respond":
        payload = json.loads(Path(sys.argv[4]).read_text())
        record["rounds"][-1]["author_responses"] = payload["responses"]
        record["rounds"][-1]["author_score"] = payload.get("author_score")
        path.write_text(json.dumps(record, indent=2) + "\n")


if __name__ == "__main__":
    main()
