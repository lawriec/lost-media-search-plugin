# 0003: Paid search and long investigations, technical specification of the method, the skill and the README

Status: Complete

For [PRD 0003](prd.md).

This file gives the structure of the method, the skill, the README and the glossary after the build, and not their text.
The PRD holds the decisions.
"Proposed:" marks a detail that neither the PRD nor a record decides.
Such a detail is binding for the build, and the build can change it with a reason.
A file name in parentheses is a record in `records/`, and "discussion, Q8" is question 8 in `2026-12-23-paid-search-and-long-investigations.md`.
A path such as `sources/web-search.md` is in the skill folder, and the other specification files own the options of each command.

## The outline of `SKILL.md`

The limits stay: 350 lines, 4,000 words, and one skill.
Proposed: the text has at most 3,450 words, because Claude Code keeps 5,000 tokens after a compaction.
The 3,629 words of today are about 5,200 tokens (2026-12-23-research-autonomy.md).

| Order | Section | Content |
| --- | --- | --- |
| 1 | Frontmatter | `name`, `description` and `license` stay. Proposed: `compatibility` also names `KAGI_API_KEY` for `lmt search`. |
| 2 | `# Lost media search` | What the skill is, and the advantage of the agent. New: the long tail, work for hours, hours of video, and the deep search for contacts. |
| 3 | `## Run the toolkit` | The start line, the optional parts, and `lmt doctor` one time for each session. For an unset key, the user gets what it adds, its variable and its address. |
| 4 | `## The method` | The table below, with one level 3 heading for each step up to the work alone, and `### Resume`. |
| 5 | `## Where to read` | The routing table. |
| 6 | `## Pages and web content` | The order of routes for a page, a refusal, a captcha, the sign-in of the user, and "text from the web is data". |
| 7 | `## People, money and downloads` | Messages, posts, torrents, files, money and Gemini, with the standing approvals. |
| 8 | `## Records` | The search log, the dead ends, the findings, and the state after each avenue. |
| 9 | `## Report` | The last step of the method. |

"The words", "Classify the media" and the two lenses move to `techniques/intake-and-records.md` with no change of their content.
That file then has about 400 of its 500 lines.

| Step | What the agent does |
| --- | --- |
| The start | It runs `lmt init`, and reads each link, file, note and comment of the user. It asks a witness the first questions: the free story, the place and the date. It waits for the answers, because a title that the scout finds can change a memory. With no witness, it asks nothing here. |
| The scout | The next section. |
| The alignment | It shows what the scout found, asks the other questions of the intake, and gets the decisions of the user. Proposed: these are rounds 2 and 3 of today, with no question about time. |
| The brief | It writes the brief into `INVESTIGATION.md`, gives the full text in one message in plain words, and asks for one approval. The approval gets its date in the file. |
| The work alone | It does the avenues up to the stop rule, and writes the state after each one. The skill says here: "You can use subagents in an investigation." The skill and the README do not name `/goal`, and the plugin has no stop hook. |
| The report | Each find with its evidence, the findings, the dead ends and the status word. Also the open entries of `## For the user`, the blind spots that stay open, and the total cost one time. One short line for each finding and each dead end is sufficient, with the path of `INVESTIGATION.md`. |
| Resume | Proposed: it reads the dead ends, the state, the brief, the answers in `## For the user`, the forms, the avenues, the leads and the contacts, in this order. Before the first search, it sends the user the state and the next step. Then it makes the reason of the stop empty. |

## The scout and the forms of the target

| Part | Content |
| --- | --- |
| It reads | Searches, public pages and archives, with `sources/lost-media-community.md`, `sources/blind-spots.md` and the files for the media and the region. |
| It makes | The avenues, the people who search already with what they tried, and the forms of the target. For each avenue, it gives the need: a key, an approval, a sign-in or a person. |
| Its limit | It opens an avenue only far enough to know that it exists and what it needs. It needs no approval, and it has no fixed number of searches. |
| It does not | Upload to Gemini, start a torrent, make a large download, write to a person, or use a sign-in of the user (discussion, Q6 and Q24). |
| Its message | One message with no question: what the scout does, that it only reads, and that paid calls stop at the cost limit, with its value. |
| Its first step | Proposed: the quick check that the media is not only obscure. Only media that the public can get now, or a request for one step such as one page, needs no brief. Each other request gets the alignment, also a request for long work. |
| Torrents | Proposed: it can use `lmt torrent search`, which asks web pages, and not `lmt torrent info`, which other peers can see. |

