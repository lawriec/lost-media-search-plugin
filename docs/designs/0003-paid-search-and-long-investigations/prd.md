# 0003: Paid search and long investigations

Status: Accepted

This PRD gives the design of version 3.0.0.
It replaces the local search process of PRD 0002 with a paid search API, and it gives the two web archives one command.
It changes the method so that the agent works alone to a clear end, and it sets the principles of the repo.

It replaces these decisions of PRD 0002: the search with SearXNG, the rule "Spend no money", the one key and the two archive commands.
It also changes the method of PRD 0002, and the review rule and the usual sequence of PRD 0001.
Where this PRD and an earlier PRD disagree, this PRD applies, and the pull request that makes a change updates the earlier PRD.

The research reports, the probes and the design discussion go into `records/` of this folder with the specification.

## Problem

- The local SearXNG process does not fit this product.
  Search engines refuse it, its behaviour changes with a VPN, and the toolkit must start and watch a process on each system.
  On 2026-12-23, 7 of its engines failed in each of 8 test queries.
- The index server of Common Crawl fails often: in a test, 9 of 18 lookups worked, and a lookup took about 87 seconds.
  The command also stops at its limit and does not tell the agent.
- The skill almost never sends the agent to the second archive: it names `lmt wayback` 74 times and `lmt commoncrawl` 4 times.
- The method does not say how far the work goes.
  The agent comes back when the plan has no more steps, and the user must tell it to continue.
- The agent cannot read Reddit, most social media and some large sites, and the skill has no list of these places.
  Then "not found" also covers places that nobody examined.
- The skill holds long scripts and about 120 `curl` lines, and each agent copies them.
- The repo rules mix the standard for a contribution with the way of work of one person.
  The opinions of the repo on tools, keys and risk have no home.

## Goals

- Search works the same on each computer, with no local process, and it obeys the operators of a power user.
- After one approval, the agent works alone until the work is done, and it says what it did not see.
- The user limits the money with one number, and the agent does not plan with that number.
- One archive question asks the two archives.
- A contributor with any tool can obey each rule of the repo.

## Decisions

### The release

- The release is version 3.0.0.
  The names of commands and options can change, and no old name stays.
- The work has five parts: the repo rules first, then search, the archives and the method in any order, and the extras last.

### The principles

`docs/principles.md` holds eight principles, and `AGENTS.md` and `CONTRIBUTING.md` point to it.

1. **Lasting knowledge.**
   The skill holds knowledge of lost media search that stays true with a better model.
   It corrects no weakness of a model or a harness.
   The test for a sentence: is it still true and useful with a better model?
2. **An opinion needs evidence.**
   An opinion on how an agent works needs evidence that agents fail without it: a real investigation or an acceptance run.
   A new tool gets its defaults for an agent that works as a power user, from a test with a record.
3. **What `lmt` is.**
   `lmt` is the one interface of the plugin to outside services.
   A command wraps a service, and its code holds the pace, the limits, the traps, the key and the best settings for lost media.
   The agent does not write its own code against the API of a service.
   When the skill needs a service again and again, `lmt` gets a command.
   The agent writes its own code for a job that is new each time.
   It uses a good command-line tool of other people directly, such as `yt-dlp`, `ffmpeg` and `ia`.
   Code of the skill that is long or has edge cases is a command, and not a script file.
   The plugin has no MCP server.
   `lmt` gives what a harness does not have, and it does not take the place of a tool of the harness.
4. **Tools of other people.**
   Such a tool is official, or a very large community maintains it.
5. **Keys.**
   A key is optional, easy to make, and free or of a small clear cost.
   It adds a function, and nothing breaks without it.
6. **Low friction.**
   One alignment, one approval, and then the agent works alone.
7. **Risk.**
   The user is responsible for what they approve, so the brief says it in plain words.
   No approval changes the hard lines: the agent does not try a captcha, does not sign in, and does not give a false client name.
8. **Blind spots are named.**
   The skill and each report say which places the agent cannot read.

### The rules of the repo

- The repo sets a standard for the result, and not for the way of work.
  A standard is a property of a contribution that a gate or a reviewer can check.
  A rule about a way of work goes into the own settings of a contributor.
  `AGENTS.md` also keeps the limits on what an agent does to the issues, the merges, the releases and the gates.
- A fixed task of the repo, such as a release or an improvement review, has a procedure that can fix its steps.
- The rule for test-driven development leaves the repo, also its sentence in the pull request template.
- Simplified Technical English is one rule for all text and for each contributor.
- Before a pull request, the contributor gets an independent review of the diff from an agent.
  The contributor uses a code review skill or command when the harness has one.
  The review compares the change with the rules of the repo, and with the PRD or the issue that the change is for.
  The `Review` section of the pull request says who did the review, each finding, and what changed for it.
  The rule fixes no tool, no number of agents and no order of steps.
  A contributor with no agent writes "no agent review", and the maintainer starts one.
