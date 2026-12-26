# The skill

The plugin has one skill, `lost-media-search`, in `plugins/lost-media-toolkit/skills/lost-media-search/`.
The skill holds the method of an investigation and the guide to the toolkit.
`docs/toolkit.md` tells how the toolkit works.

## Files

| Path in the skill folder | Content |
| --- | --- |
| `SKILL.md` | The frontmatter, the advantage of the agent, the start command of the toolkit, the method, the routing table, the rules for pages, people, money and downloads, the records, and the report |
| `sources/` | One file for each kind of source, such as web archives or video sites. `directories.md` gives lists of more sources, and `blind-spots.md` gives the places that the agent cannot read |
| `techniques/` | One file for each technique, such as contacts. `intake-and-records.md` also holds the words, the classes of media, the search maturity and the era |
| `media/` | One file for each kind of media, such as film and TV |
| `regions/` | One file for each region or language group |
| `toolkit/` | The toolkit `lmt`, and `yt-dlp.conf`, the options of yt-dlp for lost media |
| `LICENSE` | A copy of the licence text. `docs/plugin.md` tells about the licence |

- The routing table is the table in the section `## Where to read` of `SKILL.md`.
  It has one row for each reference file, with the columns "When", "Read" and "It gives".
  The agent reads a reference file when its row matches the next step of the plan.
- `SKILL.md` has its parts in the order of their value to an agent that lost the end of the file, because Claude Code keeps only the first 5,000 tokens of a skill after compaction.
  The advantage of the agent, the start command, the method and the routing table come first.
  The rules for pages, people, money and downloads come next, and the records and the report are last.
  The words, the classes, the search maturity and the era are in `techniques/intake-and-records.md`, because the brief and the state in `INVESTIGATION.md` hold their result.
- A reference file is directly in one of the four reference folders, with no deeper folder.
- A reference file does not name another reference file, so that no file sends the agent on to a third file.
  An entry can point to a subject in the words of the routing table.
  Each fact then keeps one home, and the agent finds the row.
- `sources/directories.md` points to the living lists of other people.
  It has a table of our own only for a topic that has no good list, and a table of single sites that no other file names.
  Its table of markets does not repeat a market that a region file names.
  Each entry of our own tells if the site refuses a script, and has the date of its check.
  The routing table sends the agent there when the named sources are used up, and the depth `all avenues` always uses it.
- `sources/blind-spots.md` holds one table: the place, what the agent can read there and by which route, what it cannot read, and what the user can do.
  A row that can change fast has the month of its check.
  The other files do not repeat this table.
- A table of indexes gives the search addresses of sites that the web search does not cover well.
  Each table has the columns "Index", "Address", "Answer", "Trap" and "Checked".
  The tables are in `sources/video-sites.md`, `sources/forums-and-old-web.md`, `sources/web-search.md` and `media/music-and-audio.md`.
  - An address is for the tools of the harness, so a row has no `curl` line.
    In place of an address, a row can have a search for yt-dlp, a `site:` search for `lmt search`, or a search with `lmt wiki search`.
  - An index of one country that is in a table has its place in the table of its kind, with the country in its first cell, and the region file points to the table in words.
  - A row stays only when its address answers a plain request, when it is a search for a tool, or when it says that the user opens the link.
- `techniques/intake-and-records.md` holds the forms of the alignment, the brief, the avenues, the steps for the user, the findings and the contact records.
  It also tells how the agent adds a step to the search log, which `lmt` writes.
  `lmt init` writes the headings of `INVESTIGATION.md`, and the file gives the content of each section.
  It also writes the forms of an avenue, a form of the target, a step for the user and a finding, the states of the investigation, and the names of the sections of a contact record.
  A test compares each of them with the file.

## The method

The method has a start, a scout, an alignment, a brief, the work alone and a report.
`SKILL.md` gives the steps, and these are the reasons:

- The scout comes before the decisions of the user, because the user can then decide with real avenues, and not with guesses.
  It only reads, so it needs no approval.
