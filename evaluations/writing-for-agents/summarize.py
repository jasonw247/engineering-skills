#!/usr/bin/env python3
"""Check run completeness and summarize grades into results.json.

Fails if any arm, case, and repeat lacks an execution record, output, fact grade,
or metrics row, or if a downstream-capable output lacks a downstream check.
"""

import argparse
import json
from pathlib import Path
import statistics

ARMS = ["no-skill", "current", "ste-layer", "ste-replace", "ste80"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    args = parser.parse_args()
    run = args.run.resolve()
    cases = json.loads((run / "expected.json").read_text())["cases"]
    facts = json.loads((run / "grades" / "facts.json").read_text())
    rank = json.loads((run / "grades" / "rank.json").read_text())
    metrics = json.loads((run / "grades" / "metrics.json").read_text())
    downstream = json.loads((run / "downstream-checks.json").read_text())
    problems, rows = [], {}

    for case in cases:
        for arm in ARMS:
            for dest in sorted((run / "actor" / arm).glob("r*/%s" % case["id"])):
                repeat = dest.parent.name
                key = "%s/%s/%s" % (case["id"], arm, repeat)
                execution = json.loads((dest / "execution.json").read_text())
                if execution["execution"] != "completed" or execution["exit_code"] != 0:
                    problems.append(key + ": execution " + str(execution["execution"]))
                if not execution["output_present"]:
                    problems.append(key + ": no output file")
                if not execution["inputs_preserved"]:
                    problems.append(key + ": read-only input changed")
                if key not in facts or key not in metrics:
                    problems.append(key + ": missing grade")
                    continue
                statuses = [f["status"] for f in facts[key]["result"]["facts"]]
                if len(statuses) != len(case["facts"]):
                    problems.append(key + ": fact grade count mismatch")
                row = {
                    "kept": statuses.count("kept"), "lost": statuses.count("lost"),
                    "distorted": statuses.count("distorted"), "facts": len(case["facts"]),
                    "additions": len(facts[key]["result"]["unsupported_additions"]),
                    "hedge_changes": len(facts[key]["result"]["hedge_changes"]),
                    "all_kept": statuses.count("kept") == len(case["facts"]),
                    **{k: metrics[key][k] for k in ("words", "words_per_sentence", "verbatim_missing", "terms_missing")},
                    "tokens": sum(u.get("input_tokens", 0) + u.get("output_tokens", 0) for u in execution["usage"]),
                }
                if "unchanged" in metrics[key]:
                    row["unchanged"] = metrics[key]["unchanged"]
                if "downstream" in case:
                    check = downstream.get("%s/%s-%s" % (case["id"], arm, repeat))
                    if not check:
                        problems.append(key + ": missing downstream check")
                    else:
                        row["downstream_all_passed"] = check["all_passed"]
                        row["downstream_failed"] = [k for k, v in check["checks"].items() if not v]
                rows[key] = row

    def arm_case(case_id, arm):
        return [v for k, v in rows.items() if k.startswith("%s/%s/" % (case_id, arm))]

    by_case = {}
    for case in cases:
        positions = {arm: [] for arm in ARMS}
        for key, entry in rank.items():
            if key.split("/")[0] == case["id"]:
                for position, arm in enumerate(entry["arm_ranking"], 1):
                    if arm:
                        positions[arm].append(position)
        by_case[case["id"]] = {}
        for arm in ARMS:
            entries = arm_case(case["id"], arm)
            if not entries:
                continue
            summary = {
                "repeats": len(entries),
                "all_facts_kept": "%d/%d" % (sum(e["all_kept"] for e in entries), len(entries)),
                "facts_kept_mean": round(statistics.mean(e["kept"] for e in entries), 2),
                "facts_lost_or_distorted_total": sum(e["lost"] + e["distorted"] for e in entries),
                "additions_total": sum(e["additions"] for e in entries),
                "hedge_changes_total": sum(e["hedge_changes"] for e in entries),
                "words_mean": round(statistics.mean(e["words"] for e in entries)),
                "words_per_sentence_mean": round(statistics.mean(e["words_per_sentence"] for e in entries), 1),
                "verbatim_missing_total": sum(len(e["verbatim_missing"]) for e in entries),
                "terms_missing_total": sum(len(e["terms_missing"]) for e in entries),
                "readability_rank_mean": round(statistics.mean(positions[arm]), 2) if positions[arm] else None,
                "actor_tokens_mean": round(statistics.mean(e["tokens"] for e in entries)),
            }
            if "unchanged" in entries[0]:
                summary["unchanged"] = "%d/%d" % (sum(e["unchanged"] for e in entries), len(entries))
            if "downstream_all_passed" in entries[0]:
                summary["downstream_all_passed"] = "%d/%d" % (sum(e["downstream_all_passed"] for e in entries), len(entries))
                summary["downstream_failed_checks"] = sorted({c for e in entries for c in e["downstream_failed"]})
            by_case[case["id"]][arm] = summary
    source = {k: v["all_passed"] for k, v in downstream.items() if "/source-" in k}
    out = {"problems": problems, "by_case": by_case, "downstream_source_control": source, "rows": rows}
    (run / "results.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps({"problems": problems}, indent=2))
    raise SystemExit(1 if problems else 0)


if __name__ == "__main__":
    main()
