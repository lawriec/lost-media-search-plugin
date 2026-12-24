# 0003: Paid search and long investigations, technical specification of the repo rules

Status: Complete

For [PRD 0003](prd.md).

This file gives part A of the design: the principles, the rules of the repo, and the workflows of CI.
The PRD holds the decisions, and this file does not change them.
"Proposed:" marks a detail that neither the PRD nor a record decides.
Such a detail is binding for the build, and the build can change it with a reason.
A file name in parentheses is a record in `records/`.
A line number, such as `AGENTS.md:15`, is the line at commit `06c1a9e`, before the build.

## The principles

`docs/principles.md` is at the root of `docs/`, so it is a live file.
The hook `design history` reads it, and fails for the word "PRD", a name of a design folder and the name of a record.
So each reason in the file is in words that stand alone.

The parts of the file:

1. The introduction: what the file is for, and when to read it.
   Proposed: a contributor reads it before a proposal for a command, a tool or a key.
   The same is true for a rule of the skill and for a change of the method.
2. One level 2 heading for each principle, in the order of the PRD.
   Proposed: each one gives the principle, its reason, its test or an example, and the file that holds the detailed rules.

| Principle | What it holds, more than the text of the PRD | The present rule that moves into it |
| --- | --- | --- |
| 1. Lasting knowledge | The test for a sentence. The example: to permit subagents is correct, and to tell an agent how to use them is not. `docs/skill.md` holds the detailed rules for the text | None. `docs/skill.md:105` keeps its rules, and it names the principle |
| 2. An opinion needs evidence | The pull request gives the evidence, so that a later review can remove the text. A tool gets its defaults from a test with a record | `AGENTS.md:66`: keep the plugin simple until there is evidence for more |
| 3. What `lmt` is | The reason for no MCP server: an agent runs a command quickly, and it can write its own code. The questions for a new need: does the harness have it, or does a good command-line tool have it? Does the skill need it again and again? | `AGENTS.md:67-69` go. Their steps "script, then CLI or MCP server" are against this principle |
| 4. Tools of other people | "Official" means that the owner of the service or of the format makes the tool. The one exception is WerZatSong, and `docs/skill.md` gives it | `AGENTS.md:70`, with the stronger words of the PRD |
| 5. Keys | The value comes from an environment variable. `lmt doctor` and the README say what each key adds, and the README says what it costs (spec-search.md, spec-skill.md) | `AGENTS.md:73-74`: few API keys, and a secret in an environment variable |
| 6. Low friction | Few accounts, and no cookie file where possible | `AGENTS.md:73`: the friction of the user |
| 7. Risk | The three hard lines. The user signs in by hand, and the agent then reads only the sites of the brief. `SKILL.md` holds the rules for the agent (spec-skill.md) | None |
| 8. Blind spots are named | The principle and its reason. The part of the skill adds the pointer to `sources/blind-spots.md`, because a live file names no file that does not exist (spec-skill.md) | None |

Proposed: the meaning of "official" in principle 4, and the questions for a new need in principle 3.
Proposed: the rule of independence (`AGENTS.md:71-72`) goes into principle 4.
It says that the plugin needs no other plugin or skill, and that a good idea from elsewhere becomes text of our own skill.
The PRD names eight principles and gives this rule no place, and it stays in force.

Each file that points to `docs/principles.md`:

| File | Place |
| --- | --- |
| `AGENTS.md` | The section "The plugin", which becomes one line, and the list "Where to read" |
| `CONTRIBUTING.md` | The new section on the standard, and the step of the improvement review where the person decides |
| `docs/skill.md:99` | "The rule of `AGENTS.md`" becomes principle 4 of `docs/principles.md` |
| `docs/skill.md:105` | Proposed: the list "Rules for the text" names principle 1 as its reason |

## AGENTS.md

The rules that stay are standards, or limits on what an agent does to the issues, the merges, the releases and the gates.