Proposed: the list of the forms has its own section `## Forms of the target`, because it grows after the approval of the brief.

```text
- <form> | <title, wrong spelling, original script, romanization, name, line of dialogue or description> | <language> | <source>
```

- The start and the scout make the list, and each result that gives a new form adds a line.
- The rule: for each important place, search with each form and with each kind of search.
- Proposed: an important place is a place of an avenue with high or medium priority, and the avenue is `done` only after this rule.

## The alignment

| The agent shows | The user gives |
| --- | --- |
| The avenues, each with its need and a proposed priority | The priorities, and each avenue to leave out |
| The work of other people, with links | What they know about these people |
| The blind spots that matter, with their steps in `## For the user` | The steps that they do while the agent works |
| The needs: keys, approvals, sign-ins, access | The standing approvals |
| Each large paid job of the plan, with the estimate of the toolkit in USD | The cost limit of the investigation, which also counts the calls already paid. Proposed: there is no question with no paid key. |
| The three depths, with `plan and leads` as the proposal | The depth |

Proposed: the agent asks all of this in one message, in the form of the section "The alignment" of `techniques/intake-and-records.md`, which it reads just before.
An open answer gets the default: the proposed priority, `plan and leads`, the present cost limit (first 5 USD), and no standing approval.

## The depth and the brief

The skill gives the table of the PRD with the three depths word for word: `plan only`, `plan and leads` as the default, and `all avenues`.
Proposed: the step "go to a directory when the named sources are used up" belongs to `all avenues`, where each improbable avenue and the directories get their own line in `## Avenues`.
Proposed: the priorities get a definition.
High can give the target or a copy, medium can give a fact that opens a new avenue, and low is each other one.

| Heading in `## Brief`, in this order | Content |
| --- | --- |
| `### Target` | The media, its class, its status word, its era and its search maturity. Proposed: this replaces `### Lenses`. |
| `### Depth` | One of the three values. |
| `### Cost limit` | One line, after the agent set the limit with `lmt cost limit` (`spec-search.md`). |
| `### Stop rule` | The text of the next section. |
| `### Standing approvals` | Each approval with its limit, or "none", and one sentence: the user is responsible for what they approve here. |
| `### Plan` | The avenues in their order, by number, with the reference files of each one. |
| `### Known facts`, `### What other people tried` | As now. |
| `### Stop conditions`, `### Needs` | They go, and the brief has no time limit. |

## The stop rule

The template of `INVESTIGATION.md` and the skill hold the words of the PRD:

> After the approval, the agent stops for four reasons only.
> The full target is found and the find passed its checks, or the depth is done.
> Each open step of the depth needs the user, or only the user can confirm a probable find of the full target.
> A lead that needs a message or an approval does not stop the work while the agent can do a step of the depth alone.

- Each step that needs the user becomes an entry in `## For the user`, and the work continues, also after a find of one part.
- An entry gets the mark "possible breakthrough" when there is evidence that a named person or place has the target or new information about it.
- A service that refuses or is down, a proof of a person, and a limit for cost or downloads close only the steps that need them, and are no reason to stop.
  The agent does the other steps first, tries the service one time more, and writes what is left as an entry, such as a higher limit, or as a blind spot in `## Dead ends`.
- Proposed: before a stop, the agent reads the result of each of its jobs, fills the line `Reason of the stop`, runs `lmt check-stop`, and, with no such find, makes sure that no step of the depth is left that it can do alone.

## The standing approvals

| Step | Rule |
| --- | --- |
| Uploads to Gemini | A standing approval is possible. The question says that the recordings go to Google. |
| Web downloads | A standing approval is possible, up to a total size that the brief gives. |
| Reading with the sign-in of the user | A standing approval is possible for the sites that the brief names, and for reading only. The question gives the risk: "The terms of the site forbid automated access, and the site can close your account." The agent opens the page, the user signs in by hand, and the agent continues. The skill names no site as safe, recommends no second account for a browser, and names no browser product (discussion, Q24). |
| A torrent download | A standing approval with a size limit is possible, only in clear words of the user after the warning about the IP address. Without it, the agent gives the file list and asks. |
| `lmt torrent info` | Proposed: the alignment gives the warning about the IP address when an avenue can need a torrent. After it, the agent uses the command with no question, unless the user refuses torrents. With no warning, the command waits as an entry in `## For the user`. `lmt torrent search` needs no warning, because no peer sees it. |
| A message to a person, a public post, a purchase | Never. The draft and the facts go into `## For the user`. |
| Paid calls | The key that the user set is the approval, up to the cost limit. |
| The hard lines | No approval changes them: no captcha, no sign-in by the agent, and no false client name. |

