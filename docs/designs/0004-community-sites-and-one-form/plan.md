# 0004: Community sites, the search log and one form, implementation plan

Status: Complete

For [PRD 0004](prd.md).

The PRD gives the decisions.
Four specifications give the structure: [the forms and the corrections](spec-forms.md), [the community sites](spec-community-sites.md), [the search log and the messages](spec-investigation.md) and [the media commands](spec-media.md).
This plan gives the work packages, their order, and the test that shows when each one is done.
"Proposed:" marks a detail that the PRD does not decide, and the maintainer decides it with the approval of this plan.

## How the work runs

- One pull request holds the PRD, the specifications, this plan and the records.
  The maintainer approves it before the build starts, and the approval changes the status of the PRD to `Accepted` in that pull request.
- Each release has a candidate branch.
  - `feat/small-corrections` is the candidate of version 3.2.0, off `main`.
  - `feat/community-sites-and-one-form` is the candidate of version 4.0.0, off the candidate of version 3.2.0.
    When a package merges into the first candidate, the agent merges the first candidate into the second.
- Each package is a branch off its candidate, and a pull request into it.
  CI runs on each pull request.
  The agent merges a package when CI passes and its review is done.
- One draft pull request goes from each candidate to `main`.
  Its text has one box for each package, and it waits for the maintainer.
  No agent merges into `main` before the maintainer approves the pull request.
- After the maintainer approves a candidate, the agent merges it and makes the release with `uv run task release`.
  The release pull request also waits for the maintainer.
  The final pull request of a candidate closes each issue of its packages, and #189 and #217 close with version 4.0.0.
  Version 3.2.0 comes first.
  Then the agent merges `main` into the second candidate, before its approval.
- One session orchestrates the build.
  Each package has its own session, with Opus at high effort as the maintainer asked, in its own worktree below `.claude/worktrees/`.
  A session can use subagents.
  At most four package sessions run at the same time, because of the limit of the plan of the maintainer.
- Each session writes its report to `.claude/worktrees/build-reports/0004/<package>.md`, which git ignores.
- The build starts from a terminal where `KAGI_API_KEY` and `GEMINI_API_KEY` are available to a session that needs them.
  No key goes into a file, a command line or a message.
- The build spends at most 2 USD of Kagi credit and 2 USD of Gemini at the list price.
  The design discussion spent 0.05 USD of the Kagi limit.
- When the build shows that a specification or this plan is wrong, the package corrects the file in the same pull request.
  It names the change in its `Review` section.
  A change to a decision of the PRD needs the approval of the maintainer first.
- Browser windows can open on the screen of the computer during the build.
  Package S3 opens about 150 pages.

## When the build stops for the maintainer

The orchestrator stops and calls the maintainer only for these four things:

1. The money goes above a limit of this plan.
2. A step needs the hands of the maintainer: `sudo`, a sign-in or a key.
3. The plan of the maintainer reaches its limit.
4. The build shows that a decision of the PRD is wrong, and no package can continue without a new decision.

For each other problem, the package that has it stops, the other packages continue, and the point goes onto the list for the end.
This includes a gate that seems wrong, and each proposal for a new issue.
At the end, the orchestrator gives the maintainer this list: what happened, what is open to decide, and what to know.

## Done, for each package

A package is done when all of these are true:

- Each new behaviour has a test.
- `uv run task check` and `uv run task test` pass, with the coverage gate.
- The "done when" test of the package passes.
- The file for the part at the root of `docs/` tells how the part works now, and `AGENTS.md` lists each new file.
- Each line that names a changed command agrees with the new command.
  These lines are in the skill, the README files, `INSTALL.md` and `acceptance/`.
- The files of the earlier designs did not change.
  The PRD of this design applies where it disagrees with an earlier PRD, and `docs/forms.md` gives the present forms.
- Each open point of the specification that the package settled has its answer in the specification.
- The pull request has a `Review` section from an independent review by an agent.
  The review compares the change with the rules of the repo, the PRD and the specification.

`SKILL.md` is at its word limit, and the limit is a gate.
A package that adds text to `SKILL.md` removes other text, or puts its text into a reference file.

## Packages

### Version 3.2.0

| # | Package | Issues | Specification | Depends on |
| --- | --- | --- | --- | --- |
| S1 | The corrections in progress | #187, #188, #190, and `lmt doctor --only` of #189 | spec-forms.md | Nothing |
| S2 | The local shellcheck, and a period for the history and the log of a wiki page | #194, #209 | spec-forms.md | Nothing |
| S3 | The test of the addresses with a browser | #198 | spec-forms.md | Nothing |
| S4 | The facts of the skill on Arctic Shift and on the forum, and the README texts | #191, #210, #160 | spec-forms.md | S3, for the lines that the two packages change |
| S5 | The release of version 3.2.0 | None | None | S1 to S4, and the maintainer |

S1, S2 and S3 can run at the same time.

- **S1** starts from the commit `b0221c6` of the branch `feat/small-lmt-corrections`, which is from version 3.0.0.
  It moves the work to the candidate, compares it with each issue, and completes the tests and the docs.
  Done when: each row of the table in spec-forms.md for these issues is true.
- **S2.**
  Done when: the local check fails for a shell error in a workflow, and one call gives the revisions or the log entries of one period.
