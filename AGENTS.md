# Lost media search: development

This repo holds the `lost-media-toolkit` plugin and the harness that develops it.
The plugin is in `plugins/lost-media-toolkit/`, and only that folder ships to a user.
All other files are for development.

Set up with `uv run task install`.
`uv run task --list` gives each command.

## Rules

- Read the section "Code" of `CONTRIBUTING.md` before you write code.
- Write all prose in ASD-STE100 Simplified Technical English, Issue 9: docs, skills, comments, commit messages and pull requests.
- Give each branch the name `<type>/<slug>`, where `<type>` is a Conventional Commits type.
- Use test-driven development.
- Correct the code when a gate fails, and keep each gate as strong as it is.
  A gate is a hook, a CI check, a linter rule, a limit, the coverage level or a baseline.
  If a gate seems wrong, stop and tell the user.
  Do not use `--no-verify`, and do not write a suppression comment.
  Ask the user before you add an exception to a lint rule.
- Keep comments few: the code tells what it does.
- Keep the present and the history apart.
  Code, comments, docstrings, tests, the plugin and the files at the root of `docs/` tell what the system is now.
  They do not tell what it was before, how it changed, or which design, pull request or discussion made a decision.
  They do not send the reader to `docs/designs/` for a reason: a comment gives its reason in words that stand alone.
  The history is in `docs/designs/`, the commit messages, the pull requests and `CHANGELOG.md`.
- Before you open a pull request, review the diff.
  Use the `/code-review` command when your harness has it.
  If it does not, give the review to a subagent that did not write the change.
  If the harness has no subagents, do the review yourself.
  A review has two parts, and a subagent for each part can work at the same time:
  - The standards: does the change follow this file, the section "Code" of `CONTRIBUTING.md` and the docs at the root of `docs/`?
  - The intent: does the change do what the PRD, the specification, the plan or the issue asks, and no more?
  Write the `Review` section of the pull request: each finding, and what you changed for it.
- Work freely on a branch.
  Merge nothing into `main` before the user approves it.
  A pull request that adds or changes a `prd.md` in `docs/designs/` waits for the user's approval.
- Create a GitHub issue or a GitHub Discussion only after the user approves it.
  Propose it first, with its title and the reason.
  An issue is work that somebody wants done, and a Discussion is for an idea or a conversation.
  Keep the steps and the subtasks of your work in your own plan.
- Use the words of `GLOSSARY.md` at the repo root, which holds the words of the lost media domain.
  Agree a new word with the user, then add it.
  Create the file when the first word is settled.
- A plugin change reaches users only through a release: `uv run task release`.

## A significant change

This is the maintainer's usual sequence for a new capability or a change of structure.

1. Interview the user about the design until you agree on each decision.
   Find the facts yourself, with research or a prototype, and ask the user only for decisions.
2. Write the PRD as `prd.md` in a new folder of `docs/designs/`, with `Status: Draft`, and open a pull request that holds only the PRD.
3. When the user approves it, change the status to `Accepted` and merge.
4. For a large design, write the technical specification and the implementation plan in the same folder.
   `docs/designs/README.md` gives the convention.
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

- `CONTRIBUTING.md`: the rules for each contributor, with or without an agent, and the procedure for an improvement review of the skill.
- `docs/`: the current knowledge of the system.
  Each file at its root is the one home for one part: what the part is, how it is built and how it behaves now.
  - `docs/plugin.md`: the plugin layer, which is the manifest, the marketplace, the versions, the install, and the facts of each harness.
  - `docs/toolkit.md`: the toolkit `lmt`, which is its commands, its output contract, its start command, and how its tests run.
  - `docs/doctor.md`: the command `lmt doctor` of the toolkit, which is its checks, their states, and what each check proves.
  - `docs/search.md`: the command `lmt search` of the toolkit, with its local SearXNG and the region proxies.
  - `docs/archives.md`: the archive commands `lmt wayback` and `lmt commoncrawl` of the toolkit.
  - `docs/torrent.md`: the torrent commands `lmt torrent info` and `lmt torrent get` of the toolkit.
  - `docs/media.md`: the commands `lmt frame` and `lmt captions` of the toolkit.
  - `docs/model-service.md`: the commands `lmt ask` and `lmt transcribe` of the toolkit, the calls of the model service, and the benchmark.
  - `docs/http.md`: how the toolkit sends an HTTP request, with its time limits, its pacing, its retries, the proxy and the certificates.
  - `docs/recordings.md`: the recorded answers of the real services for the toolkit tests, and the recorder.
  - `docs/processes.md`: how the toolkit starts a process, and the gate that keeps each process call in one module.
  - `docs/skill.md`: the skill `lost-media-search`, which is its files, the routing table, the rules for its text, and its checks.
  Read the file for a part before you change the part, and update it in the same pull request.
  When new knowledge has no home, add a file for its part, and add the file to this list.
  Keep the files few.
  A file holds no plan, no idea for later and no history.
  An idea goes into a GitHub Discussion, and work that somebody wants done goes into a GitHub issue.
  Propose each one to the user first.
  The history is in `docs/designs/`.
- When a gate did not stop a problem, or when an agent went around a gate, tell the user and give the evidence.
- `docs/designs/`: the design history, with one folder for each design.
  Old decisions must not steer new work, so do not read a design folder unless one of these is true:
  - The user asks, or you are in a design discussion.
  - Your change goes against a rule in the docs.
  - You build a part of a design whose `plan.md` has `Status: Active`.
    Then read its `spec` files and its plan, and correct them in your pull request when the build shows an error.
    Read a file in `records/` only when the specification or the plan sends you to it for a fact.
  Read `docs/designs/README.md` before you write a PRD, a specification or a plan.
- The old plugin: `uv run task legacy` opens tag `v1.2.1` at `.claude/worktrees/legacy-v1.2.1`.
  Use it only as source material.
