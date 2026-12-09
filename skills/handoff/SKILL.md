---
name: handoff
description: Capture verified workspace state, key decisions, ruled-out approaches, and exact next steps in an untracked handoff document so another session or agent can resume active work cleanly. Use when pausing work, switching sessions, or handing a branch to another agent; not for writing commit messages or PR descriptions, conducting a session retrospective, or writing permanent project documentation.
disable-model-invocation: true
---

# Session handoff

## Steps

1. **Verify workspace state from disk.** In a Git worktree, run `git --no-optional-locks status --porcelain=v1 --branch --untracked-files=all`, `git log -1 --oneline`, and `git stash list`. Status paths are relative to the checkout root (`git rev-parse --show-toplevel`), not the current directory: limit a diff to one with `git -C <root>`, because a pathspec that matches nothing prints an empty diff without an error. The first status column is staged and the second unstaged; `U` in either column, `AA`, or `DD` is an unresolved conflict. For the task's files, read `git diff --cached` and `git -c diff.autoRefreshIndex=false diff`, and record what a commit would include and what would stay in the working tree. The flags keep these reads from rewriting the index. Outside Git, list the task's files instead. Label any item not freshly confirmed as `unverified`.
2. **Choose a durable, untracked save path.** Save a file only when the user asked you to write or save a handoff, not in the reply, or approved saving one; otherwise return the brief as text and skip the path steps. A path the user requested wins; when it is under `$TMPDIR` or `/tmp`, warn that OS temp folders are cleared on reboot or periodic cleanup. Otherwise use the first of these that is writable and not under a temp folder:
   - The repository's documented handoff convention. For a path inside the checkout and not under `<git-common-dir>`, skip it when `git -C <root> ls-files -- <root-relative path>` prints it (tracked), or when the user asked for an unchanged `git status` and `git -C <root> check-ignore -q <root-relative path>` fails.
   - In a Git repository, `<git-common-dir>/handoffs/<task-slug>.md`. Resolve `<git-common-dir>` with `git rev-parse --path-format=absolute --git-common-dir` (Git 2.31 or later; on older Git, resolve the relative output against the current directory). All worktrees share that directory, and it stays out of `git status`.
   - `~/.local/state/agent-handoffs/<project>-<task-slug>.md` (or `%LOCALAPPDATA%\agent-handoffs\` on Windows).

   When the chosen file already exists, read its goal and update it in place for the same task. For a different task, choose another name where the name is yours or the convention allows one; when the user or the convention fixes the name, ask before replacing the file.
3. **Redact secrets and follow retention rules.** Replace every API key, token, password, cookie, connection string, or PII value with `<REDACTED>`. Omit raw conversation transcripts and internal reasoning, and link to existing specs, plans, issues, commits, or diffs by path or URL instead of copying their full text.
4. **Include what the next session needs**:
   - Goal and completion criteria: what the task delivers and what remains.
   - Verified workspace state: checkout path and running background tasks, and in Git the branch, base branch, HEAD commit, staged, unstaged, and untracked files, and stashes.
   - Checks run: exact commands executed on the current tree with pass/fail results, plus checks not yet run since the last edit.
   - Decisions and constraints: settled choices with their reasons, and boundaries the next session must keep.
   - Ruled-out approaches: dead ends already tried and why each failed.
   - Next steps in order, starting with the first concrete command or file edit to run.
5. **Report** the saved file's absolute path, when you saved one, and a two-line summary of current status and next action.