| Line | Present rule | New state |
| --- | --- | --- |
| 1-8, 12, 14, 21-26, 42-43, 45, 101-108 | The set-up, the section "Code", the branch name, the comments, the present and the history, the glossary, the release, the design folders | Stays |
| 16-20, 38-41, 100 | The gates, and the issues and Discussions | Stays: a limit |
| none | none | New: one line that points to the section on the standard in `CONTRIBUTING.md`. A rule about a way of work goes into the settings of the contributor |
| 13 | Simplified Technical English for all prose | Stays, and `CONTRIBUTING.md` gets the same list of texts |
| 15 | Test-driven development | Goes |
| 27-34 | The review, with a command, an order of tools and two parts | The text below |
| 35-36 | Work on a branch, and no merge before the approval | Stays: a limit. A release starts when its pull request merges, so this line also covers a release |
| 37 | A pull request with a `prd.md` waits for the approval of the user | Stays, with "the maintainer" in place of "the user". Proposed: a new line before it says that a large change has a PRD |
| 44 | Create the file when the first word is settled | Proposed: goes, because the file exists |
| 47-62 | The section "A significant change" | Goes. Its two rules are in the row of line 37, and `docs/designs/README.md` has the convention for the files |
| 64-74 | The section "The plugin" | One line that points to `docs/principles.md` |
| 78 | `CONTRIBUTING.md` in "Where to read" | Stays. Proposed: it also names the standard |
| 79-99 | The list of the files in `docs/` | Gets `docs/principles.md` as its first file, and `docs/refused-candidates.md`. The lines of `docs/search.md` and `docs/archives.md`, and each new file, belong to the part that changes the file |
| 109-110 | The old plugin | Goes |

The text of the review rule, which the agent gave after the answer to question Q13 (2026-12-23-paid-search-and-long-investigations.md):

> Before you open a pull request, get an independent review of the diff from an agent.
> Use a code review skill or command when your harness has one.
> The review compares the change with the rules of this repo, and with the PRD or the issue that the change is for.
> Write the `Review` section: who did the review, each finding, and what you changed for it.

Proposed: "a large change" is a new capability or a change of structure, as `AGENTS.md:49` says now.
The maintainer decides a case that is not clear.

## CONTRIBUTING.md

### The standard and the way of work

A new section comes after the first paragraph and before "Issues, Discussions and pull requests".
Proposed: its title is "The standard and your way of work".
Its text is the accepted text of question Q27 of the record, with one long sentence as two:

> This repo sets a standard for the result, and not for your way of work.
> A standard is a property of a contribution that a gate or a reviewer can check.
> They check it in the code, the tests, the docs and the pull request.
> Your way of work is yours: the editor, the agent, its skills, the number of sessions, worktrees, and the order of your steps.
> A rule about a way of work does not go into this repo.
> Put it into your own settings.
>
> The test for a new rule: can a gate or a reviewer check it on the pull request?
> If not, it is a way of work.

Three more sentences follow:

- A fixed task of this repo, such as a release or an improvement review, has a procedure, and a procedure can fix its steps.
- `AGENTS.md` also holds the limits on what an agent does to the issues, the merges, the releases and the gates.
- `docs/principles.md` gives the principles of the product.

### The other changes

| Line | Present text | New state |
| --- | --- | --- |
| 35 | Tests for new code | Stays: a reviewer and the coverage gate can check it |
| 51-65, 71-86 | The layers, the boundaries of a test, the recorded answers and the comments | Stays. A new or a lost boundary of a test belongs to spec-search.md or spec-extras.md |
| 40-41 | Review your diff, and what the `Review` section gives | The review rule of `AGENTS.md`. Then: a contributor with no agent writes "no agent review", and the maintainer starts one |
| 47 | A ruleset requires CI | Proposed: it requires the jobs of the workflows `CI` and `Systems`. This line changes after the ruleset |
| 69-70 | Write each test before its code, and say how it failed | Goes, with no other sentence in its place |
| 94 | A reminder to review your diff | A reminder of the review |
| 95 | A start of the toolkit on Windows | On Linux and on Windows |
| 120-121 | The docs and the skills use Simplified Technical English | All text uses it: the docs, the skills, the comments, the commit messages and the pull requests, for each contributor. The help of a maintainer stays |
| 126 | The glossary file starts when the first word is settled | Proposed: goes, because the file exists |
| 146-152 | The designs | Gets the rule that a large change has a PRD, and that a pull request with a `prd.md` waits for the maintainer |
| 154-205 | The improvement review | The section below |
| 231 | The Python version of SearXNG | Goes with SearXNG (spec-search.md) |
| 242-261 | The section "The old plugin" | Goes |

Proposed: the language rule covers what a contributor puts into the repo or into a pull request.
It is no condition for an issue or a Discussion, because a user with no knowledge of the repo writes there.
The file has 261 of its 300 lines, and the old plugin gives back 20, so the new texts fit.

### The improvement review

The review keeps its six steps, and its main agent with one subagent for each dimension.
It also keeps its fields of a candidate, and the check of a sample by a second agent.
Three things come in.

**1. Real investigations are the first input.**