- The section "A significant change" leaves `AGENTS.md`.
  Two of its rules stay: a large change has a PRD, and a pull request with a `prd.md` waits for the maintainer.
- The improvement review keeps its fixed steps.
  It gets three things: real investigations as its first input, a new check of the oldest entries, and a list of the refused candidates.
- The `legacy` task and each text about the old plugin go.
- The workflow `Systems` runs on Windows and on Linux, and it becomes a required check.
  `Live on Windows` loses its search step, and there is no macOS job.

### Search

- `lmt search` uses the Kagi Search API with the key `KAGI_API_KEY`.
  SearXNG goes completely: the local process, the region proxies, `LMT_PROXY_<REGION>`, `LMT_CONTACT` and the survey task.
- The command is a new design, and a second provider can come behind it later with no change for the agent.
- With no Kagi key, only this command stops: it gives exit code 3 and sends the agent to the web search of the harness.
- The skill sends the agent to `lmt search` when a search needs operators, a region, dates, a set of sites or the full list of addresses.
  The web search of the harness stays in use as one more index.
- The query carries the operators, and the skill teaches the ones that the probe proved.
  The command has options only for things that a query cannot say: the kind, the region, the page and a set of sites.
- The command has all the kinds of the Kagi search: web, images, videos, podcasts, and news, which gave few results in the tests.
- Safe search is always off, because the default of Kagi also hides pages that are not adult pages.
- The command sends no region by default.
  The skill says to search with the title in its original script, and a region is a second search that adds addresses.
- The command has its own sets of sites for lost media, such as the wikis, the forums and the old free hosts.
  It uses no lens of Kagi.
- The output shows the first 20 results, and a file holds all of them.
- A date filter gives a warning, because it removes each page with no known date.
  An empty list names its usual causes, because Kagi gives no reason.
- The toolkit keeps no cache of results, and the tests record answers of Kagi as they record each other service.
- For the engines that go with SearXNG, the skill gets tables: video sites, music sites, image sites, country engines and the small web.
  A row has the address for the tools of the harness, the form of the answer, the trap and a "checked" date.
  The tables are places that the agent can ask, and not a checklist before a dead end.
  The agent selects the indexes that fit the media, and the depth and the stop rule decide how far it goes.

### Money

- A key that the user set is the approval for paid calls with that key, up to the cost limit.
  For a paid archive, a purchase or a subscription, the agent gives the facts, and the user decides.
- Each paid call writes one line to a ledger, which is a JSON Lines file in the investigation folder.
  The line has the time, the command, the service, the requests or tokens, the price and the cost in USD.
  A Gemini call counts at the list price of its tokens.
- Each investigation has one cost limit, with 5 USD as the default.
  The agent sets it with a command after the word of the user, and the brief names it in one line.
- A paid result shows no cost and no total.
  At the limit, each paid command stops, and only that message gives the total, the limit and the cost of the refused call.
- A higher limit is a decision of the user.
  When the user is away, the agent puts the question into `## For the user` and continues with the work that costs nothing.
- The skill gives no prices, no rule to save paid calls and no rule to estimate a cost.
  At the alignment, the agent names a large paid job of the plan, and the toolkit gives its estimate in USD.
  The user then sets the limit for the plan, and not the plan for the limit.
- The report gives the total cost one time, from the ledger.
- The README gives the prices, and it tells the user to set the spending cap in the account of each service.
- `lmt doctor` shows which keys are set and what each one adds.

### The archives

- `lmt archive` takes the place of `lmt wayback` and `lmt commoncrawl`, with `list`, `get`, `summary` and `changes`.
- `list`, `summary` and `changes` ask the two archives, and `--in` selects one.
  Each row names its archive, and the result names each crawl that the command read and did not read.
- Each archive keeps its own options and the extra fields of its rows, and the two services stay two modules.
- For Common Crawl, the command reads the index files with range requests.
  It uses the index server only for the list of crawls, and the toolkit also holds a copy of that list.
- With no period, the Common Crawl part reads one crawl of each year first, and the other crawls when the agent continues the command.
  Above a size limit, the command gives the size and asks for a narrower path.
  After a refusal, it stops and names the crawls that it did not read.
- The filters are a file extension, a word in the path, a period, one capture for each digest, and a language for Common Crawl only.
- `summary` gives the counts of a host, a domain or a path: by path, status, type, year, extension and, for Common Crawl, language.
  It shows the surface of a site with no request to the site, so the toolkit gets no crawler.
- `changes` compares some captures over a period: the links first and the text lines second.
  It says how many captures it left out.
- The command tells when it stopped at a limit, and it can continue from there.

### The method

