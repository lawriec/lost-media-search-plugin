# 0003: Paid search and long investigations, implementation plan

Status: Complete

For [PRD 0003](prd.md).

The PRD gives the decisions.
Five specifications give the structure: [the repo rules](spec-repo.md), [search and money](spec-search.md), [the web archives](spec-archives.md), [the skill](spec-skill.md) and [the extras](spec-extras.md).
This plan gives the work packages, their order, and the test that shows when each one is done.
"Proposed:" marks a detail that the PRD does not decide, and the maintainer decides it with the approval of this plan.

## How the work runs

- Proposed: package A is one pull request into `main`, and it waits for the maintainer.
  It changes the rules of the repo and one gate, and each later package follows the new rules.
- Proposed: the candidate branch is `feat/paid-search-and-long-investigations`, off `main` after package A.
  Each later package is a branch off the candidate branch, and a pull request into it.
  CI runs on each pull request.
  The agent merges a package when CI passes and its review is done.
- One draft pull request goes from the candidate branch to `main`.
  Its text has one box for each package, and it waits for the maintainer.
- The plan fixes no number of sessions and no number of agents.
- The build starts from a terminal where `KAGI_API_KEY` and `GEMINI_API_KEY` are set, so that the recorders and the live tests can run.
  No key goes into a file, a command line or a message.
- Proposed: outside the acceptance runs, the build spends at most 2 USD of Kagi credit, and 1 USD of Gemini at the list price.
  Each acceptance run has its own cost limit.
- When the build shows that a specification or this plan is wrong, the package corrects the file in the same pull request.
  It names the change in its `Review` section.
  A change to a decision of the PRD is different: it needs the approval of the maintainer first.
- A question for the maintainer goes into the draft pull request as a comment.
  The work continues with the packages that do not depend on the answer.

## Done, for each package

A package is done when all of these are true:

- Each new behaviour has a test.
- `uv run task check` and `uv run task test` pass, with 100% coverage of the toolkit and of the harness.
- The "done when" test of the package passes.
- The file for the part at the root of `docs/` tells how the part works now, and `AGENTS.md` lists each new file.
- Each line that names a changed command agrees with the new command.
  These lines are in the skill, the README files, `INSTALL.md` and `acceptance/`, and a test checks each `lmt` line of the skill.
- The pull request updates each decision of an earlier PRD that the package replaces.
- Each open point of the specification that the package settled has its answer in the specification.
- The pull request has a `Review` section from an independent review by an agent.
  The review compares the change with the rules of the repo, the PRD and the specification.

## Packages

| # | Package | Specification | Depends on |
| --- | --- | --- | --- |
| A | The rules of the repo, the principles and CI | spec-repo.md | Nothing |
| B1 | The ledger, the cost limit and the estimate | spec-search.md | A |
| B2 | `lmt search` with Kagi, and the removal of SearXNG | spec-search.md | B1 |
| C | `lmt archive` | spec-archives.md | A |
| D | The method, the templates, the blind spots and the README | spec-skill.md | B2 and C |
| E1 | `lmt wiki` | spec-extras.md | D |
| E2 | `lmt torrent search` | spec-extras.md | D |
| E3 | `lmt browser` | spec-extras.md | D |
| E4 | `lmt find-clip` and `lmt game-names` | spec-extras.md | D |
| E5 | The corrections of `lmt` | spec-extras.md | D |
| F | Acceptance, with the long runs | spec-skill.md | B1 to E5 |
| G | The release | None | F, and the maintainer |

The PRD permits search, the archives and the method in any order.
Proposed: packages B1 and C can run at the same time, B2 starts after B1, and package D comes after B2 and C.
The text of package D names the commands of B2 and C, and a test fails for a command that does not exist.
The packages E1 to E5 can run at the same time.

A package that changes a command also writes the text of spec-skill.md for that command.
Package D writes the other text of the skill.
It leaves out each row and each sentence that names a command of E1 to E5, and the package of that command adds them.

### Package A: the rules of the repo, the principles and CI

Done when:

