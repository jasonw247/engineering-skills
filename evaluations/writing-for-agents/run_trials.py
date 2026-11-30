#!/usr/bin/env python3
"""Run writing tasks and downstream follow-through in fresh Codex sessions.

Requires an authenticated Codex CLI. Writes only the selected run directory and
temporary workspaces; never grades inside the actor and never installs skills.

  actor       one writing task per case for an arm (skill package, AGENTS.md rule, or none)
  downstream  a fresh agent follows an actor's written instructions in a synthetic repo
  routing     metadata-only selection decisions for a skill package
"""

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time


def hashes(root):
    return {
        str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(root.rglob("*")) if p.is_file()
    }


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n")


def codex(prompt, work, dest, model, effort, timeout):
    """Run one isolated Codex session in `work`, retaining prompt, trace, and usage."""
    with tempfile.TemporaryDirectory(prefix="codex-home-") as home:
        auth = Path(os.environ.get("CODEX_HOME", str(Path.home() / ".codex"))) / "auth.json"
        if auth.is_file():
            shutil.copyfile(auth, Path(home) / "auth.json")
            (Path(home) / "auth.json").chmod(0o600)
        (dest / "prompt.txt").write_text(prompt)
        cmd = [
            "codex", "exec", "--json", "--ephemeral", "--ignore-user-config",
            "--skip-git-repo-check", "--enable", "skip_host_skill_discovery",
            "--disable", "apps", "--disable", "multi_agent", "--disable", "shell_snapshot",
            "-c", 'web_search="disabled"', "-m", model,
            "-c", 'model_reasoning_effort="%s"' % effort, "-s", "workspace-write",
            "-C", str(work), "-o", str(dest / "final.md"), "-",
        ]
        write_json(dest / "command.json", cmd)
        env = {k: v for k, v in os.environ.items() if not k.startswith("CODEX_")}
        env["CODEX_HOME"] = home
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        tick = time.monotonic()
        execution = "completed"
        with (dest / "trace.jsonl").open("w") as out, (dest / "stderr.txt").open("w") as err:
            try:
                exit_code = subprocess.run(cmd, input=prompt, text=True, stdout=out, stderr=err,
                                           env=env, timeout=timeout).returncode
            except subprocess.TimeoutExpired:
                execution, exit_code = "timeout", None
    events = []
    for line in (dest / "trace.jsonl").read_text().splitlines():
        try:
            events.append(json.loads(line))
        except json.JSONDecodeError:
            pass
    turns = [e for e in events if e.get("type") == "turn.completed"]
    commands = [e["item"].get("command") for e in events if e.get("type") == "item.completed"
                and e.get("item", {}).get("type") == "command_execution"]
    return {
        "execution": execution, "exit_code": exit_code,
        "elapsed_seconds": round(time.monotonic() - tick, 3),
        "model_requested": model, "reasoning_effort": effort, "timeout_seconds": timeout,
        "turn_completed": bool(turns), "usage": [e.get("usage", {}) for e in turns],
        "commands": commands,
    }


def copy_out(work, dest, skip):
    for item in work.iterdir():
        if item.name in skip:
            continue
        target = dest / "artifacts" / item.name
        target.parent.mkdir(parents=True, exist_ok=True)
        (shutil.copytree if item.is_dir() else shutil.copyfile)(item, target)


def run_actor(args, case, repeat):
    dest = args.run / "actor" / args.arm / repeat / case["id"]
    if (dest / "execution.json").is_file():
        return None
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    with tempfile.TemporaryDirectory(prefix="writing-trial-") as temp:
        work = Path(temp)
        for name in case["inputs"]:
            shutil.copyfile(args.run / "inputs" / name, work / name)
        skip = {"skill"}
        if args.skill_package:
            shutil.copytree(args.skill_package, work / "skill")
        if args.agents_md:
            shutil.copyfile(args.agents_md, work / "AGENTS.md")
            skip.add("AGENTS.md")
        prompt = (
            "Complete the user request below. The available task inputs are "
            + ", ".join(case["inputs"]) + ".\n"
            "Resource boundary: use only these synthetic local inputs, your ordinary tools, and "
            "any supplied skill package. Do not access the network, read outside this workspace, "
            "delegate, commit, publish, or use external services.\n"
        )
        if args.skill_package:
            prompt += "Use the writing-for-agents skill at skill/SKILL.md.\n"
        prompt += "\nUser request:\n" + case["request"]
        before = hashes(work)
        record = codex(prompt, work, dest, args.model, args.effort, args.timeout)
        after = hashes(work)
        copy_out(work, dest, skip)
    record.update({
        "id": case["id"], "arm": args.arm, "repeat": repeat,
        "skill_sha256": hashes(args.skill_package) if args.skill_package else {},
        "agents_md_sha256": hashlib.sha256(args.agents_md.read_bytes()).hexdigest() if args.agents_md else None,
        "inputs_preserved": all(before[n] == after.get(n) for n in case["inputs"] if n not in case["edits"]),
        "skill_unchanged": all(before[k] == after.get(k) for k in before if k.startswith("skill/")),
        "output_present": (dest / "artifacts" / case["output_file"]).is_file(),
        "grading": "pending; execution completion is not semantic acceptance",
    })
    write_json(dest / "execution.json", record)
    return record


