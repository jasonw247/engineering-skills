# Git and GitHub commands

Read this when you have to fetch the change yourself, or were asked to commit, push, or open or update a pull request. A patch or summary you were given is enough to draft from. Reading needs no permission. Each write needs its own request, which sets its target and scope: being asked to commit does not authorize a push, and being asked to push does not authorize opening a pull request. Before a write the request does not cover, stop and return the prepared message, title, or body with the steps that remain.

## Read the change

| Text | Read |
| --- | --- |
| Message for a pending commit | `git diff --staged`. When nothing is staged yet, `git diff -- <paths>` for the paths the request names, plus the contents of new files, which that diff omits. |
| Reworded message for an existing commit | `git show <commit>` |
| Title or description of an existing pull request | `gh pr diff <number> --repo OWNER/REPO` |
| Title or description of a pull request not opened yet | Save the head's commit ID, for a local branch `git rev-parse --verify 'refs/heads/<local>^{commit}'`, then `git diff <remote>/<base>...<commit>` for that commit, where `<remote>` is the remote of the repository the pull request will target |

A bare `git diff` shows only unstaged edits and is empty on a clean branch that holds a whole pull request. The three dots compare with the merge base, as GitHub does. A stale local base branch puts other people's commits into the diff, and so does a `<remote>/<base>` that has not been fetched recently. Say so when you could not confirm the base. The saved commit is what the text describes: the branch can move while you write, and a bare name resolves to a tag of the same name before the branch.

## Before a write

Read `git status`. If it reports a merge, cherry-pick, or revert in progress, stop and report it unless the request is to finish that operation. To finish one, use its own command, not a new commit: `GIT_EDITOR=true git merge --continue`, or the same with `cherry-pick` or `revert`. A plain `git commit` in the middle of a multi-commit cherry-pick or revert leaves the remaining commits unapplied. `GIT_EDITOR=true` accepts the prepared message without opening an editor and, unlike `-c core.editor=true`, still applies when the environment already sets `GIT_EDITOR`.

## Commit

`git commit` records the whole index. Before changing the index, read what is already staged (`git diff --staged`) and what staging the requested paths would add: `git diff -- <paths>`, plus the new files that diff omits, listed by `git ls-files --others --exclude-standard -- <paths>`.

- Asked to commit what is staged: commit it as it is. Stage nothing, even when a staged file has further unstaged edits.
- Otherwise stage the files whose changes all belong to the request, by file and not by directory, with `git add -- path/one path/two`, and leave out a file that holds none of it, such as an unrelated new file. When something outside the request is already staged, or a file mixes requested hunks with others, leave the index as you found it and ask. Do not use `git add -A` or `git add .` unless asked, or `git add -p`, which waits for interactive input.
- Read `git diff --staged` again before committing, and check it for secrets, credentials, and large generated files.
- Write the message to a temporary file and commit with `git commit -F <file>`.
- `-s` signs off as the identity that `git var GIT_COMMITTER_IDENT` prints; environment variables can override `user.name` and `user.email`. Add it only when the repository requires sign-off and the user has confirmed that this person certifies the change. When sign-off is required and that confirmation is missing, ask before committing. The same applies to a `Signed-off-by:` line written into the message. Where no sign-off is required, commit without one.
- Never use `--no-verify`. When a hook rejects a commit of what was already staged, report it and change nothing: restaging the repaired file would add its unstaged edits. Otherwise fix the cause, stage the fix under the rule above, and commit again.
- Do not amend, rebase, or force-push unless asked.
- Afterwards, read the result with `git log -1 --format=%B`. If something added a trailer that the repository's rules exclude, report it. Do not amend without agreement.

## Push

- Push only when asked: one commit to one destination you can name, with `git push --no-follow-tags --recurse-submodules=check <remote> <commit>:refs/heads/<branch>`. `<commit>` is the ID you saved when you read the diff, or for a push alone the branch's commit resolved the same way; a branch name or `HEAD` as the source publishes whatever it points to when the push runs. This form sets no upstream, so say so when the branch has none. A bare `git push` follows `push.default`, push refspecs, `push.followTags`, and `push.recurseSubmodules`, which can send other branches, tags, or submodule commits; `check` stops the push instead when a submodule commit it needs is unpublished.
- Use the remote and branch the request names; a remote alone means the same branch name there. When it names neither, push the same branch name to the upstream remote (`git config branch.<local>.remote`) if `git config branch.<local>.merge` prints `refs/heads/<local>`, or to the only remote if the branch has no upstream. Ask where to push in any other case, and when `git config branch.<local>.pushRemote`, `git config remote.pushDefault`, or `git config --get-all remote.<remote>.push` prints a value, because each sends a bare push somewhere else.
- Ask which destination is meant when `git remote get-url --push --all <remote>` prints more than one URL: the push would go to every one.
- Never force-push to a shared branch. If the push is rejected, report the divergence instead of overwriting it.

## Pull request

- Confirm the target repository and its default branch with `gh repo view OWNER/REPO --json nameWithOwner,defaultBranchRef`. The repository is an argument here; without it `gh` uses the checkout's repository, which in a fork may be the upstream. Pass `--repo OWNER/REPO` to every `gh pr` command, together with an explicit number, URL, or branch: `gh pr view --repo` without one is an error.
- Find the pull request the request means. For a number or URL: `gh pr view <number> --repo OWNER/REPO --json number,url,state,baseRefName,title,body`; asked to update one whose `state` is not `OPEN`, report the state instead of opening another. For a branch: `gh api --method GET --paginate repos/OWNER/REPO/pulls -f state=open -f "head=<head-owner>:<branch>" --jq '.[] | {number, url: .html_url, base: .base.ref, title, body}'`, adding `-f "base=<base>"` only when the request or the diff you read fixes the base. Pass the filters as `-f` fields, not in the URL: a branch name can contain `&`. `<head-owner>` owns the repository that holds the branch; without that prefix GitHub ignores the filter, and `gh pr list --head` cannot filter by owner. No output from a successful command means no such open pull request; a failed command does not. Asked to open a pull request, create one when there is none. Asked to update, edit a single match, report when there is none instead of creating, and ask which is meant when there are several.
- Create: `gh pr create --repo OWNER/REPO --draft --base <base> --head <branch> --title "<title>" --body-file <file>`, with the body written to a temporary file and `--head <user>:<branch>` when the branch is in a user's fork. `gh` 2.102.0 does not accept an organization there; for an organization-owned fork, report that and return the prepared title and body. Open it as a draft unless asked otherwise. Without `--head`, `gh` prompts to push or fork when the branch is not fully pushed. Before creating, check that the head repository holds the commit you described: `git ls-remote <url> refs/heads/<branch>` prints the commit ID you saved when you read the diff. `<url>` is a URL of the repository `--head` refers to, such as the one `git remote get-url --push <remote>` printed for the push; given a remote name, `ls-remote` reads the fetch URL, which can be a different repository. Give the full ref, because a bare branch name also matches `other/<branch>`. On any other output create nothing: report that the branch must be pushed first, or read the diff again when the branch moved after you read it.
- Update only the field the request covers: `gh pr edit <number> --repo OWNER/REPO --title "<title>"` or `gh pr edit <number> --repo OWNER/REPO --body-file <file>`. Passing both overwrites a title or description that nobody asked you to change.
- After a write in which you added or changed a closing keyword, report the linked issues GitHub recognized: `gh pr view <number> --repo OWNER/REPO --json closingIssuesReferences`.

## Report

Report the commit hashes, the pushed branch and the URL it went to, and the pull request URL. List each write skipped because it was not requested, with the text prepared for it.
