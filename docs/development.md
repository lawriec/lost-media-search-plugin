# Development

## Set up

You need `uv` and `git`.
For the plugin commands, you also need Claude Code and Node.js.

```bash
uv run task install
```

The command installs the locked Python and tools, installs the git hooks, and loads the plugin from this checkout in Claude Code.
You can run it again with no damage.
There are no secrets.

## The two ways to load the plugin

- **In the repo.**
  `task install` registers this checkout as a local marketplace in `.claude/settings.local.json`, which git ignores.
  Claude Code reads the plugin from `plugins/lost-media-search/` in place.
  After you edit the plugin, run `/reload-plugins` in the session.
  The session also reads `AGENTS.md`, so it is a developer session.
  The registration points to the main checkout, not to a worktree.
- **As a user sees it.**
  `uv run task try` starts Claude Code in an empty temporary folder with `--plugin-dir`, so only the plugin of your current worktree loads.

## Gates

| When | What runs |
| --- | --- |
| Each commit | The checks in `prek.toml`: lint, format, types, import layers, file length, Markdown, YAML, workflows, TOML, spelling, secrets, plugin contents and plugin manifests |
| Each commit message | Conventional Commits, with commitizen |
| Each push | The branch name, the tests, and a reminder to review your diff |
| Each pull request | CI runs all checks on all files and the tests, then checks the title and the sections of the body. For a branch of this repo, it also checks the branch name |

The limits:

- **ruff** has all rules on.
  `pyproject.toml` gives each rule that is off, and the reason.
- **Coverage** of `harness/` is 100% for lines and branches.
- **File length** is 400 lines for Python, 600 lines for tests and 300 lines for Markdown.
- **File size** is 1 MB.
- **Import layers** are `commands`, then `checks`, then `models`.
  A layer imports only the layers below it.

## Branches and merges

`main` is the only long branch.
Each change is a branch `<type>/<slug>` and a pull request.
The merge is a squash merge, so the pull request title becomes the commit message on `main`.
A ruleset on `main` stops a direct push and requires CI.
A branch in a fork can have any name.

## Designs and issues

Each design has a folder in `docs/designs/`, and `docs/designs/README.md` gives the convention.
The folder holds the PRD, and for a large design also a technical specification and an implementation plan.
GitHub issues hold project-level work that a maintainer selected: bugs, features, research and maintenance.
The steps of one piece of work stay in the pull request, not in more issues.
`GLOSSARY.md` at the repo root holds the words of the lost media domain, and it starts when the first word is settled.

## Versions and releases

The plugin version is in `plugins/lost-media-search/.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json` and `pyproject.toml`.
Claude Code gives a user new plugin files only when the version changes.

`uv run task release` calculates the next version from the commit types since the last tag.
It updates the three files and `CHANGELOG.md` on a branch `chore/release-<version>`.
When its pull request is on `main`, the release workflow makes the tag and the GitHub release.

## Upgrades

`uv run task upgrade` upgrades Python patch versions, the locked tools and the hook revisions, then runs all checks and tests.
A new minor version of Python is a change to `.python-version` and `requires-python` in `pyproject.toml`.
New ruff rules can fail after an upgrade.
Correct the code.

## The old plugin

`uv run task legacy` opens tag `v1.2.1` at `.claude/worktrees/legacy-v1.2.1`, as source material for the new plugin.
Git ignores the folder, and nothing in it goes to `main`.

To remove the folder:

```bash
git worktree remove .claude/worktrees/legacy-v1.2.1
```

Remove the `legacy` command when the new plugin has all that it needs from the old one.
The release of version 2.0.0 is a good time.
In one pull request:

- Delete the `legacy` task in `Taskfile.yml`.
- Delete this section, and the line about the old plugin in `AGENTS.md`.
- Update the list of tasks in PRD 0001.

Tag `v1.2.1` stays, so the old plugin is always available with `git checkout v1.2.1`.
