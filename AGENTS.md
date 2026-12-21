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
- Before you open a pull request, review the diff.
  Use the `/code-review` command when your harness has it.
  If it does not, give the review to a subagent that did not write the change.
  If the harness has no subagents, do the review yourself.
  A review has two parts, and a subagent for each part can work at the same time:
  - The standards: does the change follow this file and `docs/living/`?
  - The intent: does the change do what the PRD, the specification, the plan or the issue asks, and no more?
  Add a `Review` section to the pull request, with each finding and its result.
- Merge your own pull request with a squash merge when CI passes, then tell the user.
  Then remove the local branch and the worktree.
  A pull request that adds or changes a file in `docs/prds/` waits for the user's approval.
- Create a GitHub issue only after the user approves it.
  Propose the issue first, with its title and the reason that it is project-level work.
  Keep the steps and the subtasks of your work in your own plan.
- Use the words of `GLOSSARY.md` at the repo root, which holds the words of the lost media domain.
  Agree a new word with the user, then add it.
  Create the file when the first word is settled.
- A plugin change reaches users only through a release: `uv run task release`.

## A significant change

This is the maintainer's usual sequence for a new capability or a change of structure.

1. Interview the user about the design until you agree on each decision.
   Find the facts yourself, with research or a prototype, and ask the user only for decisions.
2. Write the PRD in `docs/prds/` with `Status: Draft`, and open a pull request that holds only the PRD.
3. When the user approves it, change the status to `Accepted` and merge.
4. For a large design, write the technical specification in `docs/specs/` and the implementation plan in `docs/plans/`.
   `docs/prds/README.md` gives the convention.
   Open a pull request that holds them, and wait for the user's approval.
5. Do the work from one main session.
   Follow the implementation plan when there is one.
   If there is none, divide the work into tasks in your own plan.
   Give bounded research, prototypes, code and tests to subagents, and bring their results together.
   Bring a question to the user only when it needs their judgment.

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

- `CONTRIBUTING.md`: the rules for each contributor, with or without an agent.
- `docs/living/`: how the system works now.
  Read the file for an area before you change it, and update it in the same pull request.
- `docs/prds/`: the design history.
  Read `docs/prds/README.md` before you write a PRD.
  Read a PRD in a design discussion, or when your change goes against a rule in `docs/living/`.
  Do not read `docs/prds/records/` unless the user asks, or an active specification or plan sends you to one record for a fact.
- `docs/specs/` and `docs/plans/`: the structure and the work packages of a large design.
  Read a file with `Status: Active` only when you build a part of that design, and correct it in your pull request when the build shows an error.
  A file with `Status: Complete` is history: do not read it unless the user asks.
- Old decisions must not steer new work.
  For how the system works now, `docs/living/` and the code are the sources.
- `docs/living/hardening-candidates.md`: read it when a gate did not stop a problem, or when an agent went around a gate.
- The old plugin: `uv run task legacy` opens tag `v1.2.1` at `.claude/worktrees/legacy-v1.2.1`.
  Use it only as source material.
