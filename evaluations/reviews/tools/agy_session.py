"""Run one review through the Antigravity CLI (`agy`) in headless mode, shaped like codex_session.codex.

The review runs in a disposable clone of the committed repository with the CLI's terminal sandbox on,
so nothing it does can reach the working checkout. Antigravity's Additional Terms (Section 6) permit
calling the unmodified CLI in headless mode as a tool from another harness.
"""
import json, subprocess, tempfile, time
from pathlib import Path


def agy(prompt, repo, dest, model, schema, timeout=1500, clone_repo=True):
    dest = Path(dest); dest.mkdir(parents=True, exist_ok=True)
    (dest / "prompt.txt").write_text(prompt)
    (dest / "schema.json").write_text(json.dumps(schema))
    tick = time.monotonic(); status, code = "completed", None
    with tempfile.TemporaryDirectory(prefix="agy-review-") as temp:
        if clone_repo:
            clone = Path(temp) / "repo"
            subprocess.run(["git", "clone", "-q", str(repo), str(clone)], check=True)
        else:
            clone = Path(repo)
        cmd = ["agy", "-p", prompt, "--model", model, "--sandbox", "--output-format", "json",
               "--json-schema", str(dest / "schema.json"), "--print-timeout", "%ds" % timeout]
        with (dest / "stdout.json").open("w") as out, (dest / "stderr.txt").open("w") as err:
            try:
                code = subprocess.run(cmd, cwd=clone, stdout=out, stderr=err, text=True, timeout=timeout + 60).returncode
            except subprocess.TimeoutExpired:
                status = "timeout"
        changed = subprocess.run(["git", "status", "--porcelain"], cwd=clone, capture_output=True, text=True).stdout
    try:
        result = json.loads((dest / "stdout.json").read_text())
    except ValueError:
        result = {}
    if result.get("structured_output") is not None:
        (dest / "final.md").write_text(json.dumps(result["structured_output"]))
    elif status == "completed":
        status = "no structured output"
    record = {"execution": status, "exit_code": code, "elapsed_seconds": round(time.monotonic() - tick, 1),
              "model": model, "usage": result.get("usage", {}), "denied_actions": result.get("denied_actions", []),
              "files_changed_in_clone": changed.splitlines()}
    (dest / "execution.json").write_text(json.dumps(record, indent=2) + "\n")
    return record
