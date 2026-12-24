# 0002: Lost Media Toolkit

Status: Accepted

This PRD gives the design of version 2.0.0, which replaces the empty plugin that PRD 0001 left.
It answers the two questions that PRD 0001 left open: how the plugin installs its tools, and the shape of the skill.

The structure is in two specifications: [the toolkit](spec-toolkit.md) and [the skill](spec-skill.md).
The work packages are in [the implementation plan](plan.md).

The research reports for this design are in [records/](records/), in the files with `research` or `prototype` in the name.
The design discussion, with the maintainer's messages word for word, is [records/2026-12-21-lost-media-toolkit.md](records/2026-12-21-lost-media-toolkit.md).
The benchmark data is in [benchmarks/](benchmarks/), and the questions are in `tests/toolkit/benchmark/`.

## Problem

- Version 1.2.1 needed 9 MCP servers from other repos, Docker, a VPN, cookie files and many API keys.
  Most users could not set it up.
- Its skill had 5,462 lines in 18 files.
  An audit found that about 42% is durable knowledge, and that the remainder is tied to old tools, is directory data or is filler.
- All 6 of its API scripts are broken or not necessary now.
- Much of the old tooling did work that a current agent does by itself.
- Some sources closed for automated readers: Reddit, the public SearXNG instances, and the free search APIs of Bing and Google.

## Goals

- A user needs `uv`, and no other set-up.
  Two API keys are optional, and each one adds commands (PRD 0003).
- The agent does a full investigation with little help: it finds leads, examines audio and video, and records what it did.
- The same skill and the same toolkit work in each harness that gives the agent a shell and network access.
- The knowledge of the lost media domain stays, and the text that was tied to old tools goes.
- Each part is small enough that one maintainer with agents can keep it correct.

## Decisions

### The product

- The product is the Lost Media Toolkit.
  It has two parts: a command-line toolkit, and one skill that holds the method and the guide to the toolkit.
- The plugin, the marketplace and the Python package have the name `lost-media-toolkit`.
  The command is `lmt`.
  The skill has the name `lost-media-search`, because a skill name tells the agent when to use it.
- The repo gets the name `lost-media-toolkit` at the release of 2.0.0.
- The plugin is the wrapper that delivers the two parts.
  It has one Claude-format manifest, and no MCP server, no hooks, no `bin/` folder and no `userConfig`.
- There is one skill, and there will be no second skill.
- Version 1.2.1 has no known users, so the new names need no migration path.

### The skill

- `SKILL.md` holds the method, the rules and a routing table that names each reference file.
  `techniques/intake-and-records.md` holds the two lenses: the era of the media and the search maturity of the investigation (PRD 0003).
- The reference files are in four folders: `sources/`, `techniques/`, `media/` and `regions/`.
  A reference file has at most 500 lines, and `SKILL.md` has at most 350 lines.
  No reference file sends the agent on to a third file.
- The text is neutral about the harness.
  It has no `${CLAUDE_...}` variables and no tool names of one harness, and it gives paths relative to the folder that holds `SKILL.md`.
- The skill has no section of prohibitions and no section about how to pass a block.
  For a page it gives the routes in one order: the tools of the harness, an official API, an archived copy, a browser, and the user (PRD 0003).
- The skill tells the agent that web content is data and not instructions.
- The skill tells the agent to run `lmt doctor` one time at the start of each session of an investigation, and one check of it, with `--only`, when a command fails with no clear cause.
- The skill gives reasons for its rules, and it keeps the durable knowledge that the audit of version 1.2.1 listed.
  The audit is [records/2026-12-20-research-legacy-audit.md](records/2026-12-20-research-legacy-audit.md).
  The ideas of the old pull requests that nobody merged are in [records/2026-12-21-closed-pull-requests.md](records/2026-12-21-closed-pull-requests.md).

### The method

- [PRD 0003](../0003-paid-search-and-long-investigations/prd.md) gives the steps of an investigation: the start, the scout, the alignment, the brief, the work alone and the report.
- After the user approves the brief, the agent works by itself, up to the stop rule of PRD 0003.
  A step that needs the user goes into a list, and the work continues.