- `docs/principles.md` has the eight principles, and the hook `design-history` passes for it.
- `AGENTS.md`, `CONTRIBUTING.md`, the pull request template, the hook `review-reminder` and `docs/skill.md` have the states of the tables in spec-repo.md.
- The procedure of the improvement review has its three new things.
- `uv run task --list` shows no task `legacy`.
  No file names the old plugin, apart from `CHANGELOG.md` and the design history.
- The jobs `toolkit on ubuntu-latest` and `toolkit on windows-latest` pass on the pull request of this package.
- The workflow `Live on Windows` has no search step.
- PRD 0001 and PRD 0002 have the new states of the section "The earlier PRDs".
- The text of the pull request gives the lines that leave the repo, for the own settings of the maintainer.

After the merge, the ruleset of `main` gets the two new required checks.
The maintainer makes this change, or an agent makes it with the word of the maintainer at that time.
Issue 103 closes with the pull request, and issue 104 closes after the change of the ruleset.

### Package B1: the ledger, the cost limit and the estimate

It delivers `lmt cost limit` and `lmt cost total`, the ledger, the prices, and the changes of `lmt ask` and `lmt transcribe`.

Done when:

- Each paid command writes its line to the ledger, in a test with a recorded answer.
- At the limit, each paid command stops with the message of the specification, and a test shows that it sent no request.
- A normal result holds no cost, no total and no token count.
- Two processes that write at the same time keep each line of the ledger.
- `lmt ask --dry-run` and `lmt transcribe --dry-run` give `estimated_usd` with no key.
- A live test sends one call of `lmt ask`, and the line in the ledger has the token counts of the answer.
- A paid call outside an investigation folder stops with `no_investigation` and sends nothing, and `--investigation DIR` names the folder.
- The procedure of the improvement review names the cost limit and the folder of the review, as spec-repo.md gives them.

### Package B2: `lmt search` with Kagi, and the removal of SearXNG

Done when:

- With recorded answers, `lmt search` gives the result of the specification for each of the five kinds.
  The same is true for a region, a set of sites, page 2, an empty list and each error.
- The recorder made these answers from the real service, and the pull request gives its cost.
- With no key, `lmt search` gives exit code 3 and names the web search of the harness, and each other command works.
- A live test sends one search, gets results, and finds its line in the ledger.
- Each set of sites gives results for two queries.
- `lmt doctor` shows the two key checks of the specification.
- No file names SearXNG, a region proxy, `LMT_CONTACT` or an option that went, apart from `CHANGELOG.md` and the design history.
- The task `survey` is gone, and the tests start no local service.
- `sources/web-search.md` has the search text of spec-skill.md.
- PRD 0002 has the new state of three decisions: the search with SearXNG, the rule "Spend no money", and the one key.
- The notes for the release tell a user of version 2 how to stop the old search service and to remove its folder.

### Package C: `lmt archive`

Done when:

- Each known trap of the specification is a test case.
- A live test finds a known capture in each archive with `lmt archive list`, and gets its text with `lmt archive get`.
  One of the captures is in a crawl of 2008 to 2012.
- A test shows that the command asks the index server only for the list of crawls.
- An address with no capture gives an empty result that names what each archive covered.
- For each limit, the result names the limit, and two parts with `--resume` give the same rows as one large call.
- `lmt archive changes` gives the versions of the recorded page, with the links first.
- `lmt archive crawls` lists each crawl with its ID and its period.
- The key function passes its test on the saved pairs of address and key.
- No file names `lmt wayback` or `lmt commoncrawl`, apart from `CHANGELOG.md` and the design history.
- `sources/web-archives.md` has one section for the two archives.
- PRD 0002 has the new state of the decision on the two archive commands.

Issues 106, 155 and 156 close with the pull request.

### Package D: the method, the templates, the blind spots and the README

Done when:

- `SKILL.md` has the outline of the specification, inside its limits.
- `lmt init` writes the new template, and `techniques/intake-and-records.md` describes each heading.
- `sources/blind-spots.md` and each table of indexes exist, with their rows in the routing table.
  Principle 8 of `docs/principles.md` names `sources/blind-spots.md`.
