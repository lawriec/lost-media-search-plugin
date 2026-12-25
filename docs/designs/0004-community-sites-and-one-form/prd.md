# 0004: Community sites, the search log and one form

Status: Accepted

This PRD gives the design of versions 3.2.0 and 4.0.0.
It gives the agent a reader for three community sites, a search log that the toolkit writes, and messages at the moment of use.
It gives each option and each error code one form, and it adds commands for work that agents did with their own code in the test runs.

It replaces the search log that the agent writes by hand, which the specifications of the skill of designs 0002 and 0003 give.
It adds one exception to principle 3.
Where this PRD and an earlier PRD disagree, this PRD applies.
The files of the earlier designs did not change, and `docs/forms.md` gives the present forms.

The research reports and the design discussion are in `records/` of this folder.

## Problem

- Three community sites hold most of the public talk about lost media: the forum of the Lost Media Wiki, Reddit, and the Discussions of the Lost Media Archive.
  Their threads give the leads, the dead ends and the names of the people who search.
  The skill tells the agent that it cannot read the forum, and it has no command for the other two.
- The agent writes the search log by hand, and it forgets lines.
  In a real investigation with version 3.1.0, the log had no line after 6 paid searches.
- An agent reads the skill one time, and it forgets a rule after many steps.
  In each of the three long test runs, the agent stopped while it could still work alone.
- The same thing has different forms in different commands: `--out` and `--dest`, `--max` and `--limit`, five codes for "cannot write".
- In the long test runs, the agent wrote its own code again and again for the same jobs.
  These jobs are the comparison of recordings, a sheet of preview frames, the text of a saved page, and the read of many wiki pages.
- About 150 lines of the skill say "use a browser" for a site that refuses a script, and nobody tested these addresses with a browser.
- Arctic Shift, the Reddit archive that the skill uses, does not answer since 2026-12-18.

## Goals

- An agent finds, lists and reads the threads of the three community sites with one command, and the user knows what it cannot read.
- The search log is complete with no work of the agent.
- A small set of messages keeps the agent on the method at the moment when it leaves it.
- An agent learns the form of an option one time, and it applies to each command.
- A job that agents did with their own code in more than one test run has a command.
- Each fact of the skill about a site that refuses a script has a test with a date.

## Decisions

### The releases

- The work goes out in two releases.
  - Version 3.2.0 holds the small work: corrections, facts of the skill, and text of the README.
  - Version 4.0.0 holds the large work: the one form, the new commands, the search log and the messages.
- The reason for two releases: the small release can go out alone if the large one needs more discussion.
- Version 4.0.0 is a major version, because the one form removes option names and error codes.
- The one form is the first package of version 4.0.0, so each new command has the final forms from its start.

### The principles

- The three hard lines of principle 7 stay with no exception.
  No site that the readers can read needs a false client name.
  For Reddit, a false client name probably does not help: the real Chromium of `lmt browser` got a captcha.
- Principle 3 gets one written exception, for three community sites: "The readers of three community sites use the interface that the pages of the site use, because the site documents no other.
  The sites are the forum of the Lost Media Wiki, the Discussions and the article comments of Fandom, and Reddit.
  A live test for each route shows when the site changes it."
- The reason for the exception: these readers are unofficial and they do not work against a documented API, but these sites are too important for a lost media search to leave out.
  The exception is for the named sites only, and `lmt` gets no general scraper.

### The community sites

- One command, `lmt forum`, reads the three sites.
  It selects the reader from the address, and it refuses each other site with a clear error.

- It accepts `forums.lostmediawiki.com`, Reddit, and each wiki of Fandom.
  A test showed that a second wiki of Fandom has the same interface.
  The reader of the forum accepts no other forum, because its tests have the pages of one forum only.

- It has three subcommands.

  | Subcommand | What it gives |
  | --- | --- |
  | `lmt forum search WORDS` | The threads of the three sites that a web search finds for the words |
  | `lmt forum list <board>` | The threads of one board. The forum gives the last activity first, and Fandom gives the newest threads first |
  | `lmt forum thread <URL>` | All posts of one thread in one text file: the author, the date, the text, the quotes and the links of each post |

- `lmt forum search` is a short form of `lmt search`, with the three sites built in.
  - It sends one paid request for each site, and it shows the results in three groups.
    One request for the sites together gave 29 results, with 4 from the forum in the first 20.
    Three requests, one for each site, gave 74.
  - `--site` limits the search to one site.
  - Its help and its result say plainly that it is the Kagi search.
    It needs the Kagi key, and its cost goes into the ledger.
  - It sends no request to the search of a site.
    The search form of the forum has a captcha, and in one test the search of Fandom did not find the words of a reply.

- `lmt forum list` has `--words WORDS`, which keeps the threads whose title or first words hold the words.
  One call reads at most 5 pages of a board, and no command copies a full board.