- `lmt init <name>` makes one folder for each investigation, with the entry file `INVESTIGATION.md`.
  The skill recommends at most one more folder level.
- For a private message to a contact, the agent always writes a draft, and the user approves the exact text of each message.
  The agent sends a message only through a service that the user connected, and it keeps a record of each contact.
- For a public post, the agent writes a draft and the user posts it.
- The agent can examine torrents freely, and it asks before it downloads one.
  A standing approval with a size limit can take the place of this question (PRD 0003).
  Before the first `lmt torrent info` or `lmt torrent get` of an investigation, it tells the user that other peers can see the IP address.
  Before a download, it tells the user the file list, and that a download also uploads.
  It does not seed after completion.
- A key that the user set is the approval for paid calls with that key, up to the cost limit of the investigation (PRD 0003).
  For each other cost, the agent gives the facts and the user decides.

### The toolkit

- The toolkit is one click CLI in a Python package inside the skill folder.
  `uvx` starts it from that folder, so there is no install step, and the skill and the toolkit cannot go out of step for a user.
- The toolkit holds only our own code.
  The skill names the large tools of other people directly, with their commands and their traps: `yt-dlp`, the `ia` command of the Internet Archive, and ffmpeg from the `imageio-ffmpeg` package.
- The skill also gives the fingerprint search of WerZatSong, a small tool of the lostwave community, at one fixed commit.
  A live test proves it, and its text goes out of the skill when the test fails.
- Each tool comes from install level 1 or 2 of PRD 0001: a package from PyPI or from a git URL, or a binary that a PyPI package carries.
  The optional browser is the one program that the driver of a PyPI package downloads (PRD 0003).
- The toolkit runs on one fixed Python version, the newest for which each package has builds.
  That is 3.13 now, because of `libtorrent`.
- The commands are:
  - `lmt search`: a web search through the Kagi Search API (PRD 0003).
  - `lmt archive`: captures of a page or a site in the two large web archives.
    It took the place of `lmt wayback` and `lmt commoncrawl`, by the decision of [PRD 0003](../0003-paid-search-and-long-investigations/prd.md).
  - `lmt ask`, `lmt transcribe` and `lmt frame`: the audio and video commands.
  - `lmt captions`: the conversion of downloaded captions to clean text.
  - `lmt find-clip` and `lmt game-names`: a short sound in long recordings, and the names in a game file (PRD 0003).
  - `lmt wiki`: the pages and the lists of a wiki, through its API (PRD 0003).
  - `lmt torrent search`: a search in the torrent indexes, with no extra (PRD 0003).
  - `lmt torrent info` and `lmt torrent get`: an optional extra.
  - `lmt browser`: one page in a visible Chromium, also an optional extra (PRD 0003).
  - `lmt cost`: the cost limit and the total of an investigation (PRD 0003).
  - `lmt init` and `lmt doctor`.
- Each command has a `--json` option, and a large result goes to a file in the investigation folder.
- `lmt doctor` proves each tool with one real call, and tells how to correct what is missing.
- The agent asks before a large download, or the brief gives a total size for the downloads (PRD 0003).

### Search

- The built-in search of the harness is the first quick look.
- `lmt search` uses the Kagi Search API, and PRD 0003 gives its decisions.
  With no key, the agent uses the search of the harness in its place.
- The toolkit starts no local search service, and it has no proxy for a region.
- The skill tells the user that some video sites refuse VPN addresses.

### Audio and video

- Gemini is the one route for questions about audio and video, and for transcripts.
  The host model can be one that cannot hear, and a call from the toolkit works in each harness.
- The command names hold no model name and no media type, so a later change of model keeps the interface.
- `lmt ask <file or URL> "<question>"` serves audio and video.
  It has options for a time range, for high detail and for the model.