- An investigation starts with the material of the user, the first questions for a witness, and the scout.
  Then come the alignment, the brief with one approval, the work alone, and the report.
- The scout is a broad first scan that only reads searches, public pages and archives.
  It finds the avenues and the people who search already, and it opens an avenue only far enough to know what the avenue needs.
  It needs no approval: the agent tells the user in one message what the scout does, and that paid calls stop at the cost limit.
- The agent keeps a list of each form of the target in `INVESTIGATION.md`, from the start, and the list grows.
  The forms are each title, wrong spellings, the original script and its romanization, names of characters and makers, a line of dialogue, and a description.
  For each important place, the agent searches with each form and with each kind of search.
- At the alignment, the agent shows the avenues, the work of other people, the blind spots and the needs.
  The user gives the priorities, the depth, the cost limit and the standing approvals.

The depth has three values, and `plan and leads` is the default.

| Depth | The agent does | The work is done when |
| --- | --- | --- |
| `plan only` | The avenues of the approved plan, one time. It records new leads and does not follow them. | The plan has no more steps. |
| `plan and leads` | The plan, then each new lead and each new avenue that the work opens. | No lead or avenue of high or medium priority is open. |
| `all avenues` | The same, then each other avenue of the scout, also the improbable ones, and the directories for more. | No avenue is open, and the directories give no new one. |

- The brief gives the target, the avenues, the depth, the cost limit, the standing approvals and the stop rule in plain words, and no time limit.
  The approval of the brief is the agreement of the user to what the agent does alone.
- After the approval, the agent stops for four reasons only.
  The full target is found and the find passed its checks, or the depth is done.
  Each open step needs the user, or only the user can confirm a probable find of the full target.
  A lead that needs a message or a new approval does not stop the work while the agent can do another step alone.
- The agent puts each step that needs the user into `## For the user`, with all that the user needs for it.
  It continues with the other avenues, also after a find of one part, which is a record.
  An entry gets the mark "possible breakthrough" when there is evidence that a named person or place has the target or new information about it.
  The user sees such an entry first, and the mark is no reason to stop.
- A standing approval is possible for uploads to Gemini and for web downloads up to a total size.
  It is also possible for reading with the sign-in of the user on the sites that the brief names.
  A torrent download gets one with a size limit, and only in clear words of the user after the warning about the IP address.
  A message to a person, a public post and a purchase never get one.
- `INVESTIGATION.md` gets the sections `## Avenues`, with the priority and the state of each avenue, and `## For the user`.
  After each avenue, the agent writes the state to the file, and the brief in the file is the anchor of a long run.
- The plugin has no stop hook, and the skill and the README do not name `/goal`.
- The skill says one sentence about subagents: "You can use subagents in an investigation."
- `sources/blind-spots.md` holds one table: the place, what the agent can read and by which route, what it cannot read, and what the user can do.
  Two of its rows are the full text of a Reddit thread, and reverse image search with the links for the user.
  For each blind spot that matters, the scout writes a step with the exact search words into `## For the user`.
  The report names the blind spots that stay open.
- A page has this order of routes: the tools of the harness, the official API through `lmt`, an archived copy, a browser, and the user.
- With the sign-ins of the user, the agent reads only the sites that the brief names, and the user signs in by hand.
  The question at the alignment gives the risk: the terms of the site forbid automated access, and the site can close the account.
  The agent never tries a captcha or a proof of a person, also when the harness offers to try.
  When the harness or the site refuses, the agent records it and gives the page to the user.
- `SKILL.md` keeps its limits, and there is one skill.
  The sections "The words" and "Classify the media" and the two lenses move to `techniques/intake-and-records.md`.
- The first text of the skill also names the long tail, work for hours, hours of video and the deep search for contacts.
- The acceptance scenarios change with the method, and the build tests one run of some hours in Claude Code and one in Codex.
- `GLOSSARY.md` gets the words scout, avenue, depth, blind spot, cost limit and standing approval, and a new meaning of brief.

### The extras

- `lmt wiki` reads a MediaWiki site through its API: `search`, `page`, and the other reads of the skill, such as the deletion log.
- `lmt torrent search` asks each torrent index and joins the results by info hash, and it needs no optional part.
- `lmt browser` opens one page in a visible Chromium for an app with no browser, and it is an optional part, as the torrent part is.
  It writes the text and the links to a file, and it can save a screenshot of the page for the agent to look at.
  Its code holds the rules: a visible window, the true client name and an empty profile for each run.
  It does not click on a check or sign in, and it is not a way around a refusal of a harness browser.
- The clip finder and the reader of the names in a game file become commands.
- The small corrections from the review of `lmt` are part of this release, such as `lmt doctor --only` and JSON for an option error.

### The README

- A section gives the permission steps of each app for a long run.
  It recommends the mode in which a model checks each action, and it gives no narrow allow list.
  It tells the user not to use the mode that turns off all checks.
  It gives three warnings: keep the session open, stop the sleep of the computer, and expect a high use of the plan.