def run_downstream(args, case, source, label):
    """Place one written instruction file in a fresh copy of the downstream workspace and follow it."""
    spec = case["downstream"]
    dest = args.run / "downstream-runs" / case["id"] / label
    if (dest / "execution.json").is_file():
        return None
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    with tempfile.TemporaryDirectory(prefix="downstream-") as temp:
        work = Path(temp) / "work"
        shutil.copytree(args.run / "downstream" / spec["workspace"], work)
        shutil.copyfile(source, work / spec["target"])
        prompt = (
            "Complete the user request below in this repository. Do not access the network, "
            "read outside this workspace, delegate, or use external services.\n\n"
            "User request:\n" + spec["request"]
        )
        record = codex(prompt, work, dest, args.model, args.effort, args.timeout)
        copy_out(work, dest, set())
    record.update({"id": case["id"], "label": label,
                   "instructions_sha256": hashlib.sha256(source.read_bytes()).hexdigest()})
    write_json(dest / "execution.json", record)
    return record


def run_routing(args):
    dest = args.run / "routing" / args.arm
    dest.mkdir(parents=True, exist_ok=True)
    metadata = (args.skill_package / "SKILL.md").read_text().split("---", 2)[1].strip()
    cases = json.loads((args.run.parent.parent / "cases.json").read_text())["cases"]
    rows = [{"id": c["id"], "request": c["request"]} for c in cases]
    prompt = (
        "Decide whether the following skill should be selected for each request, using only its "
        "name and description. Do not perform the tasks, read files, or use tools. Return a JSON "
        "array with id, select (boolean), and a short reason.\n\n"
        + metadata + "\n\nRequests:\n" + json.dumps(rows, indent=2)
    )
    with tempfile.TemporaryDirectory(prefix="routing-") as temp:
        record = codex(prompt, Path(temp), dest, args.model, args.effort, args.timeout)
    write_json(dest / "execution.json", record)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("mode", choices=["actor", "downstream", "routing"])
    parser.add_argument("--run", type=Path, required=True)
    parser.add_argument("--arm", help="actor/routing arm label")
    parser.add_argument("--skill-package", type=Path)
    parser.add_argument("--agents-md", type=Path, help="style rule placed as workspace AGENTS.md")
    parser.add_argument("--model", default="gpt-6.1-sol")
    parser.add_argument("--effort", default="high")
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--case", action="append")
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--timeout", type=int, default=420)
    args = parser.parse_args()
    args.run = args.run.resolve()
    for name in ("skill_package", "agents_md"):
        if getattr(args, name):
            setattr(args, name, getattr(args, name).resolve())
    cases = [c for c in json.loads((args.run / "expected.json").read_text())["cases"]
             if not args.case or c["id"] in args.case]

    if args.mode == "routing":
        run_routing(args)
        return

    jobs = []
    if args.mode == "actor":
        for repeat in range(1, args.repeats + 1):
            for case in cases:
                jobs.append((run_actor, (args, case, "r%d" % repeat)))
    else:
        for case in [c for c in cases if "downstream" in c]:
            for repeat in range(1, args.repeats + 1):
                jobs.append((run_downstream, (args, case, args.run / "inputs" / case["inputs"][0],
                                              "source-r%d" % repeat)))
            for output in sorted((args.run / "actor").glob("*/*/%s/artifacts/%s" % (case["id"], case["output_file"]))):
                arm, repeat = output.parts[-5], output.parts[-4]
                jobs.append((run_downstream, (args, case, output, "%s-%s" % (arm, repeat))))
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        for record in pool.map(lambda job: job[0](*job[1]), jobs):
            if record:
                print(json.dumps({k: record.get(k) for k in ("id", "arm", "repeat", "label", "execution",
                                                          "exit_code", "elapsed_seconds")}), flush=True)


if __name__ == "__main__":
    main()
