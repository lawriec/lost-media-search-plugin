# Lost media search: development

This repo holds the `lost-media-toolkit` plugin and the harness that develops it.
The plugin is in `plugins/lost-media-toolkit/`, and only that folder ships to a user.
All other files are for development.

Set up with `uv run task install`.
`uv run task --list` gives each command.

## Rules

- The section "The standard and your way of work" of `CONTRIBUTING.md` tells what can be a rule of this repo.
  A rule about a way of work goes into the settings of the contributor.
- Read the section "Code" of `CONTRIBUTING.md` before you write code.
- Write all prose in ASD-STE100 Simplified Technical English, Issue 9: docs, skills, comments, commit messages and pull requests.
- Give each branch the name `<type>/<slug>`, where `<type>` is a Conventional Commits type.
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
- Before you open a pull request, get an independent review of the diff from an agent.
  Use a code review skill or command when your harness has one.
  The review compares the change with the rules of this repo, and with the PRD or the issue that the change is for.
  Write the `Review` section: who did the review, each finding, and what you changed for it.
- Work freely on a branch.
  Merge nothing into `main` before the user approves it.
- A large change has a PRD.
  A large change is a new capability or a change of structure, and the maintainer decides a case that is not clear.
  A pull request that adds or changes a `prd.md` in `docs/designs/` waits for the maintainer's approval.
- Create a GitHub issue or a GitHub Discussion only after the user approves it.
  Propose it first, with its title and the reason.
  An issue is work that somebody wants done, and a Discussion is for an idea or a conversation.
  Keep the steps and the subtasks of your work in your own plan.
- Use the words of `GLOSSARY.md` at the repo root, which holds the words of the lost media domain.
  Agree a new word with the user, then add it.
- A plugin change reaches users only through a release: `uv run task release`.

## The plugin

Read `docs/principles.md` before you propose a command, a tool, a key, a rule for the skill or a change of the method.

## Where to read

- `CONTRIBUTING.md`: the standard of this repo, the rules for each contributor, and the procedure for an improvement review of the skill.
- `docs/`: the current knowledge of the system.
  Each file at its root is the one home for one part: what the part is, how it is built and how it behaves now.
  - `docs/principles.md`: the eight principles of the product, which are its opinions on knowledge, evidence, tools, keys and risk.
  - `docs/plugin.md`: the plugin layer, which is the manifests, the icon, the marketplace, the versions, the install, and the facts of each harness.
  - `docs/toolkit.md`: the toolkit `lmt`, which is its commands, its output contract, its start command, and how its tests run.
  - `docs/forms.md`: the one form of each option, each field of a result and each error code of the toolkit, with the helpers for a new command.
  - `docs/doctor.md`: the command `lmt doctor` of the toolkit, which is its checks, their states, and what each check proves.
  - `docs/investigation.md`: the search log, and the commands `lmt init`, `lmt log` and `lmt check-stop` of the toolkit.
  - `docs/search.md`: the command `lmt search` of the toolkit, with its requests to Kagi, its result, its errors and the sets of sites.
  - `docs/archives.md`: the archive commands `lmt archive` and the command `lmt text` of the toolkit, and the facts about the Wayback Machine and Common Crawl.
  - `docs/wiki.md`: the wiki commands `lmt wiki` of the toolkit, and the facts about the API of MediaWiki, Fandom and Wikidata.
  - `docs/community.md`: the command `lmt forum` of the toolkit, with the readers of the community sites and the facts about each site.
  - `docs/torrent.md`: the torrent commands `lmt torrent search`, `lmt torrent info` and `lmt torrent get` of the toolkit.
  - `docs/browser.md`: the command `lmt browser` of the toolkit, with its rules, the download of Chromium, and where Chromium starts.
  - `docs/media.md`: the commands `lmt frame`, `lmt captions`, `lmt find-clip`, `lmt compare` and `lmt game-names` of the toolkit.
  - `docs/sheet.md`: the command `lmt sheet` of the toolkit, with the preview frames of the Internet Archive and the text on a sheet.
  - `docs/model-service.md`: the commands `lmt ask` and `lmt transcribe` of the toolkit, the calls of the model service, and the benchmark.
  - `docs/costs.md`: the money of the paid commands, which is the ledger, the prices, the estimate, the cost limit and the command `lmt cost`.
  - `docs/http.md`: how the toolkit sends an HTTP request, with its time limits, its pacing, its retries, the proxy and the certificates.
  - `docs/recordings.md`: the recorded answers of the real services for the toolkit tests, and the recorder.
  - `docs/processes.md`: how the toolkit starts a process, and the gate that keeps each process call in one module.
  - `docs/skill.md`: the skill `lost-media-search`, which is its files, the routing table, the rules for its text, and its checks.
  - `docs/refused-candidates.md`: the sources, techniques and tools that an improvement review does not propose again, with the reasons.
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
