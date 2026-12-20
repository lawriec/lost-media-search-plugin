# Lost media search: development

This repo holds the `lost-media-search` plugin and the harness that develops it.
The plugin is in `plugins/lost-media-search/`, and only that folder ships to a user.
All other files are for development.

Set up with `uv run task install`.
`uv run task --list` gives each command.

## Rules

- Write all prose in ASD-STE100 Simplified Technical English, Issue 9: docs, skills, comments, commit messages and pull requests.
- Do each piece of work in a git worktree at `.claude/worktrees/<branch>`, on a branch `<type>/<slug>`, where `<type>` is a Conventional Commits type.
- Use test-driven development: write one test, see it fail for the correct reason, then write the code that makes it pass.
  Coverage of `harness/` is 100%.
- Correct the code when a gate fails, and keep each gate as strong as it is.
  A gate is a hook, a CI check, a linter rule, a limit, the coverage level or a baseline.
  If a gate seems wrong, stop and tell the user.
  Do not use `--no-verify`, and do not add an ignore rule or a suppression comment.
- Keep comments few.
  Write a comment only to give the reason for a decision that is not the obvious approach.
  Public modules, classes and functions have a docstring, and the code itself tells what it does.
- Before you open a pull request, review your own diff against this file and the issue.
  Record each finding and its result in the Review section of the pull request.
- Merge your own pull request with a squash merge when CI passes, then tell the user.
  Then remove the local branch and the worktree.
- A plugin change reaches users only through a release: `uv run task release`.

## The plugin

- Keep the plugin simple until there is evidence for more.
  Start with prose in a skill.
  Add a script to a skill for code that agents use again and again, or for code with edge cases.
  Add a CLI or an MCP server only when a script is not sufficient.
- Use a tool from other people only when it is a large project that people maintain well.
- Keep the plugin independent: it does not need other plugins or skills.
  Take a good idea from elsewhere and write it in our own skill.
- Keep the user's friction low: few API keys, few accounts, no cookie files where possible.
  A necessary secret comes from an environment variable.

## Where to read

- `docs/living/`: how the system works now.
  Read the file for an area before you change it, and update it in the same pull request.
- `docs/agents/issue-tracker.md`: how to read and write issues.
  Read it before you use the issue tracker.
- `docs/agents/triage-labels.md`: the label for each triage state.
- `docs/agents/domain.md`: the glossary and the decision records.
- `docs/agents/hardening-candidates.md`: read it when a gate did not stop a problem, or when an agent went around a gate.
- `docs/history/`: records from the past.
  Read `docs/history/AGENTS.md` before you open a file there.
- The old plugin: `uv run task legacy` opens tag `v1.2.1` at `.claude/worktrees/legacy-v1.2.1`.
  Use it only as source material.