- A new step comes before the present step 1, so the review has seven steps.
  The person supplies the folders of real investigations, and the last bullet of the present step 2 goes.
- The main agent reads `INVESTIGATION.md` and `search-log.md` of each folder.
  Proposed: it takes each dead end, each blind spot that stayed open, and each step that waits for the user (only the new template has `## For the user`).
  It also takes each place where the agent went around `lmt` or the skill.
- Each one is a possible gap, and the main agent gives it to the subagent of its dimension.
- The rule stays that no personal detail from a folder goes into a row.
- When there is no folder, the review says so and continues.
  At the time of this design there is none, and issue 158 asks for the first one.

**2. A check of the oldest entries.**

- Proposed: each subagent checks the 10 entries of its skill files that have the oldest "checked" dates, with one live request for each.
- Proposed: the result is one of three.

| Result | What occurs |
| --- | --- |
| The entry is correct | A row with the date, and the entry gets the new date in the pull request of the review |
| The entry is wrong, or its place is gone | A row in the errors of the skill, with the evidence |
| The place gave no answer | "Not checked" with the reason, and the old date stays |

`uv run task links` tells if an address answers, and this check tells if the text of the entry is true.

**3. The refused candidates.**

- Proposed: the list is `docs/refused-candidates.md`, a table with one row for each candidate.
- Proposed: the columns are the candidate with its address, its dimension, the reason and the date of the decision.
  The last column is the change that makes a new look correct.
- Each subagent reads the rows of its dimension first.
  It reports such a candidate again only when the change of the last column occurred, and it gives the evidence.
- When the person refuses a candidate, the pull request of the review adds its row.
- The file is a live file, so it does not name a design, and it holds no plan.
- Proposed: the first rows are the two services that this design examined and left out: Kagi Extract as a route to a page, and Google Cloud Vision as a command for reverse image search (2026-12-23-research-kagi.md, 2026-12-23-benchmark-reverse-image-search.md).

The present text asks for a money limit only for `lmt ask`.
Proposed: the person sets one cost limit for the full review, and it covers each paid command (spec-search.md).
Proposed: the main agent makes one folder for the review with `lmt init`, and each paid command names it with `--investigation`.
These two sentences come into the procedure with the ledger, and not with this part.

## The pull request template and the hook

| Place | Now | Then |
| --- | --- | --- |
| `Testing` in the template | The commands, the new tests, and how each new test failed one time before the code | The commands and the new tests |
| `Review` in the template | Each finding, and who did the review only when there is no finding | Who did the review, each finding, and what changed for it. Or "no agent review", and the maintainer starts one |
| The hook `review-reminder` in `prek.toml` | "review your own diff", with the rule in `AGENTS.md` | Proposed: "get an independent review of the diff", with the rule in `CONTRIBUTING.md` |

The hook only prints a line at each push, and it cannot fail.
No other hook, no check in `harness/` and no job in `.github/` names a rule that goes, so no code in `harness/` changes.
`harness/checks/pr_body.py` checks that five sections have text, and the text "no agent review" passes it.
Proposed: no new gate comes with these rules, because a new gate needs evidence of a problem (`CONTRIBUTING.md:115`).

## The old plugin

The files that name the task or the old plugin (issue 103):

| File | Change |
| --- | --- |
| `Taskfile.yml:98-103` | The task `legacy` goes |
| `AGENTS.md:109-110`, `CONTRIBUTING.md:242-261` | The entry and the section go |
| `docs/plugin.md:6-9` | The two lines on version 1.2.1 go. Proposed: the line "Version 2.0.0 is the first version" goes also, because it is history |
| `CHANGELOG.md:14-17` | Stays, because this file is history. The tag `v1.2.1` stays also |
| `.gitignore:8`, `prek.toml:7`, `pyproject.toml:308` | Proposed: `.claude/worktrees/` stays, because a contributor can have other worktrees there, and a gate must not read them |

A person who ran the task removes the folder with `git worktree remove .claude/worktrees/legacy-v1.2.1`.

## CI

### The workflow `Systems`

- The matrix gets a second system: `ubuntu-latest` and `windows-latest`.
- The two systems run the same steps: the tests of the toolkit with no coverage, then `uv run task start`.
- The tests of the toolkit then run two times on Linux, here and in the job `checks`.
  The new thing on Linux is the start of the toolkit as a user gets it.
- There is no macOS job, and the triggers, the time limit and the permissions stay.
- The part of the extras, which is last, adds a step for the tests of `lmt browser` to this workflow (spec-extras.md).

These docs change with the workflow: `docs/toolkit.md:266`, `docs/skill.md:94` and `CONTRIBUTING.md:95`.

