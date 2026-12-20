# Issue tracker: GitHub

The backlog, the specs and the tickets of this repo are GitHub issues in `lawriec/lost-media-search-plugin`.
Use the `gh` CLI.
It finds the repo from `git remote -v`.

## Operations

- Create an issue: `gh issue create --title "..." --body "..."`.
  Use a heredoc for a body with more than one line.
- Read an issue: `gh issue view <number> --json number,title,body,labels,comments`.
- List issues: `gh issue list --state open --json number,title,labels`.
  Add `--label` to filter.
- Comment: `gh issue comment <number> --body "..."`.
- Add or remove a label: `gh issue edit <number> --add-label "..."` or `--remove-label "..."`.
- Close: `gh issue close <number> --comment "..."`.
- Make a child issue: `gh issue create --parent <parent> ...`.
  If the `gh` version does not have `--parent`, put `Part of #<parent>` at the top of the child body.
- Record that one issue blocks another: `gh api --method POST repos/lawriec/lost-media-search-plugin/issues/<child>/dependencies/blocked_by -F issue_id=<blocker-id>`.
  The `<blocker-id>` is the database id, from `gh api repos/lawriec/lost-media-search-plugin/issues/<number> --jq .id`.

## Rules

- "Note that for later" means: create an issue at once, with no question, and give its number.
  The title is one line.
  The body has at most 3 lines and a link to the file or the commit.
- A spec is one issue.
  Its tickets are child issues, and the blocking links give the order.
- Put no `TODO` or `FIXME` in code.
  Create an issue.
- Pull requests are not triage items.
  Only issues go through triage.