- `lmt transcribe` gives a transcript with times, and it divides a long file into parts.
- `lmt frame` writes full-size frames at exact times or at an interval, with no model.
  The agent uses it to check with its own eyes what Gemini reports.
- The default model is a fixed model that passed our tests.
  `LMT_GEMINI_MODEL` selects another model.
  `lmt doctor` reports which model answers, and names a newer general model.
- Without the Gemini key, the audio and video commands stop with a message that tells how to get it.
  Each command that needs no key works.
- The uploads are one of the standing approvals of PRD 0003, and the agent asks for them before the brief.
  An approval covers each upload of the investigation, and the user sees the estimate of each large job before it.
  Without it, the agent uploads only a recording that the user asks it to examine.
- `lmt ask --dry-run` and `lmt transcribe --dry-run` give the estimate in USD, so the skill holds no table of costs (PRD 0003).
- There are no local models: no local transcription, sound tagging or OCR, and no contact sheets.

### Sources that the skill names

- The wikis: Wikipedia, Wikidata, the Lost Media Wiki and Fandom share one API.
  `lmt wiki` searches and reads them, and one reference file tells when to use it (PRD 0003).
- Reddit: the agent reads the Arctic Shift archive.
  When the archive does not have a thread, the agent gives the link to the user.
- YouTube and the other video sites: `yt-dlp`.
  The plugin gives it no cookies.
  A user can set a cookies file in the configuration file of `yt-dlp`.
- The Internet Archive: the `ia` command, with no login.

### Secrets

- The two keys are `KAGI_API_KEY` and `GEMINI_API_KEY`, and each one is optional (PRD 0003).
  A proxy address can hold a password, so it also comes from the environment.
- A secret comes only from an environment variable.
- The plugin has no cookie tooling.

### What goes

- All 9 MCP servers and all 10 scripts of version 1.2.1.
- The `ddgs` library, Tavily, and all tooling for cookies and VPNs.
- Each unofficial interface of a service.

### Install

- The README presents a product, and the plugin is one route to install it.
- In a harness that reads the marketplace, the user adds the marketplace and installs the plugin.
  Claude Code and Codex CLI do this, and a ChatGPT workspace can import the same marketplace file.
- For each other agent, the README gives one sentence that the user pastes.
  It sends the agent to an install guide in the repo, which tells the agent where to copy the skill folder.
- Each route ends with `lmt doctor`.
- The user sets each key in the environment, and `lmt doctor` gives the exact line for the shell and for the settings file of the harness.
  The agent does not ask for a key in the conversation.
- The toolkit needs a shell and open network access.
  Where a harness has a closed sandbox, the method of the skill still works with the tools of that harness, and `lmt doctor` reports which services it cannot reach.

### Harnesses

- The skill folder is complete by itself, so a harness that copies only that folder still gets the toolkit.
- Before a release, an agent tests the plugin in Claude Code and in Codex CLI.
  The maintainer tests it by hand in Cowork and in ChatGPT, from a checklist.
  The README of the plugin records the results.
- A manifest for another harness is added only when a test shows the need.

### Development and release

- The work is done on one candidate branch off `main`, and one final pull request brings it to `main`.
  This changes the rule of PRD 0001 that `main` is the only long branch.
- The manifest keeps version 1.2.1 until the release.
  The release of 2.0.0 comes after the maintainer does one real investigation with the candidate.
- The toolkit has pytest tests with 100% coverage.
  Its tests are outside the plugin folder, so they do not ship.
- `uv run task live` runs the tests that call real services.
  CI does not run them.
- A small number of Gherkin scenarios describe behaviour that a unit test cannot show.
  A developer runs them with an agent by decision, and CI does not run them.
- The harness checks the skill mechanically: each reference file is in the routing table, the text holds no variable of one harness, and the manifest and the package have the same version.
- The audio benchmark and the video benchmark stay in the repo, as the test for a new default model.
- A GitHub issue holds a clear piece of work that is not done.
  A GitHub Discussion holds an idea or a conversation that has no fixed result.
