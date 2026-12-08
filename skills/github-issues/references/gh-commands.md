# gh commands

Identify every issue as `owner/repo#N` from the first read to the last write, and name the repository in each command: `--repo O/R` on `gh issue`, `gh pr`, and `gh label`; an argument on `gh repo view`; the path or the GraphQL variables on `gh api`, which has no `--repo`. A bare number resolves in whatever repository `gh` infers from the checkout, which in a fork can be the upstream, and a pull request can reference an issue in another repository. On GitHub Enterprise, use `--repo HOST/O/R` and `gh api --hostname HOST`.

The issue type, sub-issue, and relationship flags were added in `gh` 2.94.0. Before using one, check that `gh issue create --help` or `gh issue edit --help` lists it, and use the REST fallback below when it does not.

## Repository and metadata

```sh
gh repo view O/R --json nameWithOwner,defaultBranchRef   # the repository is an argument; this command has no --repo
gh label list --repo O/R --limit 200 --json name,description
gh issue list --repo O/R --state all --search "retry budget in:title" --json number,title,state
gh pr list --repo O/R --state merged --limit 50 --json number,title,additions,deletions,changedFiles
gh issue view 40 --repo O/R --json state,issueType,parent,subIssues,subIssuesSummary,blockedBy
```

Issue templates and forms live in `.github/ISSUE_TEMPLATE/`.

## Create and link

Write each body to a file first, then create the issue:

```sh
gh issue create --repo O/R --title "Cap sync retries with a per-client budget" \
  --body-file issue.md --label enhancement
gh issue create --repo O/R --title "..." --body-file child.md --parent 40 --blocked-by 41
gh issue edit 40 --repo O/R --add-sub-issue 42,43
gh issue edit 43 --repo O/R --add-blocked-by 42
```

Set the issue type with `--type Bug`. If `gh issue create --help` does not list `--type`, use the REST API instead: `gh api repos/O/R/issues -f title=... -F body=@issue.md -f type=Bug`. `-F` reads `@file`; `-f` sends the text literally. Use only types the repository defines.

## REST fallback for relations

The sub-issue and dependency endpoints take the issue's database id, not its number:

```sh
id=$(gh api repos/O/R/issues/43 --jq .id)
gh api -X POST repos/O/R/issues/40/sub_issues -F sub_issue_id="$id"     # 43 becomes a child of 40
gh api -X POST repos/O/R/issues/43/dependencies/blocked_by \
  -F issue_id="$(gh api repos/O/R/issues/42 --jq .id)"                  # 43 is blocked by 42
gh api repos/O/R/issues/43/parent                  # read a child's parent
gh api --paginate repos/O/R/issues/40/sub_issues   # list children; without --paginate only the first page
```

- A parent can have up to 100 sub-issues, and nesting can go up to 8 levels deep.
- The parent and the child must belong to the same owner.
- Pace bulk writes to avoid secondary rate limits.

## Comment and close

```sh
gh issue comment 41 --repo O/R --body-file closeout.md
gh issue close 41 --repo O/R --reason completed          # or: --reason "not planned"
```

Post the comment with its own command before closing. Do not rely on `gh issue close --comment`: when the issue is already closed, the command returns before posting the comment.

## Shell quoting

In zsh, quote array fields such as `-f 'labels[]=bug'`, because `[]` is a glob pattern.
