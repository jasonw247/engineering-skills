"""Shared Codex session helper for trials and astra reviews (scratch tooling, not part of the repo)."""
import json, os, shutil, subprocess, tempfile, time
from pathlib import Path


def codex(prompt, work, dest, model, effort, sandbox="workspace-write", schema=None, timeout=900):
    dest = Path(dest); dest.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="codex-home-") as home:
        auth = Path(os.environ.get("CODEX_HOME", str(Path.home() / ".codex"))) / "auth.json"
        if auth.is_file():
            shutil.copyfile(auth, Path(home) / "auth.json"); (Path(home) / "auth.json").chmod(0o600)
        (dest / "prompt.txt").write_text(prompt)
        cmd = ["codex", "exec", "--json", "--ephemeral", "--ignore-user-config", "--skip-git-repo-check",
               "--enable", "skip_host_skill_discovery", "--disable", "apps", "--disable", "multi_agent",
               "--disable", "shell_snapshot", "-c", 'web_search="disabled"', "-m", model,
               "-c", 'model_reasoning_effort="%s"' % effort, "-s", sandbox, "-C", str(work),
               "-o", str(dest / "final.md")]
        if schema:
            (dest / "schema.json").write_text(json.dumps(schema))
            cmd += ["--output-schema", str(dest / "schema.json")]
        cmd.append("-")
        env = {k: v for k, v in os.environ.items() if not k.startswith("CODEX_")}
        env["CODEX_HOME"] = home; env["PYTHONDONTWRITEBYTECODE"] = "1"
        tick = time.monotonic(); status = "completed"
        with (dest / "trace.jsonl").open("w") as out, (dest / "stderr.txt").open("w") as err:
            try:
                code = subprocess.run(cmd, input=prompt, text=True, stdout=out, stderr=err, env=env, timeout=timeout).returncode
            except subprocess.TimeoutExpired:
                status, code = "timeout", None
    events = []
    for line in (dest / "trace.jsonl").read_text().splitlines():
        try: events.append(json.loads(line))
        except json.JSONDecodeError: pass
    turns = [e for e in events if e.get("type") == "turn.completed"]
    commands = [e["item"].get("command") for e in events if e.get("type") == "item.completed"
                and e.get("item", {}).get("type") == "command_execution"]
    record = {"execution": status, "exit_code": code, "elapsed_seconds": round(time.monotonic() - tick, 1),
              "model": model, "effort": effort, "usage": [e.get("usage", {}) for e in turns], "commands": commands}
    (dest / "execution.json").write_text(json.dumps(record, indent=2) + "\n")
    return record