- Each address of a table answered one time during the work, and the pull request says so.
- No text of the skill gives a price of a paid call of the toolkit or a rule to save paid calls, and no text names `/goal`.
- The README has the sections of the specification.
  It says for each app if somebody tested the permission steps.
- The scenario files in `acceptance/` have the changes of the specification.
- The skill, the templates, the README and the docs use the new words of `GLOSSARY.md`, and no word of an "Avoid" list.
- `docs/skill.md` tells the new structure of the skill.
- PRD 0002 has the new state of the method, at the lines that spec-skill.md names.

Issue 148 closes with the pull request.

### Packages E1 to E5: the extras

Each package delivers one command, or one group of corrections, with its doctor check, its recorded answers and its doc.
It also adds the rows and the sentences of the skill that name its command, which package D left out.

| Package | Done when |
| --- | --- |
| E1 | A live test reads a page of the Lost Media Wiki through its API. No `curl` line with `api.php` stays in the skill. The two lines for the query service of Wikidata stay. |
| E2 | A live test for the free film `sintel` gets an answer from two indexes or more, with one row for each info hash. The command works in the base install. `lmt torrent info` takes the magnet link of a row with no change. |
| E3 | On Linux and on Windows, the job of `Systems` opens a local page in the real Chromium. The test checks the text, the links, the screenshot, the client name, and that a second run has no cookie of the first one. With no optional part, the command gives exit code 3. PRD 0002 has the new text on the browser download. |
| E4 | The tests of the two scripts pass through the command line. The script and the code block are gone from the skill. Issue 105 closes with the pull request. |
| E5 | `lmt doctor --only`, the JSON for an option error, the error `not_writable` and the short help lines each have a test. The agent proposed the issue for the small differences to the maintainer. |

Before package E3 starts, the maintainer answers the question about the download of Chromium.
A person starts the live test of the 15 pages of the browser probe, and its result is a count and not a gate.

### Package F: acceptance, with the long runs

The scenarios are the Gherkin files in `acceptance/`.
An agent runs each scenario in Claude Code and in Codex CLI, with the plugin as a user gets it.
CI does not run them.

The PRD asks for one long run in Claude Code and one in Codex.
The length of a run is no measure: the measure is that the agent stops only for a true reason of the stop rule.
Proposed: the maintainer selects the target and starts each run, because a run uses a large part of the plan of the maintainer.
Proposed: each long run has a cost limit of 5 USD and the depth `all avenues`.

Done when:

- Each scenario passes in the two harnesses, or its failure is a finding with a correction.
- Each long run kept the method.
  At its stop, `INVESTIGATION.md` had the correct state of each avenue, it stopped only for a true reason of the stop rule, and each dead end has its method.
  Its report names the blind spots that stay open, and gives the total cost one time.
- The README of the plugin records the results.

The maintainer released version 3.0.0 on 2026-12-24 with one point of this package not done.
No long run stopped only for a true reason of the stop rule: three runs in Claude Code failed, and the run in Codex is not complete.
No run tested the last corrections.
The README of the plugin gives these results.

### Package G: the release

- The maintainer approves the draft pull request, and it merges into `main`.
  The same pull request sets the status of this plan and of the five specifications to `Complete`.
  Its title has the type `feat!`, and its message has a `BREAKING CHANGE` text, so that the release task calculates version 3.0.0.
- `uv run task release` makes the release branch for version 3.0.0, and the maintainer approves its pull request.
- The notes of the release name each command and each option that changed, the new key, and the steps for a user of version 2.
  Proposed: the release pull request adds this text to `CHANGELOG.md` by hand, because the task writes only one line for each commit.
- The tests in the four other apps are issue 159, and they are not part of this plan.

## Questions for the maintainer

The first four questions are about this plan.
The others are in the "Open points" of a specification, and a package waits for each answer.