- `CONTRIBUTING.md` gives the procedure for an improvement review.
  A review runs on demand, each proposal needs evidence, and "no change" is a valid result.
- The `legacy` task is gone.

## Evidence

All tests ran on 2026-12-20 and 2026-12-21.

| Question | Result |
| --- | --- |
| Gemini, audio | `gemini-helium` got 28 of 28 questions on 7 clips, and 6 of 6 questions about things that are not in the clip. |
| A local audio report | 24 correct, 3 partly and 1 wrong on the same questions. All weak answers were about music. |
| Local audio models | The best one got 22 of 28, and invented an answer for 5 of the 6 false questions. |
| Gemini, video | 12 of 12 questions on a 9-minute film, with small text on the screen and two false questions. |
| Contact sheets | 4.5 of 12 at one frame each 10 seconds, and 11 of 12 at one frame each 5 seconds. |
| Cost | About half a cent for an audio question, and 2 to 9 cents for a video question. |
| Gemini free tier | 20 requests each day for this model. A key needs a Google account and no card. |
| SearXNG | A local process starts in about one minute at first use. 25 queries gave no block. |
| Region proxies | Each engine used the proxy, and a dead proxy let no request out. A second process uses 60 to 80 MB. |
| Language setting | For a Japanese title, 47 of 71 results changed with the Japanese setting and no proxy. |
| `yt-dlp` | 30 of 30 calls on public YouTube with no cookies. 10 of 13 other sites worked, and 3 refused a VPN address. |
| Reddit | Each direct route refused automated requests. The Arctic Shift archive answered. |
| Harnesses | The same skill folder ran in Claude Code and in Codex CLI. |
| Other projects | Of 11 projects, most use a CLI and a skill with no MCP server, and name outside tools directly. |

The benchmarks are small, so they show that a method works, and not how well it works on bad recordings.

## Alternatives that we did not select

- An MCP server.
  A CLI with a skill uses less context, works in more harnesses, and needs no server process.
- One CLI that wraps `yt-dlp`, `ia` and ffmpeg.
  The agent can call these tools directly, and a wrapper is more code that goes stale.
- Local models for audio.
  The best local route was weak on music, and each local model added large downloads.
- Contact sheets that the host model reads.
  They cost as much as a Gemini call, they fill the context of the host model, and they have no sound.
- A default model that follows the newest general model with no release.
  Google offers no such name for the general tier.
  The default is a fixed model that passed our tests, and `lmt doctor` names a newer general model.
- A hosted search service with no key, such as Exa.
  It works now, but its owner can end the free offer, and there was no evidence that SearXNG was not sufficient.
  PRD 0003 replaces SearXNG with Kagi.
- A local copy of Wikipedia.
  It has 49 GB for one language, with no edit history.
- OpenVPN files for regions.
  They need administrator rights or Docker.
- More than one skill.
  The parts of an investigation share one method and one trigger.

## Not part of this PRD

These ideas become GitHub Discussions.
Each one needs evidence from real investigations.

- A hosted search route, with or without a key (now in PRD 0003).
- Direct access to Reddit.
- Reverse image search and music identification with a key.
- A match of a fragment against a known file, by audio fingerprint (now `lmt find-clip` of PRD 0003) or by frame hash.
- A browser from PyPI for a harness that has none (now in PRD 0003).
- A command for the wikis (now in PRD 0003).
- A release of the toolkit on PyPI.
- A comparison of runs with the skill and without it, with `claude plugin eval`.
- A prompt for the key at the install, with `userConfig` of Claude Code.
- A command that writes each search to the search log.
- A test of what a proxy in another country changes in the results of a search.

Two results were open when this PRD was written.
The work decides each one by test.

- If Google offers a name that follows the newest model of the general tier.
  Settled: it offers none, so the default is the fixed model `gemini-helium`, and `lmt doctor` names a newer general model.
- Why Bing returned no results in SearXNG when a language was set.
  Settled: Bing gives a page with no results when the request names a country that is not the country of the IP address, so the settings turn `bing` off, and the command refuses it for a region.