- `lmt wiki comments <wiki> TITLE...` gives the comments below an article.
  It works for the Lost Media Wiki and for each wiki of Fandom.
  It is a part of `lmt wiki`, because a comment belongs to an article.

- A page of the forum that does not open comes from the Wayback Machine.
  The result names the source of each page, and each page that is missing.

- Reddit reads only through the Wayback Machine.
  - Each live route to the text of a thread gave a refusal, a captcha or a sign-in wall.
  - `lmt forum thread <Reddit URL>` gives the newest good capture of the thread as text, with the date of the capture.
  - The build tests Arctic Shift when the Reddit package starts.
    If the service answers, the list and the thread of Reddit also use it.
    If it does not answer, these parts are not built.
  - The README, the skill and the help of the command say that Reddit reads only through the Wayback Machine.
    Reddit stays in the blind spots.

- The pace is slow: one request each 10 s to the forum, and one each 5 s to Fandom.

- The terms of ProBoards, of Fandom and of Reddit forbid automated collection with no written permission.
  The sentence of Fandom also covers `lmt wiki`, which reads Fandom now.
  The maintainer accepts this risk for the product.
  The section "Responsibility" of the README and the help of the command say that the terms of these sites forbid automated access, and that the risk is the risk of the user.

- The tests keep the readers from a silent break.
  - Tests with saved pages of each site run in the normal test run and in CI.
  - One live test for each route checks the fields that the reader needs.
  - `lmt doctor` has a check for each of the three sites.
  - A workflow runs the live tests of the readers one time each week.
    A failure shows as a failed run and blocks nothing, and no workflow makes an issue.
    If a site refuses the address of a GitHub runner, its test goes out of the schedule, and a person runs it before each release.

### The search log

- Each `lmt` command that searches or gets a page adds one line to `search-log.jsonl` in the investigation folder.
  The line has the time, the command with its options, the number of results or the error, and the path of the result file.
  No line holds a key or a password.
- The agent no longer writes `search-log.md`, and `lmt init` no longer makes it.
- `lmt log` prints the log as Markdown.
- `lmt log add` records a step that `lmt` does not see, such as a search in a browser or with `yt-dlp`.
  Two of the three long test runs missed log lines for such searches.
- At each stop, `lmt check-stop` prints a short summary of the log and a reminder to compare the log with `INVESTIGATION.md` and to update the file.
  For an empty log, it prints one sentence that names `lmt log add`, and no reminder.
  The summary is a list for the agent to compare, and it is not a point, because the command cannot know what the agent read.

### The messages at the moment of use

`lmt` gets six messages.
Each one has a condition, and it prints only when the condition is true.

| Message | Where | It prints when |
| --- | --- | --- |
| "Did you try a browser?" | `lmt check-stop`, a point | An open entry gives a page to the user, and its line `Tried` names no browser. With no line `Tried`, the entry must tell that the page refused a program. A captcha, a sign-in and a search by picture with no address give no point |
| "A lead that nobody owns" | `lmt check-stop`, a point | A lead is open, its line names no entry for the user, and no such entry names the lead. The depth `plan only` gives no point, and `plan and leads` gives one only for a lead of high or medium priority |
| "Count for the report" | `lmt check-stop`, the next step | The command found no point. The sentence gives the number of findings and of dead ends that the report must name |
| "Write it down" | A warning of the paid commands | 10 paid calls came with no change of `INVESTIGATION.md`, and then again at 20 and at 30 |
| The line with the file | Each list, the first line | The file has more rows than the output shows. The line moves from the end to the start |
| "This wiki does not know `intitle:`" | `lmt wiki search`, the result | The result is empty, the query has `intitle:` or `insource:`, and the wiki is not a wiki of Wikimedia |

- The first two messages do not print for a stop because of a full or a probable find of the full target.
  `docs/investigation.md` gives each of their exceptions, and each exception stops a false point.
- The reminder of the search log at a stop is general, and the maintainer wants it.
- No long test run shows the effect of these messages.
  Each one has evidence for the error, and none for the remedy.
  A later review can remove a message that has no effect.

### One form

- Each of these things gets one form in all commands: a time, a length of time, the folder or the file of a result, the most results, and each error code.
- The change is a hard break: the old option names and the old codes go, with no second name.
  An agent reads the help each time, so an old name has no user.
- The form that most commands use now wins.
  That gives `--out` for the place of a result and `--limit` for the most results.
- "Cannot write" has one code, and "too large" has one code.
  A code has one meaning and one exit code.
- `lmt doctor --only` accepts a name in the form that `lmt doctor` prints.

### The recordings

- `lmt compare` takes two or more local files, and it gives each shared part with its times in each file and a score.
  It names the parts that no other file has.
  It runs on the computer of the user, with no model and no cost.
- The build does the research first, and then it selects the technique alone, from the measured results.
- The research compares the techniques of the issue, and also these:
  - the `signature` filter of ffmpeg, which is the MPEG-7 video signature;
  - Chromaprint, the fingerprint of AcoustID;
  - landmark fingerprints of sound;
  - vPDQ and TMK of Meta, for copies of a video;
  - perceptual hashes of frames, with an alignment of the two sequences;
  - a search over speed factors, such as 25/24, before each comparison.