- Only a target that the public can get now, or a request for one step such as one page, needs no brief.
  A long run with no brief has no stop rule and no limits.
- The first questions come before the scout, because a title that the scout finds can change a memory.
- The scout has its own step for the search log.
  An agent can send several searches at the same time and then write them into one line.
  Such a line does not show which searches ran.
- One approval covers a long run, so the brief holds each decision: the depth, the cost limit, the stop rule and the standing approvals.
  The user approves the brief itself, because an answer at the alignment comes before the plan is written.
- The alignment has a form for its message, because the user cannot decide on a part that the agent leaves out.
- The full text of the stop rule is in `SKILL.md` and in the template of `INVESTIGATION.md`, because an agent in a long run can lose the skill and read only its files.
  A test compares the two texts.
- Before the agent stops with no find or probable find of the full target, it looks at each avenue, each open lead and each step of the plan.
  An agent can otherwise say that each open step needs the user, while it can still do some of them alone.
  So it runs `lmt check-stop` before each stop, which compares the state and the avenues in `INVESTIGATION.md` with the stop.
  The command finds an open avenue that the agent overlooked, but it cannot tell if the reason is true.
  It lists the open leads and entries, because an agent can give the user a step that another route does.
  A lead with no entry and a page that nobody opened in a browser are points, because an agent can stop with both.
  The output also has the errors and the empty results of the search log with a reminder, because an agent forgets to write what a search gave into `INVESTIGATION.md`.
  The state has a line for the reason of the stop, so a stop with no reason is visible in the file.
  The line is empty again when the work continues, because an old reason would hide the next stop with no reason.
  The line of an avenue shows what is open, so an avenue is not `done` while its line names an open part.
  With the depth `all avenues`, the improbable avenues and the directories have a line too.
  The search log proves the work on the directories, because their line alone does not show which lists the agent opened.
- Before a stop, the agent waits for its jobs and reads their results, because a job that still runs can hold the next find.
- A closed service or a limit closes only the steps that need it, so the agent does the other steps first.
  A service can answer again later, so the agent tries it one time more before it writes what is left.
- The state holds the total of the downloads next to the limit, because the toolkit does not count them.
  It counts each byte of a media file from the network, because many samples of a stream can read more than the full files.
  `techniques/audio-and-video.md` gives the cheap ways to take a sample, and how to count it.
- A step that needs the user goes into `## For the user`, so that one open question does not stop the other avenues.
  The entry for a page names each route that the agent tried, because a refusal of a plain request tells nothing about the other routes.
  Most investigations soon give a lead that needs a message.
  Such a lead does not stop the work while the agent can do a step of the depth alone.
  The line of an avenue that needs the user names its entry, so that each such step has an entry.
- The mark "Possible breakthrough" on an entry shows the user the most important step first, and it is no reason to stop.
  It needs evidence, because almost all libraries, collectors and stations can have the media.
- The report has one short line for each finding and each dead end, because `INVESTIGATION.md` holds the detail.
- The skill gives no price of a paid call and no rule to save paid calls, because the cost limit of the toolkit controls the cost.
  It keeps the prices of other people, such as the fee of an archive, because the user decides on them.

## The reference rule

The skill is a complete reference guide to the search for lost media.
It is a large collection of techniques, broad and deep.
It makes an agent an expert in the common parts of that search and in the niche ones, and it lets the agent fit the search to the kind of media, the region and the source.

1. It is complete.
   It holds the common and obvious techniques, and it holds the very niche and varied ones.
   A technique that helps a search for lost media has a place.
2. Each entry is compact: what the technique is, when to use it, how to do it (the address, the command, the parameter), and the trap.
   Text that does not help the agent do a search goes out: a general explanation, such as why recordings get lost, the story of a find, and the source of the idea.
3. Each fact has one home.
   A rule is in one file only.
4. The help of `lmt` is the place that documents each command and its options.
   The skill names `lmt` freely: it tells when to use a command in a search, and it gives the opinions and the ways of use that do not fit in the help.