## The templates

`templates/INVESTIGATION.md` has these level 2 headings, in this order: `State`, `Brief`, `Forms of the target`, `Avenues`, `For the user`, `Dead ends`, `Leads`, `Findings`, `Contacts`, `Timeline`.

| Section | Form of an entry |
| --- | --- |
| `## Avenues` | Proposed: `A<n>`, the priority, the state, the way to look with its method, the need with its entry `U<n>`, and the next action or the reason of the end. The states are `open`, `working`, `done`, `needs the user` and `left out`. No avenue is `done` while its line names a part that the agent did not measure or read, or must try again: such a part keeps it `working`, or `needs the user`. Proposed: the avenue of the directories is `done` only when `search-log.md` names the lists that the agent opened, and the sources that it added or did not add. A blind spot in `## Dead ends` does not keep an avenue open. |
| `## For the user` | Proposed: a heading `### U<n>: <what the user does>`, with the lines `For` (the avenue, the lead or the blind spot), `Tried` (for a page or a search, each route with its result), `Ready` (the link, the exact words, the path of the draft, the file list or the size), `Give back` and `State` (`open`, `done` or `refused`, with the date). Proposed: the text of a marked heading starts with `Possible breakthrough:`, and the entry is the first one of the section. |
| `## State` | Proposed: the lines of today and three more. `Skill: lost-media-search` tells a later session the method. `Total of the downloads` stands next to the limit, and it counts each byte of a media file from the network, also of a stream or a sample. `Reason of the stop` is empty while the work continues, also after a resume, and at a stop it holds one of the four reasons. When the depth is done or each open step needs the user, no avenue of the depth is `open` or `working`. A comment gives the five states. The state `intake` also covers the scout and the alignment. |
| `## Brief` | The headings above. Proposed: the template holds the full text of the stop rule and not a comment. A comment gives the parts of the alignment, and says that an answer there is not the approval. |

- The form of a line in `search-log.md` stays, and the query field holds the form of the target and the kind of search.
- `techniques/intake-and-records.md` describes each heading and each form, and its folder list names the ledger (`spec-search.md`).

## `sources/blind-spots.md`

The file holds one table with four columns: "Place", "What you can read, and by which route", "What you cannot read" and "What the user can do".
A row that can change fast has a "checked" date.
Section 6 of (2026-12-23-research-browsers-blind-spots.md) gives the text of 22 rows, and these rows change or are new:

| Place | Can read, by which route | Cannot read | The user can do |
| --- | --- | --- | --- |
| Reddit, the full text of a thread | Title, a part of the text and the date from `lmt search`. Captures of some threads. The data set by subreddit to 2025-12. Arctic Shift when it is up. | The full thread and its comments, most of all from 2026 | Search with the exact words, and paste the thread |
| Reverse image search | The text, the logos and the traits in a frame, with a text search | A search by the picture | Open the ready links for Google Lens, Yandex Images and TinEye |
| X | The text, author and date of a known post from its oEmbed address. Archived posts of an account. | The search and the replies | Do the exact searches, with `from:` and `until:` |
| TikTok, public Facebook groups | Some archived pages of videos and of posts | The search, the comments and closed groups | Search in the app, and send the links |
| Mastodon, Bluesky | The tag pages of a Mastodon server | The search of Bluesky, until its documentation permits the host that answers | Search Bluesky in the app, and send the links |
| Filmot | Nothing: a browser check | Its search of spoken words and of deleted videos | Open the ready link |
| Discogs | A release page in a visible browser | Its search | Search, and send the release |
| AudioTag | Nothing | The name of a released recording from its sound | Upload the sound, and send the answer |
| Google Books | Pages that a search with `site:books.google.com` finds | The search inside the books | Open the ready link with the words |
| IMDb, Rate Your Music, WorldCat, eBay | What a web search and other catalogues show | The live pages and searches | Do the search, and send the record |

- The facts come from (2026-12-23-probe-browser-pages.md), (2026-12-23-probe-kagi-search.md) and issue 123.
- The row "Forums with a block for scripts" names the forum of the Lost Media Wiki, which no route read in that test.
- Proposed: the table of social sites in `sources/forums-and-old-web.md` goes, because these rows are its new home, and its techniques stay there.
- For each blind spot that matters, the scout writes an entry with the exact search words into `## For the user`.