- **S3** runs on the real screen of the computer, and no other package uses `lmt browser` at the same time.
  Done when: the record has a row with a date for each address, the skill agrees with each row, and `lmt browser` knows each check page that the test found.
- **S4.**
  Done when: the lines on Arctic Shift agree with the state of the service on that day, the README has the two texts, and the pull request gives the decision of #210 with its evidence.
  The final pull request of the candidate closes #160 and #210.
- **S5.**
  The maintainer approves the draft pull request, and the agent makes the release.

### Version 4.0.0

| # | Package | Issues | Specification | Depends on |
| --- | --- | --- | --- | --- |
| L1 | The one form | #189 | spec-forms.md | S1 |
| L2 | The readers of the forum and of Fandom, and the comments of an article | #217 | spec-community-sites.md | L1 |
| L3 | Reddit, `lmt forum search`, the checks of the doctor, the weekly run, the principle and the README | #217, #157 | spec-community-sites.md | L2 |
| L4 | The search log | #193 | spec-investigation.md | L1 |
| L5 | The six messages | #208 | spec-investigation.md | L4. The warning for the paid calls is in the ledger, so `lmt forum search` of L3 gets it with no code |
| L6 | `lmt compare` | #195 | spec-media.md | L1 |
| L7 | Several sources for `lmt ask` | #196 | spec-media.md | L1 |
| L8 | `lmt sheet`, `lmt text`, and the titles from a file | #199, #201, #200 | spec-media.md | L1 |
| L9 | The examples in the help | #207 | spec-media.md | L2 to L8 |
| L10 | The review of the full diff, and acceptance | None | All | L9 |
| L11 | The release of version 4.0.0 | None | None | L10, S5, and the maintainer |

After L1, the packages L2, L4, L6, L7 and L8 can run, four at the same time.
L3 follows L2, and L5 follows L4.

- **L1.**
  Done when: each thing of the table "The one form" has one form in all commands, `docs/forms.md` has the table of the codes with a test, and the docs, the skill and the help texts use the new forms.
- **L2** makes the model, the command `lmt forum` with `list` and `thread` for the forum and for Fandom, and `lmt wiki comments`.
  Done when: one call reads a full thread from each of the two sites and names the missing pages, the tests use saved pages, and each route has a live test that passes from the computer of the build.
- **L3.**
  Done when:
  - `lmt forum thread` gives a capture of a Reddit thread with its date, and the Arctic Shift parts are built or the report proposes an issue.
  - `lmt forum search` gives the three groups for a paid search, and its cost is in the ledger.
  - `lmt doctor` has the three checks.
  - The workflow of the weekly run exists, and the report says which sites a runner can reach, or that only the first runs after the release can tell.
  - `docs/principles.md` has the exception, and the README, the skill and the help have the facts on Reddit and on the terms.
  - The final pull request of the candidate closes #217 and #157, and a comment on #157 answers each of its questions.
- **L4.**
  Done when: each command of the table in spec-investigation.md writes its line, `lmt log` and `lmt log add` work, `lmt check-stop` prints the section with the reminder, and `lmt init` makes no `search-log.md`.
  A new command of another package gets its line with no code of its own.
  L4 also gives `--investigation` to each command that writes to the log, the present ones and the new ones.
- **L5.**
  Done when: each of the six messages has a test for its condition and a test for the case where it must not print.
- **L6.**
  Done when: the record has the results of the research with the reason for the selected technique, and the command works on the six cases, or its docs name the cases where it does not.
- **L7.**
  Done when: one call asks one question about several sources, the estimate counts all of them, and a live test with two short clips passes.
- **L8.**
  Done when: a task that needs a sheet of the frames of an item, the text of a saved page, or the text of many pages of one wiki needs no code of the agent.
- **L9.**
  Done when: the help of each command has examples, and the test finds an example with an option that the command does not have.
- **L10.**
  - One session reviews the full diff of the candidate against the PRD, the specifications and the rules of the repo, and corrects each finding.
  - The short acceptance scenarios of `acceptance/` run one time in Claude Code, with the plugin of the candidate.
    There is no long run and no run in Codex CLI.
  - A session that did not do a run judges it against its scenario.
  - Each failure has a correction, or a point on the list for the maintainer.
  - `acceptance/README.md` has the results.
  - The plan and the four specifications get `Status: Complete`.
- **L11.**
  The maintainer approves the draft pull request, and the agent makes the release.

## Questions for the maintainer

The design discussion settled each question that the build needs.
A new question goes onto the list for the end, as the section "When the build stops for the maintainer" says.

## Facts that the build settles

- The full list of the error codes with two meanings (L1).
  The section "Error codes" of [spec-forms.md](spec-forms.md) has it.
- The structure of a post of a guest, and of a post with an uploaded file, on the forum (L2).
  The section on the forum of [spec-community-sites.md](spec-community-sites.md) has the answer.
- Which sites a GitHub runner can reach (L3).
  It reaches the three of them.
- If Arctic Shift answers (L3).
  It did not, and the section "Reddit" of the same specification has the answer.
- The technique of `lmt compare` and its thresholds (L6).
- The limits of the model service for several sources (L7).
- If `yt-dlp` gives the preview pictures of YouTube, and which code makes the text of a saved page (L8).

The sections of the commands and "Open points" of [spec-media.md](spec-media.md) have the answers of L6, L7 and L8.