An entry has this form:

```markdown
- **<The technique, the source or the situation>.**
  <When to use it, if its name does not tell it.>
  <What to do, with the address, the command or the parameter.>
  Trap: <what goes wrong, and what to do then>.
```

For example:

```markdown
- **The catalogue of the body.**
  Look for a published list of its tapes or films, and for its register of records.
  Trap: the first answer can be "no records", and a line of its own list proves that the body had the recording on that date.
```

An entry with no trap has no line for it.
An entry of one sentence can be on one line, with a colon after its name, and a table can hold entries of one kind.
`techniques/records-requests.md` is the model.

## The options file of yt-dlp

The agent calls yt-dlp directly, and not through `lmt`, so that it can use each option of yt-dlp.
The start command in `sources/video-sites.md` names `toolkit/yt-dlp.conf` with `--config-locations`.
The file gives the reason of each option.

- A file keeps the start command short, and it gives each option and its reason one home.
- yt-dlp loads the configuration file of the user first, then this file, then the command line.
  For an option with one value, the last one wins.
  So the cookies file of a user still works, and the agent can change such an option in one command.
- The files go into the investigation, also when the user has a folder for all videos or a download archive.
- The data file next to a download has no cookies of the user, because an investigation can become public.
  yt-dlp would write the cookies for the address of the media into the fields `cookies` and `formats`, so the options make these fields empty.
  The field `all_formats` keeps the list of formats.
  The output of `-J`, `-j`, `--dump-json` and `--dump-single-json` can still hold cookies, so the skill tells the agent not to use these options.
  `--load-info-json` cannot use a data file with no formats.
- yt-dlp does not save a copy when its name is there, and its exit code is then 0.
  So the name has the height, the format and the times of a cut.
- `tests/toolkit/commands/test_yt_dlp_options.py` runs the start command of the skill with uvx, a web server on the computer, and a user who has an invented cookies file.
  It is one of the tests of `uv run task start`, and the workflow `Systems` runs it on Linux and on Windows.
  It does not test the short progress output, the retries of a server error and the picture.

## The tool of a small project

Principle 4 of `docs/principles.md` asks for a tool that is official, or that a very large community maintains.
WerZatSong, in `techniques/identifying-media.md`, is the one exception, by a decision of the maintainer.
The live test `tests/toolkit/commands/test_live_fingerprints.py` runs its commands from the text of the skill.
The skill gives one fixed commit of WerZatSong.
Its text goes out of the skill when this test fails and the WerZatSong project does not correct the cause.

## Rules for the text

- The skill holds only the knowledge that this project adds.
  Principle 1 of `docs/principles.md` gives the reason.
  It is the knowledge of lost media, mass media and the search of the web, the method of an investigation, and our toolkit.
  The skill also holds the rules of the product, such as those for blocked pages, people, money and downloads.
  The skill does not tell how a skill works, or how an agent works or operates.
  An agent knows this without the skill, and the makers of the agents improve it all the time.
  The skill also does not tell how to use a general tool, such as `curl` or `jq`.
  But `lmt`, `yt-dlp`, `ia` and `ffmpeg` are the tools of the search, and their many features help to find lost media.
  So `SKILL.md` tells the agent one time, at its start, to explore them and to use them fully.
  It also tells the agent there to use the advanced features of a search, which an agent can use more fully than most people.
  This text is about the search for lost media, and not about how an agent works.
  Examples of text that stays out:
  - "Read this file again after a compaction."
  - "Open the picture with your file tool."
  - "Check your work before you give it to the user."
- The text uses ASD-STE100 Simplified Technical English and the words of `GLOSSARY.md`.
- A sentence has at most 25 words, and a sentence that gives an instruction has at most 20.
  The hook `skill sentence length` checks only the limit of 25, because a program cannot reliably tell an instruction from a description.
  The reviewer checks the limit of 20.