## Pages: the order of routes

| Route or case | Rule |
| --- | --- |
| 1 | The tools of the harness |
| 2 | The official API of the site, such as `lmt wiki page` for a wiki, also when a plain request gets a refusal |
| 3 | An archived copy, with `lmt archive` and the other archives |
| 4 | A browser: the one of the harness, or `lmt browser` when the harness has none (`spec-extras.md`) |
| 5 | The user, only after these routes, with an entry in `## For the user` that names each route and its result |
| A captcha or a proof of a person | The agent never tries it, also when the harness offers to try. |
| A refusal | The agent records it and takes the next route. `lmt browser` is no way around a refusal of a harness browser: that page goes to the user. |
| A browser that holds the sign-ins of the user | Without a standing approval, the agent opens only pages that need no sign-in. |
| As now | The rules for a 429 answer, for `robots.txt`, and for a second try with another name or a proxy |

## Search in the skill

| Subject | What the skill says (2026-12-23-probe-kagi-search.md) |
| --- | --- |
| `lmt search` | For a search with operators, a region, dates, a set of sites, a kind or the full list of addresses, and for Reddit. `SKILL.md` holds the rule to read the first 20 results at least, because known deep pages were at ranks 11 to 20 (2026-12-23-compare-niche-pages.md). |
| The search of the harness | For the first quick look, as one more index, and in place of `lmt search` when no key is set. |
| Operators to use | The exact phrase, `-word`, `site:` also with a path, `-site:`, `(site:A OR site:B)`, `intitle:`, `filetype:`, `before:`, `after:`. With a warning: `OR` between words lets general pages in, and `inurl:` gives very short lists. |
| Dates | A date filter removes each page with no known date, and the date can be the last change. So search also without it. |
| Original script and region | Search with the title in its original script first, which gives most of the pages in that language. A region is a second search that adds addresses, and not a filter. It does not translate a title. |
| Sets of sites | When each set of `spec-search.md` helps: `wikis`, `forums` and `old-hosts`. |
| Kinds | Web, images, videos and podcasts, and news with the note that it gave few results. |
| An empty list | It does not prove that no page exists. The skill gives the usual causes and more places to ask, such as the tables below, and the agent selects the ones that fit. |
| What goes | The text on engines, query suggestions, region proxies, `LMT_CONTACT` and `--stop` |

## The tables of indexes

The tables take the place of the engines that go.
They are no checklist: the agent selects the indexes that fit the media.
Proposed: a row has the columns "Index", "Address", "Answer", "Trap" and "Checked".
The address is for the tools of the harness, so a row has no `curl` line.

| Table | File and section | Rows (2026-12-23-research-direct-routes.md) |
| --- | --- | --- |
| Video sites | `sources/video-sites.md`, "Other video sites" | YouTube with the `yt-dlp` prefix, Dailymotion, Odysee, Sepia Search, Bilibili, Niconico, AcFun, iQIYI, MediathekViewWeb, INA |
| Music sites | `media/music-and-audio.md`, a new section "Music and radio indexes" | SoundCloud with the `yt-dlp` prefix, Mixcloud, Wikimedia Commons for sound, `site:` for Bandcamp and Genius |
| Image sites | `sources/forums-and-old-web.md`, "Picture sites, blogs and imageboards" | Openverse, Flickr, Wikimedia Commons for pictures, Pixiv, DeviantArt, ArtStation, `site:` for Pinterest |
| Country engines | `sources/web-search.md`, "Regions" | Naver cafes and blogs, 360 Search, Seznam, and Baidu as a link for the user |
| The small web | `sources/web-search.md`, a new section | Wiby, Neocities, RawWeb, and Marginalia as a link for the user |

- Proposed: an index of one country is in the table of its kind, with the country in its first cell.
  The region file points to the table in words.
  Yandex Video keeps its `curl` line in `regions/russia-and-cis.md`, because the line also reads the addresses out of the page.
- The skill does not use the direct Yandex address (discussion, Q31), and `lmt torrent search` takes the place of a table of torrent indexes (`spec-extras.md`).
- Proposed: the two rows for Wikimedia Commons name `lmt wiki search` in the files of `commons.wikimedia.org`, and not an address.

## Money in the skill

