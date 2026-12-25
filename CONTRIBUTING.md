# Contributing

Contributions are welcome: bug reports, ideas, research and code.
You can use any editor and any workflow, with or without an AI tool.
`AGENTS.md` holds instructions for coding agents, and you do not need an agent to contribute.

## The standard and your way of work

This repo sets a standard for the result, and not for your way of work.
A standard is a property of a contribution that a gate or a reviewer can check.
They check it in the code, the tests, the docs and the pull request.
Your way of work is yours: the editor, the agent, its skills, the number of sessions, worktrees, and the order of your steps.
A rule about a way of work does not go into this repo.
Put it into your own settings.

The test for a new rule: can a gate or a reviewer check it on the pull request?
If not, it is a way of work.

A fixed task of this repo, such as a release or an improvement review, has a procedure, and a procedure can fix its steps.
`AGENTS.md` also holds the limits on what an agent does to the issues, the merges, the releases and the gates.
`docs/principles.md` gives the principles of the product.

## Issues, Discussions and pull requests

- A GitHub issue is a clear piece of work that somebody wants done and that is not done yet.
  It is a bug, a feature, a piece of research or a maintenance task.
  For research, give the question, the scope and the condition that makes it done.
- A GitHub Discussion has no fixed result: people form an idea there, or have a conversation.
- A pull request is finished work that waits for approval.

## Set up

You need `uv` and `git`.
To load the plugin from your checkout, you also need Claude Code.

```bash
uv run task install
```

The repo is one uv workspace: the harness at the root, and the toolkit as its member.
The command installs the locked Python, packages and tools, and installs the git hooks.
It does not change Claude Code.
You can run it again with no damage.
The set-up needs no secret.
`docs/plugin.md` tells how to load the plugin from your checkout.

## Make a change

1. Make a branch.
   A branch in this repo has the name `<type>/<slug>`, where `<type>` is a Conventional Commits type, for example `fix/archive-date`.
   A branch in a fork can have any name.
2. Make the change by the rules of the section "Code", with tests for new code in `harness/` and in the toolkit.
3. Run `uv run task check` and `uv run task test`.
   The git hooks run the same checks when you commit and push.
   After you change a web address in the skill, also run `uv run task links`.
   It calls real sites, so no hook and no CI job runs it, and `docs/skill.md` tells how to read its report.
4. Before you open a pull request, get an independent review of the diff from an agent.
   Use a code review skill or command when your harness has one.
   The review compares the change with the rules of this repo, and with the PRD or the issue that the change is for.
   If you have no agent, write "no agent review" in the `Review` section, and the maintainer starts one.
5. Open a pull request, and write text in each section of the template.
   The `Review` section says who did the review, each finding, and what you changed for it.
   The title is a Conventional Commit, for example `fix: read the archive date correctly`, because the squash merge uses it as the commit message.
6. CI runs the checks and the tests.
   A maintainer reviews the pull request and merges it.

`main` is the only long branch.
The merge is a squash merge, and a ruleset on `main` stops a direct push.
It requires each job of the workflows `CI` and `Systems`.

## Code

These rules are for each contributor, with or without an agent.
A review checks the diff against them.

### Layers

- Each code base has one layered structure with named roles, and a layer imports only the layers below it.
  Thus a reader knows where each piece of logic goes.
- The harness: `commands`, then `checks`, then `models`.
- The toolkit, from the top:
  - `commands`: the options and the result of each command.
  - `services`: the logic for one external service or one job.
  - `client`: each boundary to the outside, such as HTTP, a process or the state folder.
  - `models`: the data types, the errors and the configuration.
- `docs/toolkit.md` gives the modules of each layer.
- The hook `import layers` checks the layers, and that the harness and the toolkit do not import each other.

### Tests

- A test replaces a thing only at a boundary: HTTP, a TCP port, a process, the clock, the file system, libtorrent, the torrent swarm, Playwright or the name of the platform.
  The name of the platform is in the list because a test on one system has no other way to be on another system.
  A test does not replace a function of our own code, because then the test checks the replacement and not the code.
  The import system is not a boundary.
  The one exception is the test of an extra that is missing or does not load, because the import of libtorrent or of Playwright must fail there.
- One task records the answers of each real service into files, and a fake answer is one of these recorded answers.
  Thus a test and the code cannot agree on a form that the service never gives.

### Comments

- Public modules, classes and functions have a docstring.
- Write a block comment only to give a reason that is not obvious.
- Write no comment at the end of a line of code: the hook `line-end comments` fails for it in a Python file.
  Write no commented-out code.
- Write no suppression comment, such as `noqa` or `type: ignore`: the hook `suppression comments` fails for it.
  An exception to a rule is a line in the settings of the tool, with its reason, and a maintainer approves it first.

## Gates