- The text is neutral about the harness.
  It has no variable of one harness, such as `${CLAUDE_SKILL_DIR}` or `$ARGUMENTS`, and no tool name of one harness.
  It gives each path relative to the skill folder.
- `SKILL.md` gives the full start command of the toolkit once.
  The other files write only `lmt <command>`.
- The frontmatter has only the fields of the Agent Skills standard, because a claude.ai upload refuses other fields.
  The description has at most 1,024 characters.
- `SKILL.md` has at most 350 lines and at most 4,000 words, so that the part that an agent loses after compaction stays small.
  Keep it at 3,450 words or less, which are about 5,000 tokens.
- Each other Markdown file has at most 500 lines.
  A reference file with more than 100 lines starts with a list of its sections.
- Each `curl` line to a web address sends the User-Agent `lost-media-toolkit`, which names the product and no person.
  It has no version, because no check keeps a number in the skill files current.
- `SKILL.md` gives the order of routes for a page and the rules for a refusal once, and a reference file does not repeat them.
  A reference file sends a page to the user only when a browser cannot read it or a sign-in or an account is necessary.
  Examples are a proof of a person, and a site that gave a browser a refusal or no answer.
  For a page that only refuses a script, the file names a browser, which is route 4.
  The agent reads each page that it needs, also when `robots.txt` disallows it, and it takes care not to overload a site.
  It does not circumvent a hard block, and it then reads the page in a web archive or in Common Crawl.
  A web archive is a correct route also for a site that the Wayback Machine excludes.
  A reference file gives how a site answers a plain request, the pace that the site asks for, the best route and the date of the check.
- No file of the plugin names the design history.
  The plugin tells what the system is now.

## Checks

| Gate | What it checks |
| --- | --- |
| The hook `skill structure` (`harness skill`) | The frontmatter; each reference file is in exactly one row of the routing table, and each row names a file that exists or a file that is not written yet; each path in a code span that starts with a reference folder or `toolkit/` exists; no variable of one harness |
| The hook `design history` (`harness design-history`) | No live file names the design history: its folder, its designs and their files, or a package number. `CONTRIBUTING.md` names the live files |
| The hook `versions` (`harness versions`) | The two plugin manifests, the marketplace file, the toolkit package and the root package have one version |
| The hook `licence copy` (`harness copies`) | `LICENSE` in the skill folder is equal to `LICENSE` at the repo root |
| The hook `SKILL.md file length` | `SKILL.md` has at most 350 lines |
| The hook `SKILL.md word count` (`harness word-count`) | `SKILL.md` has at most 4,000 words, as `wc -w` counts them. The line limit does not see a long line |
| The hook `skill reference file length` | Each other Markdown file of the skill has at most 500 lines |
| The hook `skill sentence length` (`harness sentence-length`) | Each sentence of `SKILL.md` and of a reference file has at most 25 words. The section "How the hook counts a sentence" gives its rules |
| The toolkit test `test_skill_commands.py` | Each `lmt <command>` in a Markdown file of the skill is a command of the toolkit, each option after it is an option of that command, the template of `INVESTIGATION.md` has the level 2 headings that `techniques/intake-and-records.md` describes, and each `curl` line to a web address sends the User-Agent of the product |
| The toolkit test `test_investigation.py` | `INVESTIGATION.md` holds the stop rule and the condition of a `done` avenue of `SKILL.md`, the four reasons of a stop in the words of the stop rule, and the forms of an avenue, a form of the target, a step for the user and a finding, and the sections of a contact record, that `techniques/intake-and-records.md` gives, with the states, the mark of a possible breakthrough, and the headings of the brief. The form of the alignment has each depth of `SKILL.md` |
| The toolkit tests `test_check_stop.py`, `test_check_stop_state.py`, `test_check_stop_open_steps.py` and `test_check_stop_points.py` | `lmt check-stop` reads the sections, the five states, the lines of the state, the four reasons and the form of an entry of the template, and the forms of a depth, a lead, a finding and a dead end |
| The toolkit test `test_examples.py` | Each command and each option in an example of the help exists, with the same check as in `test_skill_commands.py`, and click takes each value |
| The toolkit test `test_help.py` | The help of a command holds each fact that the skill leaves to it |
| The toolkit test `test_skill_scripts.py` | The line for closed captions and the line for an old encoding give the correct result on made samples. Python knows each encoding of the table |