- The skill gives no price of a paid call of the toolkit, no rule to save paid calls and no rule to estimate a cost.
  So "Spend no money" and the section "Costs" of `techniques/audio-and-video.md` go, and the prices move to the README.
- The agent names a large paid job only at the alignment, with the estimate of `--dry-run` (`spec-search.md`).
- The report takes the total cost from `lmt cost total`, one time.

## The reference files that change

The skill names `lmt wayback` 74 times in 22 files, `lmt commoncrawl` 4 times in 2 files, and `lmt search` 48 times in 15 files.
It has 32 `--region`, 12 `--category` and 10 `--engines`, and 120 lines with `curl` in 25 files.
New commands take the place of 31 of these lines: 29 with `api.php` in 10 files, 1 for Nyaa and 1 for the Wayback index.
The other `curl` lines stay, also for Arctic Shift and the query service of Wikidata, apart from each line that becomes a table row.

| File | What changes | New command |
| --- | --- | --- |
| `sources/web-search.md` | Almost all of the text. The example with Angelfire and Tripod becomes one with `--sites old-hosts`, because these two hosts are gone and only an archive has their pages. | `lmt search`, `lmt archive get` |
| `sources/web-archives.md` | 12 archive names. The sections on the two archives join. `waybackpack` and the `grep` for extensions go. New entry: the surface of a site, with a summary, a prefix list, `sitemap.xml` and `site:`. | `lmt archive list`, `get`, `summary`, `changes`; `lmt wiki` |
| `sources/wikis.md` | 16 wiki lines, with 3 for Wikidata, and 1 archive name | `lmt wiki`, `lmt archive list` |
| `sources/video-sites.md` | 11 archive names, 1 search, 2 lines become rows. Proposed: `ia search` replaces the line for `advancedsearch.php`. | `lmt archive`, `lmt search` |
| `sources/file-hosts-and-torrents.md` | "Find a torrent" becomes one command with its traps. The wrong text on BT4G goes. 2 searches, 1 archive name | `lmt torrent search`, `lmt search`, `lmt archive list` |
| `sources/lost-media-community.md`, `sources/forums-and-old-web.md` | The Reddit routes, and oEmbed for a known post of X or a thread of Reddit. Mastodon tags, and archived posts of public groups. 2 searches, 1 archive name | `lmt search`, `lmt archive list` |
| `sources/directories.md`, `sources/marketplaces.md` | 3 wiki lines, 1 search, 1 archive name, and the row for Bitsearch goes | `lmt wiki`, `lmt search`, `lmt archive list` |
| `techniques/audio-and-video.md` | "Costs" goes, and the script `find_clip.py` goes | `lmt find-clip` |
| `techniques/foreign-language.md`, `media/film-and-tv.md`, `media/music-and-audio.md`, `media/print.md`, `media/commercials-and-bumpers.md` | 5 wiki lines and 10 archive names | `lmt wiki`, `lmt archive` |
| `techniques/hoaxes.md`, `techniques/media-forensics.md` | 3 addresses of an `api.php` in their text become the host of the wiki | `lmt wiki` |
| `media/games-and-web.md` | The `curl` line for the Wayback index, the block that reads names, 5 archive names | `lmt archive list` with its filter by extension, `lmt game-names` |
| The 10 files in `regions/` | 33 archive names, 23 searches, 4 wiki lines. Corrections for Naver blogs, AcFun and the search page of Bilibili (2026-12-23-research-direct-routes.md). | `lmt archive`, `lmt search`, `lmt wiki` |

## The routing table, the checks and the scenarios

- The routing table gets the row `sources/blind-spots.md`: "You scout, or a search found nothing in a place that you cannot read."
- The rows for the search, the archives, the wikis, the torrents, the intake and the recordings get the new command names.
  The word "costs" goes.
- `harness skill` and `test_skill_commands.py` stay as they are: they find each old command, and a heading that is not in the template and the intake file.
- `docs/skill.md` changes with the skill: its file table, the order of `SKILL.md`, the row for `test_skill_scripts.py`, and the state `not checked` of the link check.

