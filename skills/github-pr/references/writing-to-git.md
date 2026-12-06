# Git and GitHub commands

Read this when you have to fetch the change yourself, or were asked to commit, push, or open or update a pull request. A patch or summary you were given is enough to draft from. Reading needs no permission. Each write needs its own request: being asked to commit does not authorize a push, and being asked to push does not authorize opening a pull request.

## Read the change

| Text | Read |
| --- | --- |
| Message for a pending commit | `git diff --staged`. When nothing is staged yet, `git diff -- <paths>` for the paths the request names, plus the contents of new files, which that diff omits. |
| Reworded message for an existing commit | `git show <commit>` |
| Title or description of an existing pull request | `gh pr diff <number> --repo OWNER/REPO` |
| Title or description of a pull request not opened yet | `git diff <remote>/<base>...<head>`, where `<remote>` is the remote of the repository the pull request will target |

A bare `git diff` shows only unstaged edits and is empty on a clean branch that holds a whole pull request. The three dots compare with the merge base, as GitHub does. A stale local base branch puts other people's commits into the diff, and so does a `<remote>/<base>` that has not been fetched recently. Say so when you could not confirm the base.

## Before a write

Read `git status`. If it reports a merge, cherry-pick, or revert in progress, stop and report it unless the request is to finish that operation. To finish one, use its own command, not a new commit: `GIT_EDITOR=true git merge --continue`, `GIT_EDITOR=true git cherry-pick --continue`, or `GIT_EDITOR=true git revert --continue`. A plain `git commit` in the middle of a multi-commit cherry-pick or revert leaves the remaining commits unapplied. Each `--continue` opens an editor for the prepared message. `GIT_EDITOR=true` accepts that message without one and, unlike `-c core.editor=true`, still applies when the environment already sets `GIT_EDITOR`.

## Commit

`git commit` records the whole index. Before changing the index, read what is already staged (`git diff --staged`) and what staging the requested paths would add: `git diff -- <paths>`, plus the new files that diff omits, listed by `git ls-files --others --exclude-standard -- <paths>`.

- Asked to commit what is staged: commit it as it is. Stage nothing, even when a staged file has further unstaged edits.
- Otherwise stage the files you read, by file and not by directory, with `git add -- path/one path/two`, and only when nothing outside the request is already staged and every hunk and new file in them belongs to the request. When either condition fails, leave the index as you found it and ask. Do not use `git add -A` or `git add .` unless asked, or `git add -p`, which waits for interactive input.
- Read `git diff --staged` again before committing, and check it for secrets, credentials, and large generated files.
- Write the message to a temporary file and commit with `git commit -F <file>`.
- `-s` signs off as the identity that `git var GIT_COMMITTER_IDENT` prints; environment variables can override `user.name` and `user.email`. Add it only when the repository requires sign-off and the user has confirmed that this person certifies the change. When sign-off is required and that confirmation is missing, ask before committing. The same applies to a `Signed-off-by:` line written into the message. Where no sign-off is required, commit without one.
- Never use `--no-verify`. If a hook fails, fix the cause, restage, and create the commit again.
- Do not amend, rebase, or force-push unless asked.
- Afterwards, read the result with `git log -1 --format=%B`. If something added a trailer that the repository's rules exclude, report it. Do not amend without agreement.

## Push

- Push only when asked, and push exactly one branch to a destination you can name: `git push --no-follow-tags <remote> HEAD:refs/heads/<branch>`. A bare `git push` follows `push.default`, push refspecs, and `push.followTags`, which can send other branches or tags.
- The destination is the one the request names. Otherwise run `git push --dry-run --porcelain`. It updates nothing on the remote, though it does run the pre-push hook, and its `To` line and ref lines show where the repository's configuration sends a bare push. Use the remote with that URL and the destination ref on the current branch's line. When the dry run fails for lack of an upstream and the repository has one remote, push the current branch name there and add `-u`. For any other failure, ask.
- Never force-push to a shared branch. If the push is rejected, report the divergence instead of overwriting it.

## Pull request

- Confirm the target repository and its default branch with `gh repo view OWNER/REPO --json nameWithOwner,defaultBranchRef`. The repository is an argument here; without it `gh` uses the checkout's repository, which in a fork may be the upstream. Pass `--repo OWNER/REPO` to every `gh pr` command, together with an explicit number, URL, or branch: `gh pr view --repo` without one is an error.
- Find the pull request the request means. For a number or URL: `gh pr view <number> --repo OWNER/REPO --json number,url,state,baseRefName,title,body`; asked to update one whose `state` is not `OPEN`, report the state instead of opening another. For a branch: `gh pr list --repo OWNER/REPO --head <branch> --base <base> --state open --json number,url,baseRefName,headRepositoryOwner,title,body`. An empty list means no open pull request joins that head and base; a failed command does not. Another fork's branch of the same name also matches, so check `headRepositoryOwner`. Asked to open a pull request, create one when the list is empty. Asked to update, report an empty list instead of creating.
- Write the body to a temporary file and pass it with `--body-file`, which avoids shell escaping problems.
- Create: `gh pr create --repo OWNER/REPO --draft --base <base> --head <branch> --title "<title>" --body-file <file>`, with `--head <user>:<branch>` when the branch is in a user's fork. `gh` 2.102.0 does not accept an organization there; for an organization-owned fork, report that and return the prepared title and body. Open it as a draft unless asked otherwise. Without `--head`, `gh` prompts to push or fork when the branch is not fully pushed. Before creating, check that the head repository holds the commit you described: `git ls-remote <head-remote> refs/heads/<branch>` prints the hash of `git rev-parse <head>`, where `<head>` is the local branch or commit you read the diff from. Give the full ref, because a bare branch name also matches `other/<branch>`. When the hashes differ and no push was requested, create nothing and report that the branch must be pushed first.
- Update only the field the request covers: `gh pr edit <number> --repo OWNER/REPO --title "<title>"` or `gh pr edit <number> --repo OWNER/REPO --body-file <file>`. Passing both overwrites a title or description that nobody asked you to change.
- After a write in which you added or changed a closing keyword, report the linked issues GitHub recognized: `gh pr view <number> --repo OWNER/REPO --json closingIssuesReferences`.

## Report

Report the commit hashes, the pushed branch, and the pull request URL. List any write that was skipped because it was not requested.
