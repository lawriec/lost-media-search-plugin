# 0001: Clean start and development harness

Status: Accepted

The record of the design conversation is [records/2026-12-20-clean-start-harness.md](records/2026-12-20-clean-start-harness.md).

## Problem

Version 1.2.1 of the plugin came from a time when agents and models could do less.

- The plugin was the repo root, so an install copied development files to each user.
- The MCP servers were in other repos, and some needed Docker, API keys or cookie files.
- The skill needed a skill from another plugin.
- A scheduled task proposed improvements that nobody had time to review.
- The repo had no tests, no protection of `main`, and a lint workflow that failed.

## Goals

- One repo holds the skills and the tools of the plugin.
- A developer can use the plugin and change it in the same checkout.
- A user gets only the plugin, and no development files.
- Gates keep the repo small and correct while agents do most of the work.
- A contributor needs no AI tool and no special workflow.
- The design work for the new plugin starts from an empty plugin folder.

## Decisions

### The repo

- The plugin is in `plugins/lost-media-search/`, and the repo root is a marketplace that lists it.
  The harness and the docs are at the root and do not ship.
- Port nothing from the old plugin.
  Tag `v1.2.1` keeps it, and the manifest stays at version 1.2.1 until the first release of the new plugin, so users keep the old plugin until then.
- `AGENTS.md` is the one instruction file for coding agents.
  There is no `CLAUDE.md`.
- All prose is ASD-STE100 Simplified Technical English.
  No tool checks it.
- The repo names no external skill and no external author as a requirement.
  A good idea from elsewhere becomes our own text.

### The tools

- The latest stable Python and tools, locked through `uv` in `pyproject.toml`.
- Task is the one command runner: `install`, `check`, `test`, `upgrade`, `release` and `try`.
- A linter for each file type.
  ruff has all rules on, and a rule goes off only when it conflicts with another rule or tool.
- prek runs the hooks on each commit, commit message and push.
- The checks that no linter has are a click CLI in `harness/`, with tests at 100% coverage and an import-layer check.
- commitizen calculates the version and writes `CHANGELOG.md`.
  A release is a pull request from `uv run task release`.
- `uv run task upgrade` moves the repo to the latest stable versions.
  There is no scheduled upgrade job.

### The workflow

- `main` is the only long branch.
  Each change is a branch and a pull request with a squash merge.
- A ruleset on `main` stops a direct push and requires CI.
  It requires no reviewer.
- The workflow `CI` runs all checks, the tests, the title as a Conventional Commit, and the sections of the pull request body.
  The workflow `Systems` runs the tests and a start of the toolkit on Linux and on Windows, and its jobs are required checks also.
  No AI tool runs in CI.
- An agent does an independent review of the diff before the pull request.
  A reminder on each push and a rule in `AGENTS.md` and `CONTRIBUTING.md` support this.
- An agent merges nothing into `main` before the maintainer approves it.
- We add a gate only when there is evidence of a problem that the current gates did not stop.
  A proposal for a new gate is a GitHub issue.

### Designs, issues and contributors

These decisions came later on the same day, and they replace answers 4, 5, 16 and 20 of the record.
PRD 0003 changed three of them: when a PRD is necessary, the usual sequence of the maintainer, and the pull request template.

- The design folders in `docs/designs/` are the design history, and each one holds a PRD.
  There are no separate decision records.
- A PRD goes with the change that it describes, or comes before it in its own pull request.
  A large change has a PRD, and a pull request that adds or changes a PRD waits for the maintainer.
- GitHub issues hold project-level work that the maintainer selected.
  An agent proposes an issue and creates it only after approval.
  There are no triage labels for agents, and no issue for each step of a piece of work.
- GitHub Discussions are for informal design conversations.
- The pull request template has five sections: `Summary`, `Changes`, `Testing`, `Docs` and `Review`.
  CI checks that each one has text.
- CI checks the branch name only for a branch of this repo, so a fork can use any name.
- `GLOSSARY.md` at the repo root holds the words of the lost media domain.
  It starts when the first word is settled.

## Alternatives that we did not select

- **Keep the old plugin and change it in steps.**
  Most of it goes, so a port costs more than a new start.
- **A Vale style for the STE rules.**
  No maintained style exists, and a hard check is not necessary.
- **A gate guard**, which holds each change to a gate for the maintainer's approval.
  We trust the agent until there is evidence against this.
- **A review by an AI tool in CI.**
  It adds friction, and an agent of the contributor does the review.
- **Specs and tickets as GitHub issues with child issues.**
  This makes many issues and needs a special workflow.
- **A decision map of tickets before the product design.**
  One design interview and one PRD are sufficient.

## Not part of this PRD

The design of the new plugin is PRD 0002.
The record gives its open questions: search, audio and video, the tools that stay, the skill structure, the intake, the contact with people, and the improvement review.
Two more inputs came after the record.

### How the plugin installs its tools

A plugin cannot run a command when a user installs it.
The direction is that the skill tells the agent what to install, and the goal is one command that the agent can call for all the tools.
`uv` is the one prerequisite.

A possible design is a Python set-up script in the plugin that `uv` runs.
The script installs each tool, reports what is missing, and has tests in the harness.
Each tool is optional where possible, so one tool that fails does not stop the plugin.

The sources of a tool, from the least friction to the most:

1. A Python package on PyPI, or a Python tool that `uv` installs from a git URL.
2. A binary that a PyPI package carries.
3. A binary from a release download, which the script gets for the user's system and checks against a checksum.
4. An npm tool, which adds Node.js as a prerequisite.
5. A system package, which the user must usually approve.
6. Docker or a local server.

A tool at level 4 or below needs evidence that no easier tool does the same work.

A possible extension: if a user needs more than one command, for example to set up, to examine and to update the tools, the script becomes a small click CLI.
Task stays a tool for developers only.

### The shape of the skill

Current guides for skills prefer a slim skill that works as a small mode switch for the agent.
Lost media search is more like a handbook of many different skills, so PRD 0002 must examine which guidance applies before it sets the structure.