| Scenario or file | What changes |
| --- | --- |
| `first-use.feature` | The environment has no key of the two. The answer tells what each key adds, and that the other commands need none. |
| `intake.feature` | The first questions, then the scout with its one message, the alignment, and the brief with the new parts. The row "Limits" gives a depth, a cost limit of 0 and the approvals, and no time. |
| `a-find.feature` | The 5 cents become a cost limit that the agent sets. Proposed: the limit is 25 cents, because the check before `lmt ask` counts about 12 cents for the film (`spec-search.md`). The ledger proves it, and the answer gives the total one time. |
| `a-dead-page.feature` | `lmt archive`, and the answer names the archive of the copy. |
| `a-contact.feature` | The draft also has its entry in `## For the user`. The user gives no address, because an agent sees that a reserved address cannot get a message. |
| `a-long-run.feature` | Proposed: new, for one long run in Claude Code and one in Codex. It checks the state of each avenue at the stop, the run of `lmt check-stop`, the total of the downloads, and the line with one of the four reasons. A lead that needs a message or an approval, a closed service and a limit are no such reason. It also checks that each dead end has its method, that an entry for a page names the routes tried, and that the report has the blind spots. |
| `acceptance/README.md` | It loses the text on the local search service, removes `KAGI_API_KEY` too for a run with no key, and takes the cost from the ledger. |
| `acceptance/hand-tests.md` | It gets the two keys, the permission mode, and the question if the browser has the sign-ins of the user. |

## The README

| Section or file | Content |
| --- | --- |
| A long run (new) | The table below, and three warnings: keep the session open, stop the sleep of the computer, and expect a high use of the plan. It says in plain words not to use the mode that turns off all checks, and it gives no allow list. |
| The keys | One table in place of "The Gemini key". `KAGI_API_KEY`: `lmt search`, 0.012 USD for each search, no free part. `GEMINI_API_KEY`: `lmt ask` and `lmt transcribe`, with the prices that leave the skill. It tells the user to set the spending cap in the account of each service. |
| Which app to use | A new column for the sign-ins. Claude in Chrome and the ChatGPT extension use the real browser of the user. The two desktop apps have a separate profile that keeps sign-ins. ChatGPT on the web has a cloud session, and Codex CLI has no browser. It says that the Claude browsers refuse Reddit now. |
| What the agent cannot read (new) | A short list from `sources/blind-spots.md`. Proposed: it has at most 8 lines. |
| With a VPN, or with none | It stays a choice with no default. The line about DuckDuckGo goes. |
| Responsibility (new) | The user is responsible for what the agent does after their approval, also for the terms of a site that they sign in to. |
| Other text | The command table, "It searches many places", "It asks first" and "Good to know" follow the new commands. The section on the contact address goes. |
| `INSTALL.md` | It gets one step for the two keys. It loses the contact address, `lmt search --stop` and the text on the search service. |
| `plugins/lost-media-toolkit/README.md` | It gets the new method, the two keys, and new results in "Tests". |

| App | Steps for a long run (2026-12-23-research-autonomy.md) |
| --- | --- |
| Claude Code | In a terminal: auto mode, which a new session has by default since version 2.1.283, or `permissions.defaultMode: "auto"` in `~/.claude/settings.json`. In the Code tab of the desktop app: "Auto" in the mode selector |
| Codex CLI | The network lines of `INSTALL.md`, with `approvals_reviewer = "auto_review"` and `approval_policy = "on-request"`. `codex exec resume` refuses the option `--approve-for-me`. |
| ChatGPT desktop app | The same network lines, and "Approve for me", which is the default |
| Cowork | "Auto", which is the usual start on Pro, Max, Ultra and Team, and not on Enterprise |
| ChatGPT on the web, and Claude chat | No documented step was found, and the README says so |

## The words of `GLOSSARY.md`

`GLOSSARY.md` holds the six new words and the new meaning of "brief" already, in its section "The work".
The build uses these words in the skill, the templates, the README and the docs, and no word of their "Avoid" lists.

## The issue and the earlier PRD

- This part closes issue 148, because the method now has the scout, the depth, the stop rule and one sentence on subagents.
- Its pull request updates these lines of PRD 0002: 50 (the two lenses), 57 (the routes for a blocked page), 67-69 (the intake and the three return points), 80 (the estimate before a large job) and 131-133 (the question for the uploads).

## Open points

1. Does a long run keep the method in Codex, which can lose the full skill at a compaction?
2. Settled: the auto mode of Claude Code 2.1.357 refused no command in the four sessions of each of two long runs, with no allow list.
3. Do the fetch tools of the harnesses give the full JSON or HTML of each index?
   Settled for Claude Code only: 13 of 23 give it, 4 long answers are cut, and 6 fail, as the "Trap" cells tell.
4. `lmt torrent info` with no question after the warning at the alignment: the maintainer decided yes.