| When | What runs |
| --- | --- |
| Each commit | The checks in `prek.toml`: lint, format, types, unused code, import layers, file length, the word count of `SKILL.md`, the sentence length of the skill, Markdown, Gherkin, YAML, workflows, TOML, secrets, plugin contents, plugin manifests, the copy of the licence, suppression comments, line-end comments, the skill structure, the design history in a live file, the package limits of the toolkit, and the versions |
| Each commit message | Conventional Commits, with commitizen |
| Each push | The branch name, the tests, and a reminder of the review |
| Each week | The workflow `Live readers` runs the live tests of the community sites |
| Each pull request | CI runs all checks on all files and the tests, and the tests and a start of the toolkit on Linux and on Windows. It also checks the title and the sections of the body, and the branch name for a branch of this repo |

The limits:

- **ruff** has all rules on.
  `pyproject.toml` gives each rule that is off, and the reason.
- **ty** has all rules on, and a warning fails as an error does.
  `pyproject.toml` gives each rule that is off, and the reason.
- **gplint** checks the scenarios in `acceptance/`, and has all rules on.
  `.gplintrc` gives each exception, and the reason.
- **vulture** finds unused code in `harness/` and in the toolkit, at a confidence of 60.
  It does not read the tests, so it also fails for code that only a test uses.
  It does not see a use by a library, or the use of a field through a string key or `asdict`.
  `pyproject.toml` gives the decorators and the names of these uses, and the reasons.
  An exception for a name applies to all code with that name, so the hook does not find a new unused function with one of these names.
- **Workflows**: actionlint also runs shellcheck on each shell script in a workflow.
  The two tools are in the locked environment, so a local check and CI give the same result.
- **Coverage** of `harness/` and of the toolkit is 100% for lines and branches.
- **File length** is 400 lines for Python, 600 lines for tests and 300 lines for Markdown.
  In the skill, `SKILL.md` has at most 350 lines and at most 4,000 words, and each other Markdown file has at most 500 lines.
- **Sentence length** is 25 words in the skill.
  `docs/skill.md` tells how the hook counts, and the limit of 20 words for an instruction is a task of the reviewer.
- **File size** is 1 MB.
- **Suppression comments**: the hook reads a form only where its tool reads it, so most forms in a string, a code span or a code block do not fail.

A gate is added only when there is evidence of a problem that the current gates did not stop.
If you find such a problem, open an issue with the evidence.

## Writing

All text uses ASD-STE100 Simplified Technical English: short sentences, one meaning for each word, and the active voice.
The rule is for each contributor, and it covers the docs, the skills, the comments, the commit messages and the pull requests.
It is no condition for an issue or a Discussion.
Do your best, and a maintainer helps with the style in the review.

`GLOSSARY.md` at the repo root holds the words of the lost media domain.
Use its words in docs, skills, tests and code.
When you need a word that it does not have, add the word in your pull request.

## Docs

Each file at the root of `docs/` is the one home for the current knowledge of one part of the system, for example the plugin.
When you change a part, update its file in the same pull request.
When new knowledge has no home, add a file for its part.
Keep the files few.
A file holds no plan and no idea for later.
An idea goes into a GitHub Discussion, and work that somebody wants done goes into a GitHub issue.

Keep the present and the history apart.
The code, its comments, the tests, the plugin and the files at the root of `docs/` tell what the system is now.
They do not tell what it was before or which design made a decision, and they do not send the reader to `docs/designs/` for a reason.
The history is in `docs/designs/`, the commit messages, the pull requests and `CHANGELOG.md`.
The hook `design history` checks the live files: the plugin, the files at the root of `docs/`, the Python code and the tests.
Other files can name the history, such as `AGENTS.md`, this file, the pull request template, `CHANGELOG.md`, the settings of a gate and the tests of that hook.

## Designs

A PRD records a design: the problem, the alternatives and the decisions made.
It is the file `prd.md` in a folder of `docs/designs/`.
A large change has a PRD.
A large change is a new capability or a change of structure, and the maintainer decides a case that is not clear.
Add or update a PRD in the same pull request as the change.
For a large design, you can first open a pull request that holds only the PRD, so the review of the design comes before the code.
A pull request that adds or changes a `prd.md` waits for the maintainer's approval.
`docs/designs/README.md` gives the convention.
A GitHub issue holds one piece of work.
The steps of that work stay in the pull request, not in more issues.

## An improvement review

An improvement review searches for sources, techniques and tools that the skill does not have, and for errors in the skill.
A person starts it, and no schedule does.

1. The person supplies the folders of real investigations, which are the first input.
   When there is no folder, the review says so and continues.
   Put no personal detail from a folder in a row.
   The person also sets one cost limit for the full review, and it covers each paid command.
   The main agent makes one folder for the review with `lmt init`, and sets the limit there with `lmt cost limit`.
   Each paid command of the review names this folder with `--investigation`.
   The main agent reads `INVESTIGATION.md` and the output of `lmt log` for each folder, and it searches for possible gaps.
   An older folder has its search log in `search-log.md`.
   It gives each gap to the subagent of its dimension:
   - each dead end
   - each blind spot that stayed open
   - each step that waits for the user
   - each place where the agent went around `lmt` or the skill
2. The main agent gives each dimension to one subagent, in one batch.
   Each kind of media and each group of regions is a dimension of its own:
   - the documented finds, and the route that led to each one
   - the practice of the communities: what they advise, and what they warn against
   - each kind of media
   - each group of regions
   - the kinds of source
   - the techniques
   - the lists and directories of other people
   - the tools
   - the sites that the skill does not name