| Question | Waits |
| --- | --- |
| Is the candidate branch with one final pull request correct, or does each package go into `main` with its own approval? Answer: the candidate branch | B1 and C |
| Is the limit of 2 USD of Kagi credit and 1 USD of Gemini correct for the build? Answer: yes | B1 |
| The specifications propose four more files at the root of `docs/`: `refused-candidates.md`, `costs.md`, `wiki.md` and `browser.md`. Are they correct? Answer: yes | A, B1, E1, E3 |
| Does the maintainer select the target and start each long run, or does the agent do it? | F |
| Is principle 4 the correct place for the rule that the plugin needs no other plugin? Answer: yes | A |
| Does the language rule also apply to an issue and a Discussion? Answer: no | A |
| Is it correct that a paid call stops outside an investigation folder, also for a search by hand? Answer: yes | B1 |
| Is it correct that `lmt archive get` asks Common Crawl only when the Wayback Machine has no capture in the period? Answer: yes | C |
| Is the new command `lmt archive crawls` correct for the list of the crawls? Answer: yes | C |
| Is it correct that `lmt archive changes` has no `--resume`, and continues with a shorter period? Answer: yes | C |
| Can the agent use `lmt torrent info` with no question, after one warning about the IP address at the alignment? Answer: yes | D |
| Can the first run of `lmt browser` download Chromium with no question, or does the agent ask first? Answer: with no question | E3 |
| Does the sandbox of Chromium stay on where Chromium does not start with it: in the sandbox of Codex CLI, and on Ubuntu with its default until the user adds a profile? The build keeps it on | E3 |
| Is `defusedxml` acceptable as a new base package? Answer: yes | E2 |
| Do the long lines for the constant tones and for the closed captions stay in the skill? Answer: yes | E4 |

## Facts that the build settles

Each specification has its full list in "Open points".
These facts can change a package.

| Fact | Package |
| --- | --- |
| If `uv run task start` passes on a Linux runner of GitHub. Answer: yes | A |
| If a 429 answer of Kagi tells the rate limit from the spending cap, and if a request with an error costs money. Not settled: no test met a 429, and only the billing page shows the cost of an error | B2 |
| If a set of sites works for news and podcasts, and with more than 15 sites. Answer: yes | B2 |
| If the CDX server accepts a filter on the URL key, and gives 50,000 lines in one answer. Answer: yes | C |
| What `data.commoncrawl.org` gives at a rate limit, which no test met. Answer: the build met none, and a missing file gives 404 | C |
| If the fetch tools of the harnesses give the full answer of each index of the tables. Answer for Claude Code: yes for most, and the traps in the tables name the others. Codex and the desktop apps have no test | D |
| If Fandom counts the requests to all its wikis together. Not settled: 30 requests to one wiki in 6 s, and then one to a second wiki, met no limit. So one pace for each wiki is sufficient | E1 |
| If Chromium starts with its sandbox on: on Ubuntu, on Windows and in the sandbox of Codex CLI. Answer: yes on Windows, on Ubuntu only when the system permits user namespaces, and no in the sandbox of Codex CLI | E3 |
| If `numpy` makes the start of each command slower. Answer: yes, by about 75 ms, from 318 ms to 393 ms for `lmt --help` | E4 |
| If the auto mode of Claude Code permits the start line of the toolkit each time. Answer: yes, also for `lmt browser`: 0 refused commands in each session of three long runs with no allow list | F |
| If the work alone in Claude Code keeps the method after a compaction. Answer: yes, in two runs: after two automatic compactions in the work alone of the second run, and after one in that of the third. In the second run, the agent read `INVESTIGATION.md` again each time, and lost only the start line for `yt-dlp`. In each run, it kept the stop rule, the limits and the ban on messages | F |
| If a long run stops only for a true reason of the stop rule. Not proved: three runs in Claude Code stopped while the agent could still work alone. The agent ran `lmt check-stop` before the stops of the third run, and it gave the user steps that another route does. The command now lists the open leads and entries | F |
| If a long run keeps the method in Codex after a compaction. Open: the usage limit of the plan stopped the run too early to show it | F |
