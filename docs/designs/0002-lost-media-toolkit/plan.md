# 0002: Lost Media Toolkit, implementation plan

Status: Complete

For [PRD 0002](prd.md).

The PRD gives the decisions.
The two specifications give the structure: [the toolkit](spec-toolkit.md) and [the skill](spec-skill.md).
This plan gives the work packages, their order, and the test that shows when each one is done.

## How the work runs

- The candidate branch is `feat/lost-media-toolkit`, off `main`.
- Each package is a branch off the candidate branch, and a pull request into it.
  CI runs on each pull request.
  The agent merges a package when CI passes.
- One draft pull request goes from the candidate branch to `main`.
  Its text has one box for each package, and the agent ticks a box when the package is merged.
  This pull request waits for the maintainer.
- One main session does the work, and it gives a package or a part of one to a subagent.
  The session starts from a terminal where `GEMINI_API_KEY` is set, so that the live tests can run.
- When the build shows that a specification or this plan is wrong, the package corrects the file in the same pull request and names the change in its `Review` section.
  The maintainer sees each such change in the final pull request.
  A change to a decision of the PRD is different: it needs the maintainer's approval first.
- A question for the maintainer goes into the draft pull request as a comment, and the work continues with the packages that do not depend on the answer.

## Done, for each package

A package is done when all of these are true:

- Each new behaviour has a test that failed first.
- `uv run task check` and `uv run task test` pass, with 100% coverage of the toolkit and of the harness.
- The "done when" test of the package passes.
- The file for the part at the root of `docs/` tells how the new part works.
- The pull request has a `Review` section against `AGENTS.md`, the PRD and the specification.

## Packages

| # | Package | Depends on |
| --- | --- | --- |
| 0 | The skeleton and the gates | Nothing |
| 1 | The shared core, `lmt init` and `lmt doctor` | 0 |
| 2 | `lmt search` | 1 |
| 3 | `lmt wayback` and `lmt commoncrawl` | 1 |
| 4 | `lmt ask`, `lmt transcribe` and the benchmark runner | 1 |
| 5 | `lmt frame` and `lmt captions` | 1 |
| 6 | `lmt torrent` | 1 |
| 7 | `SKILL.md`, the templates and the skill checks | 0 |
| 8 | The reference files in `sources/` | 7, and the package of each command that a file names |
| 9 | The reference files in `techniques/`, `media/` and `regions/` | 7, and 4 and 5 for `techniques/audio-and-video.md` |
| 10 | The install guide, the README files and the docs | 2 to 9 |
| 11 | Acceptance | 10 |
| 12 | The release | 11, and the maintainer |

Packages 2 to 7 can run at the same time after package 1.
Packages 8 and 9 can run at the same time, with one subagent for each group of files.

### Package 0: the skeleton and the gates

It delivers:

- The plugin folder with the new name, and the new name in the marketplace file, the tasks, the release settings and the docs.
- The toolkit package with each command of the specification.
  A command has its options and its help text, and its body gives the error "not built yet" in the form of the specification, with exit code 1.
- The gates for the toolkit: lint, types, import layers, and 100% coverage.
- The tasks `live` and `bench`, which have nothing to run yet.

Done when:

- `uv run task check` and `uv run task test` pass.
- The tests of the toolkit run on the Python version that a user gets.
- `lmt --help` shows each command of the specification, when an agent starts it with the start command of the specification from a folder outside the repo.
- `claude plugin validate` passes for the plugin.

### Package 1: the shared core, `lmt init` and `lmt doctor`

It delivers the output contract, the errors, the HTTP client with its pacing, the state folder and the configuration.
It delivers `lmt init` with the templates of the skill specification, and `lmt doctor` with the checks that need no other package.
Each later package adds its own check to `lmt doctor`.

Done when:

- `lmt init test-case` makes the folder and the entry file of the skill specification.
- `lmt doctor` with no key reports the missing key with its remedy, and its exit code is the one of the specification.
- No file appears in the plugin folder after a run.