- One table gives each key, what it adds and what it costs.
- The table of the apps says for each app if its browser has the sign-ins of the user.
- A short list gives the blind spots.
- The VPN stays a choice with no default, and its table loses the line about search engines.
- The text on responsibility says that the user is responsible for what the agent does after their approval.

## Evidence

All tests ran on 2026-12-23.

| Question | Result |
| --- | --- |
| Kagi, the service | 227 searches cost 2.72 USD. Each one got an answer, with a median of 1.8 seconds. |
| Kagi, operators | It obeys the exact phrase, `-word`, `site:`, `-site:`, `intitle:`, `filetype:`, `before:` and `after:`. `inurl:` and `OR` between words are weak. |
| Kagi and Brave, 66 deep pages | Kagi found 59 and Brave 42, and Brave found no page that Kagi missed. For 26 pages in other languages, the count is 23 against 15. |
| Kagi and Brave, the lists | Kagi gives about 30 results for a search, and Brave 20. About 92% of a Brave list is also in the Kagi list. A blind mark of the first 10 results shows no clear difference. |
| Three tools, 8 queries | Kagi found 8 known pages, the search with SearXNG 8, and the built-in search of Claude Code 6. |
| Reddit threads of 2026 | Kagi gave the title, a part of the text and the date for 58 of 58 results. The built-in search gave no Reddit result. |
| Kagi, region | A weak preference, and not a filter. With the title in its original script, 77% to 91% of the results are in that language for Japanese, Korean, Chinese and Russian. For Czech, the share is 44%. |
| Kagi, lenses | The lenses of Kagi gave nothing useful through the API. A list of 15 sites in one call works. |
| Common Crawl | The index files worked in 18 of 18 lookups, in about 6 seconds. The index server worked in 9 of 18, in about 87 seconds. |
| Changed captures | A digest is not sufficient: one page has 3,598 captures and 3,595 different digests. The set of links is the quietest signal. |
| Reverse image search | For 14 images, eyes and a text search solved 6. Google Cloud Vision solved 3, and 2 of them were new. When an agent also compares the similar pictures by eye, the counts are 4 and 3. Vision finds the same shot, and no other picture of the same work. |
| A page that refuses | Of 15 pages, a plain request read 2, a browser with no window 3, and a visible browser 7. The page of the Lost Media Wiki gave a browser check to a plain request, and its API answered. |
| Torrent indexes | For one title, the indexes gave 36 different hashes. BT4G gave 7 and Bitsearch gave 8 that no other index had. |
| A budget that a model sees | The Claude API documentation says that a model paces its work against such a budget and can stop early. |
| Subagents | Codex starts a subagent only when the user or a skill asks. |
| The Windows job | Of 60 runs, 52 passed, 5 were cancelled and 3 failed in tests. One failure was a real defect that Linux did not show. |

## Alternatives that we did not select

- SearXNG for the users with no key.
  It keeps the full cost of SearXNG, and those users have the web search of their harness.
- The MCP server of Kagi.
  Principle 3 gives the reason.
- Kagi Extract as a route to a page.
  It reads single pages, and users report that Reddit refuses it.
- Brave Search, as the search service or as a second service for the text of Reddit threads.
  It costs less and has a free part, but it found fewer deep pages, and a second service is a second module.
- A cache of search results, and a special rule for stored results.
- A budget that the agent sees in each result, and a time limit in the brief.
  Each one becomes a target, and the agent then does less work.
- `/goal` in the README, and a stop hook.
  The first is a feature of a harness that can go away, and the second runs in each session of the user.
- A local copy of the Common Crawl index, in SQLite or Parquet.
  The `cluster.idx` files alone have 16.6 GB for all crawls, and a read of a small part is sufficient.
- A crawler for one site.
  It adds only pages that no archive saw, on small sites where a crawl can do harm.
- A browser with no window, changed headers or a stealth option.
  The first read 3 of 15 pages, and the others are against the hard lines.
- A reverse image command.
  Vision gave 2 new hits by the rule of the benchmark, which asks for 3, and it finds a shot and not a work.
- A second skill for the method.
  It gives the rules for people and money two homes.
- The removal of the Windows job, a narrow allow list as the permission advice, and keys for X and Tumblr.

## Not part of this PRD

- Issue 140, on the acceptance scenarios in CI.
- Issue 123, on keys for Filmot, Discogs, AudioTag and Google Books, which the blind spots table names.
- Issues 160 and 161: the Yandex API for reverse image search, and Brave Search as a second search service.
- Issues 157, 158 and 159: routes to Reddit and social media, a real investigation with the released plugin, and tests in four apps.
- The test of a browser with a sign-in, which is the second step of issue 142.