3. Each subagent does these things, in this order:
   - It reads the skill files for its dimension, and it obeys the section "Pages and web content" of `SKILL.md`.
   - It reads the rows of its dimension in `docs/refused-candidates.md`.
     It reports such a candidate again only when the change of the last column occurred, and it gives the evidence.
   - It checks the 10 entries of its skill files that have the oldest "checked" dates, with one live request for each.
     `uv run task links` tells if an address answers, and this check tells if the text of the entry is true.
     A correct entry gets the new date, in the pull request of the review.
     An entry that is wrong, or whose place is gone, is a row in the errors of the skill, with the evidence.
     When the place gives no answer, the entry is "not checked" with the reason, and the old date stays.
   - It searches the web, and it reads the sources of this list that fit its dimension:
     - the Lost Media and Research Handbook by Ziggy Cashmere, which the person supplies, because it is not in the repo
     - the Lost Media Wiki and its forum
     - the lost media wikis of other languages
     - Lostwave's Finest, the wiki of the community that names unidentified songs
     - the Reddit communities, such as r/lostmedia, r/tipofmytongue and r/Lostwave
     - the YouTube videos that explain an investigation, with `lmt ask` on the address of the video.
4. The subagent reports only what is not in the skill, or is there with too little detail.
   An error in the skill is one row, with the file and the incorrect text.
   Each of the 10 oldest entries is one row, with the result and the date of its check.
   Each candidate is one row:
   - an ID
   - what it is
   - the evidence, with its address
   - the result and the date of one live request
   - the skill file where it fits, or "new file"
   - its value: high, medium or low
5. A second agent, which did not do the research, compares a sample of the rows of each subagent with their sources.
6. The main agent joins the rows that say the same thing, and gives the person:
   - the errors in the skill
   - the candidates in order of value
   - the kinds of search that the skill has no answer for
7. The person decides on each proposal, with the principles of `docs/principles.md`.
   An accepted proposal becomes a pull request, an issue or a Discussion.
   A refused candidate becomes a row of `docs/refused-candidates.md`, in the pull request of the review.
   "No change" is a valid result.
   A new entry in the skill follows the rules for the text in `docs/skill.md`.

Two limits can stop a part of the work:

- The web search of the agent can have a budget, and the budget can end.
  Give each subagent a part of it, and record each search that did not run.
- A service can be down, and its empty answer looks like "no results".
  Record "not checked" with the reason, and do that part again on a later day.

## Releases and upgrades

The workflow `Live readers` finds a changed community site.
When a run fails, read the error code in its log:

- `form_changed`: the site changed its form, so correct the reader.
- `not_found`: somebody deleted the thread or the article, so give the test another one.
- `http_status` with 401 or 403: the site refuses the runner.
  Run `uv run pytest tests/toolkit/commands/test_live_forum.py -m live --no-cov` one time on your computer to see if the route still works.
- An error of `web.archive.org`: the archive is often busy, so start the workflow again on the next day.

Before a release, start this workflow with `gh workflow run live-readers.yml`.
Then run `uv run task links`, and correct each address that is gone and that the skill gives as a working one.
A maintainer does the tests of `acceptance/hand-tests.md`.
A maintainer runs the scenarios of `acceptance/` with an agent when they want an acceptance test, for example before a release that changes the skill or the toolkit.
The results go into `acceptance/README.md`.
CI does not run the scenarios.
`uv run task release` calculates the next version from the commit types since the last tag.
It updates the version files and `CHANGELOG.md` on a branch `chore/release-<version>`.
When its pull request is on `main`, the release workflow makes the tag and the GitHub release.
`docs/plugin.md` names the version files.

`uv run task upgrade` upgrades Python patch versions, the locked tools and the hook revisions, then runs all checks and tests.
The harness and the toolkit run on one minor version of Python.
The task tries the next minor version with `harness next-python`: Python must have a stable release of it, and each package of the toolkit and of its extras must have a build for it on Linux, macOS and Windows.

- If a package has no build, the version stays, and the task names that package.
  The message of uv above it gives the reason.
- If each package has a build, the task raises the version in `requires-python` of the two `pyproject.toml` files, in `.python-version`, and in each start command of the skill, the code and the docs.
  The checks and the tests then run on the new version.
  If one fails, correct the code and run `uv run task check` and `uv run task test`, because `uv run task upgrade` tries one more version.
  When the specification of a design has `Status: Active`, correct the version there by hand.

CI reads the version from `.python-version`.

Then the task raises the limits of each package of the toolkit with `harness raise-limits`, because a user gets the newest version that the limits permit.
The lower limit becomes the newest version, and the tests run on that version.
The upper limit keeps its form: `<20` for a package whose first number shows a break, and `<0.30` for one whose second number does.
A new package needs its two limits by hand, and the hook `package limits` fails without them.
`certifi` has the year as its first number, so its limit is one full year later: an old list of certificates is a larger risk than a new one.

New rules of ruff and ty can fail after an upgrade.
Correct the code.