### The required checks

The ruleset `main` of the repo (ID 30070336) requires two checks now: `checks` and `pull request`.
It gets two more, from the same app, GitHub Actions (integration ID 15368): `toolkit on ubuntu-latest` and `toolkit on windows-latest`.

The change is in the settings of the repo and in no file.
It is a change of a gate, so the maintainer makes it.
An agent makes it only with the word of the maintainer at that time.

The known traps:

- **The order.**
  The ruleset changes only after the new matrix is on `main` and the two jobs reported on one pull request.
  Before that, a required check with no job blocks each merge.
- **An open pull request.**
  A pull request whose last run is older than the new matrix has no Linux result, and it needs one new push.
- **The name.**
  A required check is the name of the job, which contains the name of the system.
  A change of the job name or of the matrix needs a change of the ruleset at the same time.
- **The API.**
  An update of the ruleset replaces its full list of rules, so the call must send each present rule again.

If the Windows runners fail for a long time, the maintainer can remove the check from the ruleset.
Of 60 runs, none failed because a runner was missing (2026-12-23-paid-search-and-long-investigations.md).

### The workflow `Live on Windows`

- The step "The search, from the install to the stop" goes.
- The steps for `lmt doctor` and `lmt frame` stay, and a person starts the workflow.
- `docs/toolkit.md:269` names only these two commands then, and it gets the line that starts the workflow from `docs/search.md:260`.
- `docs/search.md:172` and `docs/search.md:259-260` name the workflow for the search, so they change in the same pull request.
- The test file `test_live_search.py` belongs to spec-search.md.
  Until that part is done, the search on Windows has no live test.

## The earlier PRDs

The pull request of this part updates these decisions.

| Place | Present text | New state |
| --- | --- | --- |
| PRD 0001, "The tools" | The list of tasks with `legacy` | The list with no `legacy` |
| PRD 0001, "The workflow" | The agent reviews its own diff | An independent review by an agent |
| PRD 0001, "Alternatives that we did not select" | A reason says that the agent that wrote the code can do the review | Proposed: the reason says that an agent of the contributor does the review |
| PRD 0001, "The workflow" | CI is one workflow | The workflow `Systems` runs also, and its jobs are required |
| PRD 0001, "The workflow" | An agent merges its own pull request when CI passes | The approval comes first, as `AGENTS.md:36` says now |
| PRD 0001, "Designs, issues and contributors" | No rule says when a PRD is necessary | A large change has a PRD |
| PRD 0001, "Designs, issues and contributors" | The usual sequence of the maintainer | Goes |
| PRD 0001, "Designs, issues and contributors" | The template has four sections, and CI does not check `Review` | Five sections, and CI checks each one, as the code does now |
| PRD 0002, line 201 | The `legacy` task goes at the release | The task is gone |

## The lines that leave the repo

These lines are a way of work.
The maintainer can put them into their own settings, and nobody else edits a settings file of the maintainer.

- Use test-driven development: write each test before its code, and see it fail one time for the correct reason.
  Say in the pull request how each new test failed.
- Interview me about the design until we agree on each decision.
  Find the facts yourself, with research or a prototype, and ask me only for decisions.
- Open a pull request that holds only the PRD, and wait for my approval.
  Then write the specification and the plan for a large design, and wait for my approval again.
- Do the work from one main session.
  Follow the implementation plan, or divide the work into tasks in your own plan.
- Give bounded research, prototypes, code and tests to subagents, and bring their results together.
  Bring a question to me only when it needs my judgment.
- Review the diff in two parts, the standards and the intent, with a subagent for each part at the same time.

## The issues

| Issue | When it closes |
| --- | --- |
| 103, the `legacy` task | With the pull request of this part |
| 104, the Windows job as a required check | After the change of the ruleset, and not with the pull request |

## Open points

- **For the maintainer:** the change of the ruleset, at the time when the two jobs reported.
- **Settled by the maintainer:** principle 4 is the place for the rule that the plugin needs no other plugin.
- **Settled by the maintainer:** `docs/refused-candidates.md` is the home for the refused candidates.
- **Settled by the maintainer:** the language rule is no condition for an issue or a Discussion.
- **Settled by the build:** `uv run task start` passes on a Linux runner of GitHub.
  Its 16 tests passed there on 2026-12-23, in the first pull request with the new matrix.
- **For the first improvement review:** almost all "checked" dates of the skill are in December 2026.
  So the check of the 10 oldest entries can have little value before some months pass, and the review can change the number.
