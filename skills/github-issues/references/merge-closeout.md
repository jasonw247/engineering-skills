# Merge closeout

Reconcile a merged pull request's issues with what actually merged. Propose every write first, and write only what is approved.

## Gather

```sh
gh pr view 57 --repo O/R --json state,mergedAt,mergeCommit,baseRefName,headRefName,url,body,commits,closingIssuesReferences
```

Stop if `state` is not `MERGED`. A closed but unmerged pull request delivers nothing, so its issues stay as they are. Otherwise read the rest:

```sh
gh repo view O/R --json defaultBranchRef
gh pr diff 57 --repo O/R          # the pull request's changes, with the TODO or FIXME lines it added
gh api graphql --paginate -f owner=O -f repo=R -F number=57 -f query='
  query($owner:String!,$repo:String!,$number:Int!,$endCursor:String){
    repository(owner:$owner,name:$repo){pullRequest(number:$number){
      reviewThreads(first:100,after:$endCursor){
        pageInfo{hasNextPage endCursor}
        nodes{id isResolved comments(first:100){pageInfo{hasNextPage} nodes{author{login} body url}}}}}}}'
```

- `gh pr view --json` has no review-thread field, so the threads need the GraphQL query. Keep the outer `pageInfo` ahead of `nodes`, because `--paginate` follows the first complete `pageInfo` in the response. A thread whose own `comments.pageInfo.hasNextPage` is true has replies that were not read; name it in the proposal as incomplete.
- The diff is what the pull request proposed. A conflict resolved at merge can drop part of it or add to it, and a later revert can undo it. Before a proposal that rests on the diff (closing an issue, reopening one, or filing a follow-up for a TODO it added), confirm the deciding lines where the claim lives: in the merged revision (`mergeCommit.oid`) for what this pull request delivered, and on the delivery branch as it is now for whether the criterion holds today. The delivery branch is the default branch unless the repository's release convention names another, such as a release branch for a backport. One read serves both when the revisions are the same. When a read is unavailable, drop the claim it would support, mark that row as unverified, and leave the issue's state as it is.
- `commits` holds at most the first 100. When it holds 100, read the total with `gh api repos/O/R/pulls/57 --jq .commits`, and when that is larger or the read fails, read the messages with `gh api --paginate repos/O/R/pulls/57/commits --jq '.[].commit.message'`. GitHub serves at most 250 of a pull request's commits, through REST or GraphQL, and reports no further page; name commit messages in the proposal as incompletely read when the total is larger than 250, or unknown and 250 were returned.
- When a read is unavailable, or a snapshot you were given lacks it, name the gap in the proposal instead of treating the source as empty.
- Collect the referenced issues, each as `owner/repo#N`, from these places:
  - `closingIssuesReferences`;
  - closing keywords, `Refs`, and `Part of` in the pull request body and in commit messages;
  - the source issue named by the branch, when the repository follows that convention.
- A closing keyword (`Closes`, `Fixes`, `Resolves`) closes an issue on merge only when the pull request targets the default branch. On any other base it is ignored. `Refs` and `Part of` close nothing. None of these tells you an issue's state now, because another pull request or a person may have closed it.
- So read each issue's current state, body, and parent: `gh issue view N --repo O/R --json state,stateReason,title,body,parent,subIssuesSummary`. On older `gh`, use the REST parent endpoint in [gh commands](gh-commands.md).
- A closed issue that this pull request references may have been reopened and closed again by someone else. Only for an issue you would propose reopening, read its latest close event:

```sh
gh api graphql -f owner=O -f repo=R -F number=41 -f query='
  query($owner:String!,$repo:String!,$number:Int!){
    repository(owner:$owner,name:$repo){issue(number:$number){
      timelineItems(last:1,itemTypes:[CLOSED_EVENT]){nodes{... on ClosedEvent{
        createdAt stateReason actor{login}
        closer{__typename ... on PullRequest{number repository{nameWithOwner}}}}}}}}}'
```

  Attribute the closure to this pull request only when `closer` is a `PullRequest` with its repository and number. For any other result, report the `actor` and `stateReason`.

## Decide

| Situation | Proposed action |
| --- | --- |
| Closed by a keyword on merge | Nothing, except updating the parent if this was its last open child |
| Open; the PR fully delivers it, but no keyword fired (missing keyword or non-default base) | Close as completed, with a comment linking the PR, only when the criterion also holds on the delivery branch now. For a non-default base, that means once the change has reached the delivery branch |
| Open; partly delivered | Comment with what landed and what remains, and leave it open. Tick acceptance criteria only with approval |
| Closed, but the PR did not deliver it | Propose reopening, with a comment and the evidence, only when the latest close event is attributed to this pull request and the unmet criterion still fails on the delivery branch now. Otherwise leave it closed and report who closed it, or that you could not check the delivery branch |
| Parent whose children are all closed | Check its "done when" criteria, then propose closing it |

## Follow-ups

Look for deferred scope in these places:

- the pull request's Follow-ups section;
- review threads that were left unresolved, or resolved with a reply that defers the work;
- TODO or FIXME comments that the diff added;
- acceptance criteria the merged change did not meet.

Search for existing issues before drafting a new one. Write each follow-up in the [issue format](issue-format.md), linking the merged pull request as context. A follow-up of work under a parent becomes a sub-issue of that parent.

## Propose

Present one table, followed by the drafted follow-up issues:

| Issue | Current state | Proposed action | Evidence |
| --- | --- | --- | --- |

## Write, after approval

Carry out each approved row as approved, and nothing else: a row approved for a comment gets a comment and keeps its state.

1. Create the approved follow-up issues and link them as sub-issues or dependencies, so that comments can cite them and each parent's list of children is current.
2. Post the approved comments.
3. Close or reopen the issues approved for that, each after its comment, so the explanation exists even if the state change fails.
4. Close a parent last. First read all of its children again (`subIssuesSummary`, or the paginated REST list) and check its "done when" criteria, and leave it open when any child is open.

Report each issue's final state and the links that were created. Never close, reopen, relabel, or edit issues or comments outside the approved set.
