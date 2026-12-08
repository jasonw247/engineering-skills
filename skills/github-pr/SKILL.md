---
name: github-pr
description: Write commit messages, pull request titles, and pull request descriptions that follow the repository's conventions, explain the change to a human reader, and carry no tool attribution. Use when writing or rewriting a commit message, PR title, or PR description, including the text for a commit or pull request you were asked to create. Not for reviewing a change, splitting it into smaller pull requests, creating or closing issues, or changing a pull request's labels, reviewers, or base branch.
---

# Commit and pull request text

Write for the person who reviews the change, merges it, or finds it in history months later. Describe what the text will be attached to, not the working tree or the session's chronology: the staged change for a pending commit, that commit's own change when rewording one, and for a pull request the whole difference between its head and the base branch. In a stage without tools, use the diff or summary you were given.

Read [Git and GitHub commands](references/writing-to-git.md) when you have to fetch one of those changes yourself, and before any commit, push, or pull request write you were asked to make.

## Follow the repository's convention

An instruction in the request about form or content comes first; report it when it conflicts with a rule that a repository check enforces.

Otherwise, for each text, use the first of these that exists:

1. Rules written for it: commitlint or similar configuration for commit messages, the pull request template for descriptions, and whatever CONTRIBUTING, repository agent instructions, `.github/copilot-instructions.md`, or `.github/instructions/` say about either.
2. A consistent history: when recent commit subjects (or merged PR titles, for a title) share a form, that form is the convention, even if it is not Conventional Commits.
3. Otherwise Conventional Commits: `type(scope)!: summary`, with a scope that is a noun from the repository's own vocabulary.

## Commit messages

- Subject: imperative, 72 characters or fewer, no trailing period.
- Body, only when the subject does not make the reason obvious: the problem, the approach chosen, and any consequence a later reader needs. Wrap at 72 characters. Do not list files or narrate how the edit was made.
- A change that needs two types is probably two commits.
- Breaking change under Conventional Commits: add `!` and a `BREAKING CHANGE:` footer that states the migration.
- Footers use `Token: value` form, for example `Refs: #123`.

Read the [commit message examples](references/commit-message.md) for a body rewritten from session narration, a squash-merge message, or a sign-off.

## Attribution and sign-off

Do not add any of these to commits, PR titles, or PR descriptions unless the repository's rules require them: `Co-Authored-By` lines for tools or models, "Generated with" lines, emoji or tool footers, harness markers, or model names.

A Developer Certificate of Origin sign-off is the human committer's certification, not attribution. Keep existing `Signed-off-by:` lines. When CONTRIBUTING or a DCO check requires sign-off, say that the commit needs the committer's sign-off, and write the line only for a person the user has confirmed is certifying the change. A history in which every commit is signed off, with no stated rule, is a reason to ask. Keep `Co-authored-by` for human co-authors who actually contributed.

## Pull request title

State the net change of the whole pull request in the repository's form, not the last commit or the original plan. Revise the title when the scope changes.

When pull requests are squash-merged, the title usually becomes the commit subject on the default branch, so write it in the commit convention. Under GitHub's default setting, a single-commit PR uses that commit's own title and message instead, so keep the two consistent.

## Pull request description

When the repository has a pull request template, keep its headings and checkboxes and fill them in using the guidance below. Otherwise use these sections and leave out any that would be empty:

1. **Summary**: two to four plain sentences on what changes for users or maintainers, and why.
2. **Changes**: the material changes grouped by behavior or concern, so a reader can follow them without opening the code. Name a file only when that helps a reviewer find something. Never list the changed files as an inventory.
3. **Impact**: who or what is affected, any compatibility or migration needs, the risk and blast radius, and how easy the change is to reverse.
4. **Rationale**: why this approach and which alternatives were rejected. Include it only when the choice is not obvious.
5. **Verification**: the checks actually run on this candidate and their results, and what remains unverified. Do not tick boxes that a human or CI must confirm.
6. **Linked issues**: link only issues that the request, branch, or commits identify. A closing keyword (`Closes`, `Fixes`, `Resolves`) closes an issue on merge only when the pull request targets the repository's default branch, so use one only there and only when the PR fully resolves the issue: one keyword per issue (`Closes #1, closes #2`), and `owner/repo#N` across repositories. For any other base, such as a stacked PR, write `Refs #N`; the issue is closed once the change reaches the default branch or meets the repository's release convention. For a partial resolution write `Part of #N`. When the base or the extent is unknown, write `Refs #N` and say which fact is missing.
7. **Follow-ups**: deferred scope, if any.

When new commits arrive, rewrite the description to match the net diff instead of appending a changelog. Read the [pull request description example](references/pr-description.md) when rewriting a description that lists files.

## Deliver

Return the requested commit message, PR title, or PR description ready to use, together with any convention or issue link you could not confirm. When the caller expects structured output, put the text in the fields it asks for. Drafting text does not authorize committing, pushing, or publishing.

For maintainers of this package: [source provenance](references/sources.md).