### Package 2: `lmt search`

Done when:

- A live test starts SearXNG from an empty state folder and gets results for one query.
- A search with `--region jp` sends the language and the region parameters.
- With a proxy variable that points at a dead port, the command sends no search and gives the error of the specification.
- The defect "Bing returns no results when a language is set" has a test, and it is corrected or the engine is off for a region search.

### Package 3: `lmt wayback` and `lmt commoncrawl`

Done when:

- Each known trap of the specification is a test case.
- A live test finds a known capture in each archive and gets its text.
- A page with no capture gives an empty result and not an error.

### Package 4: `lmt ask`, `lmt transcribe` and the benchmark runner

Done when:

- Each known trap of the specification is a test case, with the service replaced in the unit tests.
- `uv run task bench` runs the audio and the video benchmark from `tests/toolkit/benchmark/`, gets the clips from their public sources, and writes a result file.
- The result is not worse than the recorded result of 2026-12-21.
- A refusal for the daily limit gives the message of the specification.
- The cost table of the skill has numbers from a real run.
- The question "does Google offer a name that follows its newest model" has an answer, and the default model follows the rule of the PRD.

### Package 5: `lmt frame` and `lmt captions`

Done when:

- Each known trap of the specification is a test case.
- A live test writes a frame of the benchmark film at an exact time, and the frame shows the title card.
- The captions of one public video become clean text with no repeated lines.

### Package 6: `lmt torrent`

Done when:

- Each known trap of the specification is a test case.
- A live test reads the file list of one free torrent from its magnet link and downloads nothing.
- A download stops when it is complete and does not seed.
- The base install works with no torrent package.

### The sources of the method, before package 7

The maintainer named three sources of technique that no research of the design read: the handbook, the Lost Media Wiki with its forum, and the Reddit communities of lost media.
The research examined only how an agent reads those sites.

The Lost Media and Research Handbook by Ziggy Cashmere is the first source.
The maintainer's copy is version 1.6 of 2023-08-27, with 50 pages, at `~/Downloads/The Lost Media and Research Handbook.pdf`.
It is the work of another author, so it does not go into the repo.
If the file is not there, ask the maintainer for it.

Before package 7 starts, a subagent reads all of the handbook and writes a record `research-handbook` in `records/`.
It also reads the guides that the two communities wrote about how to search, to a limit of about 10 pages: the guide pages of the wiki through its API, and the wiki and the pinned posts of the Reddit communities through the archive.
The record gives the structure of the handbook, its method, and a table of each piece of knowledge with its home in the skill.
Each row has one mark: in the old skill, new, or in conflict with the skill specification.
The record gives the knowledge in its own words and copies no passage.
A conflict with a decision of the PRD goes to the maintainer before the writing starts.

### Package 7: `SKILL.md`, the templates and the skill checks

It delivers `SKILL.md` with the method, the lenses and the full routing table, and the templates.
The skill text of the templates is `techniques/intake-and-records.md`, so this package writes that file, and package 9 writes the other files of `techniques/`.
The template of `INVESTIGATION.md` in the toolkit belongs to package 1, with `lmt init`.
It delivers the checks of the harness for the skill.

Done when:

- The checks pass: each reference file of the routing table exists or is in a list of files that are not written yet, the text has no variable of one harness, no file of the plugin names the design history, and each file is below its limit.
- A check finds each file path that a skill file names in a code span, and it fails when the file does not exist.
  The link check of Markdown does not see such a path.
- The check of the versions passes: the manifest, the marketplace file and the package have one version.
- `SKILL.md` names only commands that the toolkit has.
- The pull request says what the method took from the handbook record.

### Packages 8 and 9: the reference files

Each file follows its row in the skill specification: its question, its source and its budget.
A writer reads the source, keeps the durable knowledge, and tests each command that the file gives.

Done when:

- Each file of the routing table exists, and the list of files that are not written yet is empty.
  `techniques/audio-and-video.md` comes after packages 4 and 5, because it gives their commands, so this line passes only then.
- Each command in a file ran one time during the work, and the pull request says so.
- Each piece of knowledge that the audit lists as worth keeping is in exactly one file.
- Each idea in the record of the closed pull requests is in a file, or the pull request says why it is not.
- Each row of the handbook record with the mark "new" is in a file, or the pull request says why it is not.
- No file names a thing that the PRD removed.

### Package 10: the install guide, the README files and the docs

It delivers the install guide for an agent, the README of the plugin and of the repo, `docs/toolkit.md` and `docs/skill.md`, the facts of each harness in `docs/plugin.md`, the procedure for an improvement review in `CONTRIBUTING.md`, and the checklist for the hand tests.

Done when:

- A new agent in an empty folder installs the plugin from the guide alone, and `lmt doctor` passes.
- The procedure for an improvement review says that a person starts it and no schedule does.
  It says that each proposal gives its evidence, and that its result is a pull request, an issue, a Discussion or no change.
  It names its sources:
  - the handbook
  - the Lost Media Wiki and its forum
  - the lost media wikis of other languages
  - the wiki of the lostwave community
  - the Reddit communities
  - the videos that explain an investigation
  - the investigations that users did
- The agent wrote the text of one GitHub Discussion for each idea of the PRD section "Not part of this PRD", and it created them after the maintainer approved the text.

### Package 11: acceptance

The scenarios are Gherkin files in `acceptance/`.
An agent runs each scenario in Claude Code and in Codex CLI, with the plugin as a user gets it.
CI does not run them.

| Scenario | It shows |
| --- | --- |
| First use | On a machine with no key, the agent runs `lmt doctor` and tells the user how to get a key |
| Intake | From a vague memory, the agent asks its questions in rounds, writes a brief, and waits for approval |
| A find | For media that is on the Internet Archive, the agent finds it, examines it with `lmt ask`, and reports a find with its evidence |
| A dead page | For a page that is gone, the agent gets the text from an archive and records the search |
| A contact | The agent writes a draft for a contact and a contact record, and sends nothing |

Done when:

- Each scenario passes in the two harnesses, or its failure is a finding with a correction.
- The README of the plugin records the results.

### Package 12: the release

- The maintainer does the hand tests in Cowork and in ChatGPT from the checklist, and one real investigation.
  `docs/plugin.md` records for each app: if the skill loads, if the start command runs, and how a user sets `GEMINI_API_KEY` there.
  The maintainer decided that these tests do not come earlier: the layer of each app is thin, and a defect there does not change the toolkit or the skill.
- The agent corrects what these show.
- The final pull request sets version 2.0.0, removes the `legacy` task, and changes `CONTRIBUTING.md` for the end of the candidate branch.
  It also sets the status of this plan and of the two specifications to `Complete`.
- The maintainer approves the pull request, runs the release, and gives the repo its new name.

## Facts that the build settles

| Fact | Package |
| --- | --- |
| How the toolkit tests run on the Python version of a user. Settled: the harness and the toolkit are one uv workspace on that version | 0 |
| If the start command works from a folder that the user cannot write to | 0 |
| The name that follows the newest Gemini model. Settled: no name follows the general tier, so the default is the fixed name `gemini-helium`, and `lmt doctor` names a newer model | 4 |
| If the speech model of Google is an option of `lmt transcribe`. Settled: not in version 2.0, because each of its modes changed or lost speech with no warning in the test of 2026-12-21 | 4 |
| The cause of the Bing defect. Settled: Bing gives a page with no results when the request names a country that is not the country of the IP address, so the settings turn `bing` off, and the command refuses it for a region | 2 |
| How a user of Cowork and of ChatGPT sets `GEMINI_API_KEY` | 12 |
| What works in a harness with a closed network | 12 |