- The order of the criteria: correct results on the six cases of the issue, then no new dependency or only a large library, then the time and the memory for two recordings of two hours.
- `lmt ask` takes several sources for one question.
  Each source can have its own start and end, and the estimate and the cost limit count all sources before the call.

### The other new commands

- `lmt sheet` takes one or more items of archive.org.
  It makes one PNG of the preview frames for each item, with the time at each frame and the item at the top.
  It tells which items have no frames.
- `lmt text` gives the readable text of a saved web page.
  The build compares the present code of the toolkit with the large libraries on old pages, and a library comes in only if it gives more of the text.
- `lmt wiki page` takes the titles from a file.
  When one page fails, the command continues and names that page.
  The commands for the history and the log of a page do not change, because no test run showed a need.
- `lmt wiki history` and `lmt wiki log` get `--from` and `--to`.
- The help of each command gets two or three example lines, and a test checks each example against the real command.

### The small corrections

- `lmt torrent search` reads more pages of an index that has pages, and the result tells when an index has more.
- `lmt torrent search` gets no filter for size or date.
  No report shows a search where a long list was a problem.
- `lmt game-names` reads more file extensions of Java games.
- `lmt archive changes` shows no false change for an old page that declares no charset.
- The local checks run shellcheck, as CI does.
- An agent opens each address of the skill that has the advice "use a browser" one time with `lmt browser`.
  Each line then has a result with its date, and the skill agrees with it.
  The test runs on a real screen, because the product forbids a virtual display.
- `lmt browser` learns the words of each check page that the test finds and that the command does not know.
- The skill gets the true facts on Arctic Shift.
  It also loses the sentence that is wrong now: that the forum of the Lost Media Wiki refuses a script.
  A plain request reads the forum, and `lmt browser` got no page from it in the tests on 2026-12-24 and 2026-12-25.

### The README

- The bullet "Torrents" and the README of the plugin say that a VPN hides the address of the user from the peers.
  The warning of the skill before the first torrent command says it too.
- The section "What the agent cannot read" gets this text: "**A search by picture.**
  The agent cannot search by a picture.
  We examined some services for this.
  Only the one of Yandex gave good results, and the toolkit does not use it now."

### The glossary

`GLOSSARY.md` gets eight words: community site, board, thread, post, comment, search log, copy and shared part.
The entry "recreation" no longer uses the word "copy", so that it does not disagree with the new entry.

### The issues

- These issues close with no work: #192, #161, #159, #158 and #140. #212 closes as done.
- #160 closes with the README text, #157 with a comment that answers each of its questions, and #210 with its decision.
- #142 and #123 stay open.

## Evidence

- The readers: `records/2026-12-24-research-community-sites.md`.
  On 2026-12-24, plain requests with the true client name read the threads and the boards of the forum, and the threads, the lists and the article comments of Fandom.
  Each live route to the text of a Reddit thread failed.
- The search of the sites: four Kagi searches on 2026-12-24, in `records/2026-12-24-design-discussion.md`.
- The messages: `records/2026-12-24-research-messages.md`, from the reports of the three judges of the long test runs of design 0003, and from one real investigation folder.
- The search log: the same record, and the investigation folder, whose log had no line after 6 paid searches.
- The new commands: the judges of the long test runs named the scripts that the agent wrote, and the issues #195, #199, #200 and #201 give them.

## Alternatives that we did not select

- **A false client name for Reddit.**
  It breaks a hard line, it puts the home address of the user at risk, and the real browser already got a captcha.
- **A reader for each forum of ProBoards.**
  The tests have the pages of one forum, and the scope is the named sites.
- **The own search of each site.**
  The forum has a captcha, and in one test Fandom did not find the words of a reply.
  The web search finds the threads of all three sites.
- **One request for the three sites together.**
  It costs one third, and it gave 4 results from the forum in its first 20, where a request for the forum alone gave 23.
- **A point of `lmt check-stop` for a file that is newer than the record.**
  The command cannot see a job of the agent, and the reminder of the search log covers a result that the agent did not record.
- **A message for a result file outside an investigation folder, and one for the reference files of the plan.**
  Each comes with almost each call, so it is noise.
- **Old option names that stay as second names.**
  They keep two forms for one thing.
- **Filters for `lmt torrent search`.**
  There is no evidence for them.
- **Brave Search as a second search service, and the Yandex API for a search by picture.**
  The maintainer decided against the two.
- **A new long test run.**
  The maintainer accepts how the long run behaves now.

## Not part of this PRD

- The browser of a harness with the sign-in of the user: issue #142.
- Optional keys for more services: issue #123.
- A search and a list for Reddit when Arctic Shift does not answer.
- The acceptance scenarios in CI.