The Markdown link check does not see a path in a code span, so the hook `skill structure` checks such paths.
The toolkit test reads `lmt` and the next word as a command, also in prose.
It reads the long options after the command up to the end of its code span or line, or to `|`, `;`, `&` or `#`, so give an option in the same code span as its command.
Such a mark in quotes does not end the command.
So in prose about the toolkit, put `lmt` in a code span.
The hook `skill structure` reads each `!` before a backtick as a shell injection of one harness, so write a name that ends with `!` outside a code span.

### How the hook counts a sentence

- The frontmatter, a fenced code block and a heading have no sentence.
- A line ends a sentence, because the hook `rumdl` puts each full sentence on one line.
  Each cell of a table counts alone.
- A sentence ends at `.`, `!`, `?` or `:` when white space and then the start of a new sentence follow.
  That start is a capital letter, a letter of a script with no capital letters, a quotation mark, a parenthesis or a code span.
  Thus a small letter or a digit after the mark continues the sentence.
- A word is a text between white space that has a letter or a digit, so a word with a hyphen is one word.
  A list marker is not a word.
- A code span is one word, and a text in parentheses is one word.
- The text of a link counts, and its address does not.

The hook does not see each long sentence:

- A writer can hide words in parentheses or in a code span.
- An abbreviation or a name with a mark, such as `e.g.`, `Dr.` or `Yahoo!`, ends a sentence for the hook when the start of a new sentence follows.
- A line break that a writer makes with a backslash ends a sentence for the hook.

The reviewer looks for these.

## The web addresses

`uv run task links` finds each web address in the Markdown files of the skill, and sends one request to each one that it can check.
Run it before each release, and after you change an address: `uv run task links -- --only sources/wikis.md` checks one file.
It calls real sites, so CI does not run it.

- It reads an address with `http://`, `https://` or `ftp://`, and a code span that is only a host name, with or without a path.
  Thus write the address of a site in a code span: a host name in plain text gets no check.
  A name that ends as a file does, such as `.md` or `.zip`, or that starts as a newsgroup does, such as `comp.`, gets a check only with `https://`.
- The group of a place is `program` for a `curl` line and for a code block, and `text` for each other place.
- For a `curl` line with `-G`, the request has the query that the line makes.
- The User-Agent is `lost-media-toolkit`.
  The requests to one host go one after the other with a wait of 5 seconds, which `--wait` changes, and 32 hosts get their requests at the same time.
  A redirect is one more request, with the same wait.
- `--json FILE` also writes the report to a file.

| State | Meaning |
| --- | --- |
| `gone` | No such host, or the status 404 or 410. The exit code is 1 |
| `error` | Another status, such as 500, or no answer, for example after a time-out, a TLS failure or a redirect with no end |
| `refused` | The status 401, 403 or 429, or a challenge page. The check tries no second route |
| `not checked` | An address with a placeholder, a `curl` line with a placeholder in its header, its user or its cookie, a `curl` line that sends data or that the check cannot read, an FTP address, the target of a command of `lmt archive`, an address of `example.com`, or a name that is possibly not a host |
| `answers` | A success status. The detail names the new host after a redirect to a different one, which can be a login page or the home page of a new owner |

The skill can name an address because it is gone, for example as the target of a search in the archives, and then `gone` is the correct state.
So read each line with `gone`, and correct the ones that the skill gives as a working address.

The check does not read the content of an answer, apart from the marks of a challenge page.
So an address that answers can still give a wrong page or an error text.

## Files that are not written yet

The hook `skill structure` can have an argument `--not-written` in `prek.toml` for each reference file that the routing table names but that does not exist yet.
When you write such a file, remove its argument, because the check fails when a file on the list exists.
