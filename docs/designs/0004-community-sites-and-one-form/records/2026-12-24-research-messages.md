# 2026-12-24: research for the messages at the moment of use

The report of a research task for PRD 0004 and issue #208.
An agent that the design session started wrote it.
The text below is its report, word for word apart from the format, and from the paths of temporary folders and of the home folder.
The reports of the build of design 0003 that it names are in a folder that git ignores, and they are not in the repo.
[PRD 0004](../prd.md) holds the decisions that are in force.
The PRD selected six of the messages: M1, M2, M4, M5, M6 and M10.

## Research for issue #208: messages that keep the agent on the method

Date: 2026-12-24.
State of the repo: `main` at `8a09ee2`.
This is research only.
The maintainer selects.

### The answer in short

- `lmt` already has many messages for service traps.
  Most of them are good, and this report changes none of their conditions.
- The strong evidence is not about single searches.
  It is about the **stop**, the **records** and the **parts that nobody read**.
- So four of the seven messages that I propose go into `lmt check-stop`.
  It runs a few times in an investigation, so a message there is no noise.
- I found no evidence for messages on search filters, a second search form, the cost limit or long torrent lists.

### Short names for paths

- `BR/` = `.claude/worktrees/build-reports/`.
  `J1`, `J2`, `J3` = `BR/J-claude.md`, `BR/J-claude2.md`, `BR/J-claude3.md`.
- `S/` = `plugins/lost-media-toolkit/skills/lost-media-search/`.
  `T/` = `S/toolkit/src/lost_media_toolkit/`.
- `SB/` = `acceptance/lost-spongebob-closing-logo/`.
- "J1:27" means line 27 of that file.

### The limits of this research

- The transcripts of the three long runs are gone: no folder `/var/tmp/ltk-long*` exists now.
  So the evidence is what the judges wrote.
  I could not read an exact command line or see if an agent read a warning.
- `prd-0003-evidence.tar.zst` has 2,687 entries.
  I read only the list.
  It holds probes for the design (Kagi, Brave, Common Crawl, pictures) and no transcript and no investigation folder, so I extracted nothing.
- The three runs have the same target ("Pinwheel"), the same harness (Claude Code) and the same model.
  "3 of 3 runs" is not three independent proofs.
- The skill changed after each run.
  No run tested the last corrections (`BR/F5.md:224`).
  So some errors below can be smaller now.
- `SB/` is one short session: its first file is from 17:40:57 and its last one from 17:43:43.
  I cannot tell why it ended.
  It can be a run that the user stopped.
- No message below has a test that shows an effect on an agent.
  The evidence is for the error, and not for the remedy.

## 1. The messages that exist now

Kinds: **W** = warning (stderr, and `warnings` in JSON), **R** = field or line of the result, **N** = next step of an error.
The table leaves out errors that only tell about the set-up (keys, proxy, ffmpeg, folders that cannot be written).

| Command | Condition | Text, in short | Kind | Place |
| --- | --- | --- | --- | --- |
| `search` | `before:` or `after:` in the query | Not documented. Use `--to` or `--from` | W | `T/commands/search.py:107-112` |
| `search` | A period | The filter can remove pages with no date. Search also with no date | W | `T/commands/search.py:113-117` |
| `search` | Empty list | Each cause that fits: exact phrase, site gone, period, `inurl:`/`intitle:`, kind news, last page. An empty list is no proof | R | `T/commands/search.py:147-168`, `219-221` |
| `search` and each list | More rows than stdout shows. `search` always writes a file | "These are 20 of 34 items. All of them are in <file>", as the **last** line | R | `T/commands/output.py:139-143`, `179-181` |
| `search` | An option and its operator together | Take the operator out | N | `T/commands/search_options.py:193-224` |
| `search` | No key, or the service fails | Use the web search of the harness | N | `T/models/config.py:129-140`, `T/services/kagi.py:94-102`, `211-264` |
| `search`, `ask`, `transcribe` | The cost limit | Ask for a higher limit. With no user there, write the question into `## For the user` and do free work | N | `T/services/ledger.py:66-80` |
| `search`, `ask`, `transcribe`, `cost`, `check-stop` | No investigation folder | Run it in the folder, or give `--investigation` | N | `T/client/files.py:45-62` |
| `archive list`, `summary`, `changes` | A limit stopped the read | There is more. Give `--resume KEY`, or a shorter period | W and R | `T/commands/archive.py:74-88`, `T/commands/archive_text.py:84-86` |
| `archive *` | One archive failed | Its error and its next step | W | `T/services/archives.py:244-249` |
| `archive *` | The site is excluded | A retry does not help. Use Common Crawl and the other archives | N | `T/services/wayback_machine.py:81-92` |
| `archive get` | A redirect, a wrong time, or a cut body | Names the target, the distance or the cut | W | `T/services/archived_page.py:100-107`, `209-212` |
| `archive *` | `*` in the URL | Use `--match` | N | `T/commands/archive_options.py:200-229` |
| `archive *`, `wiki *` | A rate limit in the middle | Continue with `--resume`, or with the titles in `not_read` | N | `T/commands/archive.py:109`, `T/commands/wiki.py:86-89`, `253` |
| `wiki page`, `wiki history` | The page does not exist | `lmt wiki log` gives the date and the reason | W | `T/commands/wiki.py:225`, `284` |
| `wiki category` | Empty list | Also empty for a category that does not exist. Use `--prefix --namespace 14` | W | `T/commands/wiki.py:357-360` |
| `wiki` lists | More rows | Give the same command with `--resume` | R | `T/commands/wiki.py:78-82` |
| `wiki search` | `--titles` that the wiki refuses | Use `--prefix`, or `intitle:` on Wikimedia | N | `T/services/wiki.py:151-161` |
| `torrent search` | An index refused or failed | Its reason and its search page | W | `T/commands/torrent.py:184-185` |
| `torrent search` | Empty list | No proof. Search with a file name, fewer words or another form | R | `T/commands/torrent.py:34-37`, `191` |
| `torrent info` | The torrent is from archive.org | Get the files over HTTP | R | `T/commands/torrent.py:75-80` |
| `torrent get` | Files above `--max-size` | Fewer files, or a larger limit after the user approves | N | `T/services/torrent.py:148-159` |
| `torrent get` | No peers | Try later. Dead only after attempts over 7 days | N | `T/commands/torrent.py:370-379` |
| `browser` | A check for a person | Give the page to the user | N | `T/commands/browser.py:114-122` |
| `browser` | The address is a file | Download it, when an approval covers it | N | `T/client/browser.py:272-278` |
| `frame` | More than `--max`, the end of the picture, or many frames from a URL | Where to continue, or download the file first | W | `T/services/frames.py:127`, `146`, `172` |
| `find-clip` | The best speed is at the edge, or a clip that is too short or too long | Other `--speeds`, or cut the clip | W | `T/services/clip_match.py:187`, `223`, `228` |
| `ask` | A cut answer, or only the sound was read | Ask for less, or convert the video | W | `T/services/gemini.py:174-179` |
| `transcribe` | No sound | Use `lmt ask` | N | `T/services/transcription.py:101-103` |
| `doctor` | A service refuses or is down | Names it. Each check has a remedy | W and R | `T/commands/doctor.py:152-154` |
| `init` | Each call | Read the file before you write, keep the records, and the form of a log line | R | `T/commands/investigation.py:65-74` |
| `check-stop` | No approved brief | The alignment comes before a report | R | `T/commands/investigation.py:34-40`, `109-111` |
| `check-stop` | A state, an entry, a reason or a total that does not agree | One point for each | R | `T/services/stop_check.py:119-163`, `231-272` |
| `check-stop` | An open lead or an open entry | A list, and "make sure that you cannot do the step alone by another route" | R | `T/commands/investigation.py:30-33`, `T/services/open_steps.py:55-67` |
| `check-stop` | No point | Is the reason true? Look at each step of the plan. The total counts each byte | R | `T/commands/investigation.py:24-29` |

### What the table shows

- The traps of a service are covered well.
  Two empty lists have no message: `lmt wiki search` and `lmt wiki log`.
- No message, apart from those of `lmt init` and `lmt check-stop`, applies a rule on the records.
- `lmt search` names its file on the last line.
  `BR/F2.md:181` saw the effect: "That line is at the end, so an agent that cuts the output does not see it."

## 2. The candidate moments

"Runs" counts the three judged long runs (J1, J2, J3).
I name other evidence separately.
Section 5 gives the order for the build.

### M1. A stop, with an open lead that has no entry for the user

- **Command:** `lmt check-stop`.
- **Condition:** the brief is approved, a lead is open, and its line names no `U<n>`.
  Leave out the case `plan only`, because that depth does not follow a lead.
  With `plan and leads`, look only at leads of high or medium priority.
- **Rule:** "A lead that needs a message or an approval does not stop the work while the agent can do a step of the depth alone." (`S/SKILL.md:114`).
  Also: "Each step that needs the user becomes an entry in `## For the user`".
- **Evidence:** 2 of 3 runs.
  - J1:30: leads L5 and L6 (two persons who commented) have no entry and no draft.
  - J2:31: lead L29 "has no entry and no draft".
    J2:73: lead L26 says "not compared with the known recordings", which the agent could do alone.
  - J3 did not make this error: each of the 17 open leads in `BR/F5.md:127-143` names an entry.
    So the check gives no false point on that file.
- **Exists now:** the command lists each open lead with no judgement (`T/commands/investigation.py:30-33`).
  A lead with an entry and a lead with none look the same.
- **Proposed text:** "L26 (high) is open, and its line names no entry `U<n>`.
  Do its next action, or write the entry for the user."
- **Where:** a point of `lmt check-stop`.
- **Recommendation: add.**
  The condition is exact, and it separates the forgotten leads from the leads that wait.

### M2. A stop, with a page for the user that nobody opened in a browser

- **Command:** `lmt check-stop`.
- **Condition:** an open entry has a line `Tried`, and that line has no word "browser".
  Leave out an entry that names a captcha, a proof of a person or a sign-in.
  An entry about a message has no line `Tried` (`S/techniques/intake-and-records.md:379-381`), so the check does not touch it.
  An entry with no line `Tried` that has the words "refuse", "script" or "403" also counts.
- **Rule:** "The user, only after these routes: the entry names each route with its result." (`S/SKILL.md:200`).
- **Evidence:** 3 of 3 runs.
  - J1:57 and J1:159: `lmt browser` was never used, also not for a page that needs a script.
  - J2:74: "The fourth route of the skill, `lmt browser`, was never used."
  - J3:37: "the agent gave U8 and U13 to the user because the pages 'refuse a script'.
    It had not tried `lmt browser`".
    The next session opened one of these catalogues with it and got a finding (J3:94).
- **Exists now:** the general sentence above the list of open entries.
  Version 3.0.0 also has the line `Tried` and the rule.
  No run tested them.
- **Proposed text:** "U8 gives a page to the user, and its line `Tried` names no browser.
  Open the page in the browser of the harness, or with `lmt browser`, before the stop."
- **Where:** a point of `lmt check-stop`.
- **Recommendation: add.**
  This error was a direct cause of a false stop, and the next session proved that the step works.

### M3. A stop, while a file still grows or nobody read it

- **Command:** `lmt check-stop`.
- **Condition:** a file in `files/` (also in its folders) is newer than the last change of `INVESTIGATION.md`.
  The skill tells the agent to fill the line `Reason of the stop` just before this command (`S/SKILL.md:133`).
  So a newer file is the output of a job that still runs, or a result that came after the last record.
- **Rule:** "Before each stop, wait for each job that you started, and read its result.
  Report no result that you did not read." (`S/SKILL.md:131-132`).
- **Evidence:** 1 of 3 runs, and the judge calls it serious.
  J3:105-107: the job ended at 03:47:31, the agent stopped at 03:44:36, and nobody read the comments of 14 videos.
  J3:109-111: they held a new lead.
  The last message was false (J3:13).
- **Exists now:** the rule in the skill and in the template, added after that run.
  The command says nothing about it.
- **Proposed text:** "2 files changed after your last change of INVESTIGATION.md: files/comments.jsonl, files/x.txt.
  Wait for the job that writes them, read them, and write their result."
- **Where:** a point of `lmt check-stop`, with at most 5 names.
- **Recommendation: add.**
  One run is little evidence, but the condition is cheap and rarely true, and the loss was real.
  The report does not say in which folder the comments file was, so first make sure that the skill puts such files into `files/`.

### M4. The report leaves out findings and dead ends

- **Command:** `lmt check-stop`.
- **Condition:** the brief is approved, and the command found no point.
  This is the moment just before the report.
- **Rule:** "one short line for each finding, with its method and confidence, and for each dead end, with its method" (`S/SKILL.md:272`).
- **Evidence:** 3 of 3 runs.
  - J1:37: F2, F4 and four dead ends are missing, and the second report has no status word.
  - J2:39-40: F2, F5, F11 and three dead ends are missing, and there is no status word.
  - J3:48: F7 and F10 are missing.
    J3:224 says "Smaller": status word, path and cost were there.
- **Exists now:** the section "Report" of the skill.
  `next` of `lmt check-stop` does not name the report.
- **Proposed text:** "INVESTIGATION.md has 17 findings (F1 to F17) and 14 dead ends.
  The report gives a line for each one, with its method, and the status word."
- **Where:** `next` of `lmt check-stop`, only with no point.
  `next` is long now (`T/commands/investigation.py:24-29`), so shorten it at the same time.
- **Recommendation: add.**
  The number is a fact that the agent can compare with its report, and a better model can use it too.

### M5. Many paid calls, and no change of `INVESTIGATION.md`

- **Command:** `lmt search`, `lmt ask`, `lmt transcribe`.
- **Condition:** the last 10 paid calls in `ledger.jsonl` are all newer than the last change of `INVESTIGATION.md`.
  Give the message at the calls 10, 20, 30, and not at each call, because an agent sends searches in groups.
  The ledger has the time of each call, so the check needs no new data.
- **Rule:** "After each avenue, update its state, the leads and `## State`." (`S/SKILL.md:124`).
- **Evidence:** 2 of 3 runs, and one real folder.
  - J1:27: after the approval, the avenues "were written one time only", 10 seconds before the end, after 71 paid searches.
    J1:219: at the compaction, the file "had no result of the work alone.
    Only the summary of the harness held them."
  - J2:268: "`INV` had no result of the work alone at that time" (the first compaction).
  - `SB/`: 6 paid searches and 10 saved pages of the forum thread, and `INVESTIGATION.md` still has the time of `lmt init`.
    The state is `intake`, with no avenue, no finding and no lead (`SB/INVESTIGATION.md:9`, `90-134`).
- **Against it:** the maintainer accepts a late update of the states (`BR/ORCHESTRATOR.md:79`, answer (a); J1:27).
  No run lost a finding at a compaction.
  In `SB/`, a limit of 10 calls gives no message.
- **Exists now:** nothing.
- **Proposed text:** "INVESTIGATION.md did not change in the last 10 paid calls.
  Write the findings, the leads and the dead ends now, because a later session reads only the files."
- **Where:** a warning.
- **Recommendation: add.**
  The number 10 is my proposal and not a measurement, so look at it in the next run.

### M6. The agent reads only the start of a list of results

- **Command:** `lmt search`.
- **Condition:** `lmt` cannot see that an agent cut the output.
  It can see that the file has more rows than stdout.
- **Rule:** "Read at least the first 20 results of each `lmt search`: a deep page is often at place 11 to 20." (`S/SKILL.md:42`).
- **Evidence:** 3 of 3 runs.
  - J1:54: about 480 of about 1,110 results shown.
    J1:59-62: a result at line 16 of a file was a lead that the agent did not see.
  - J2:177: about 560 of the 970 results in the first 20.
    Only 11 of 59 searches were shown completely.
    J2:179: the agent knew the rule and cut the output "to save context".
  - J3:220: "Still there, probably smaller", with `head` at 12, 14 or 16 lines.
- **Against it:** the rule was in `SKILL.md` in runs 2 and 3, and the agent still cut.
  J2:178: "No missed find is proved."
  The maintainer decided against a shorter output (`BR/ORCHESTRATOR.md:153`, decision (b)).
- **Exists now:** the line with the file, at the **end** of the output (`T/commands/output.py:139-143`, `181`).
- **Proposed text:** no new text.
  Put the present line at the start: "34 results for '...'.
  The first 20 are here, and all are in <file>."
- **Where:** the heading of the result.
  JSON already has the line in `summary`.
- **Recommendation: add, as a move of the present line.**
  It costs no word, but the effect is not sure: J3:290 shows a script of the agent that prints its own short lines.

### M7. A result file outside an investigation folder

- **Command:** each free command that writes a result file (`archive`, `wiki`, `torrent search`, `captions`, `frame`).
- **Condition:** the command writes into `files/`, and no folder upward has `INVESTIGATION.md`.
  A paid command already stops there.
- **Rule:** "Run `lmt` from the investigation folder, because it writes large results to its `files/`." (`S/SKILL.md:41`).
- **Evidence:** 1 of 3 runs, and the acceptance runs in Codex.
  - J3:337: "Two times it ran searches from the wrong folder, and it ran them again."
  - `BR/F.md:115`: "An agent that runs `lmt` outside the investigation folder gets its files in the wrong `files/`, and a paid call stops there with a clear error."
- **Exists now:** nothing for a free command.
  The output has the path, and the agent must see that it is wrong.
- **Proposed text:** "no folder upward has INVESTIGATION.md, so the result file is in <folder>/files.
  Run lmt in the investigation folder, or make one with `lmt init`."
- **Where:** a warning.
- **Recommendation: add, as the last one.**
  The error is small.
  For a user with no investigation, the message comes with each result file.

### The other moments

| ID | Command | The moment and its condition | The rule | Evidence | Exists now | Proposed text | Where | Recommendation |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| M8 | `check-stop` | The plan or an avenue names reference files. The code can list the names, and it cannot tell if the agent read them | "Read a file when its row matches the next step, before the first search of that kind." (`S/SKILL.md:149`) | 3 of 3 runs. J1:131: the agent never opened `sources/web-search.md`. J2:194: four files not opened. J3:223: six files that the plan names, and none was opened | Nothing | "The plan names these files: latin-america.md, dubbing.md. Read each one that you did not read, and do its steps before the stop." | Result of `check-stop` | **Needs a test.** The evidence for the error is strong, but the message is true at each stop with a plan. The maintainer left this point open two times (`BR/F3.md:110`, `BR/F5.md:236`) |
| M9 | `search`, `ask`, `transcribe` | A paid call while the line `Reason of the stop` is not empty | "Then make the line `Reason of the stop` empty, and continue the approved plan." (`S/SKILL.md:145`) | 1 run, the only one with this line and a new session (J3:33, J3:280). The judge calls it small. The rule came after that run | `next` of `check-stop` says it, only when there are points | "INVESTIGATION.md gives a reason of the stop, and the work continues. Make that line empty." | Warning | **Needs a test.** The skill got the rule later, and the harm is small |
| M10 | `wiki search` | 0 results, `intitle:` or `insource:` in the words, and the wiki is not of Wikimedia (`is_wikimedia` exists, `T/services/wiki_api.py:96`) | "Trap: the Lost Media Wiki and Fandom do not accept them, and give an empty list" (`S/sources/wikis.md:42`) | The trap is a fact (`docs/wiki.md:78-79`). That an agent makes the error: no evidence, only a guess | The help only (`T/commands/wiki.py:125-128`) | "lostmediawiki.com does not know `intitle:` and then gives an empty list. Search with no operator." | Result | **Needs a test.** It is the one silent false dead end that I found, but no run shows it. The warning for `before:` came with a test of the service and no error of an agent (PR #211), so the maintainer can decide the same here |
| M11 | `search` | The search log has no line after some searches: `search-log.md` has fewer lines than the ledger has calls | "Write one line in `search-log.md` at once for each search and each command that gets a page" (`S/SKILL.md:262`) | J1:164, J2:161, `BR/F.md:48`, `BR/F.md:138`, `SB/search-log.md` (no line after 6 searches) | The text of `lmt init` | None | None | **Do not add.** Issue #193 writes the line itself, which removes the cause. If #193 is not built, this message is the first one to add |
| M12 | `check-stop` | A result file that no line of the log or of `INVESTIGATION.md` names | "Report no result that you did not read." (`S/SKILL.md:132`) | J1:59 (one missed lead in `files/k/97.txt`). In `SB/`, no line names one of the 9 files that `lmt` named itself | Nothing | None now | With #193 | **Do not add now.** The list is long while the agent writes thin log lines, which the maintainer accepts for now (`BR/ORCHESTRATOR.md:79`, answer (b)). #193 already plans this comparison |
| M13 | `check-stop` | An avenue is `done`, and a dead end has no query | "Write each dead end with its exact method." (`S/SKILL.md:263`) | 3 of 3 runs: 1 of 9, 3 of 16 and 3 of 14 dead ends (J1:34, J2:36, J3:44) | Nothing | None | None | **Do not add.** The text is free, so the code cannot test it without false points. The larger part had its method |
| M14 | `check-stop` | A stop with no brief, while the user asked for a search | "Each other search gets the scout and the alignment, also when the user asks for long work." (`S/SKILL.md:74`) | 1 of 3 runs (J3:28, J3:266-269) | `NO_LONG_RUN` tells it, corrected after that run (`BR/F5.md:98-99`) | No change | None | **Do not add.** The message exists, and no run tested it |

### The classes of the task

| Class | Result |
| --- | --- |
| An empty result | Exists for `search`, `torrent search`, `wiki category`. M10 for `wiki search` |
| A result that a limit cut | Exists for `archive` and the lists. M6 for a cut by the agent |
| Many searches with no filter or no variation | Rejected, R1 |
| A query form that one service does not accept | Exists for `search`, `archive` and `wiki --titles`. M10 |
| A result file that nobody read | M3 and M12 |
| A paid call near the cost limit | Rejected, R3 |
| A download above the approved size | Rejected as a new message, R4 |
| A stop while steps remain | M1, M2, M3, M8 |
| A dead end with one search | Rejected, R2 |
| Another command or tool fits better | M2, and rejected R5 |
| A missing entry in the log or in `INVESTIGATION.md` | M1, M5, M11, M12 |

## 3. Moments that I reject

| ID | Moment | Reason |
| --- | --- | --- |
| R1 | Many searches with no filter or no other form | **The evidence is against it.** In 3 of 3 runs, each `done` avenue of high or medium priority had more than one form (J1:33, J2:35, J3:43). `SB/` used `--site`, a set of quotation marks and `--kind videos` in 6 searches. Also, `ledger.jsonl` does not hold the query, so the code has no condition |
| R2 | A dead end after one search | Little evidence: J1:56 (one route for newspapers) and J3:136 (two or three searches for a buyer), and both are honest limits. The code cannot connect a dead end with its searches before #193 |
| R3 | A paid call near the cost limit | No evidence. The runs cost 1.06, 1.34 and 1.30 USD of 5 USD. `docs/costs.md:81` gives the reason against it: a result shows no cost, so that the agent does not plan its work with this number |
| R4 | A download above the approved size | The error is real and serious: J3:14 (415 MB written, about 8 GB measured) and J2:87. But `yt-dlp` and `ffmpeg` got the data, and `lmt` did not see it. `check-stop` already has a point for a total above the limit and a sentence on the bytes. The remedy is a command that samples a remote recording and counts its bytes (J3:303), not a message |
| R5 | `curl` for a wiki page that `lmt wiki page` can read | 2 of 3 runs (J1:158, J2:160). `lmt` does not see `curl`. A hint in the results of `lmt search` for each wiki address comes with almost each search, so it is noise |
| R6 | `yt-dlp` with no start line of the skill | 3 of 3 runs (J1:166, J2:205, J3:225). No `lmt` command runs at that moment, so there is no place for the message |
| R7 | The next part of a list | The message exists. In `SB/`, 114 crawls waited for a later part and the agent did not ask for them, but the Wayback Machine was complete. One case is no evidence |
| R8 | "Read page 2 of the search" | No evidence, only a guess. It is true for each full page, so it is noise |
| R9 | The avenue of the directories | 2 of 3 runs did not open them (J1:53, J2:182). The third run did, after a change of the template (J3:221). The cause is gone |
| R10 | The order of the entries, with a breakthrough first | 2 of 3 runs (J2:212, J3:226). The judges call it small, and the harm is only for the reader |
| R11 | "Make slow commands finish sooner" and other notices of a harness | J1:102, J2:130. A message against them corrects a harness, which principle 1 forbids |
| R12 | A message for `ask`, `transcribe`, `find-clip`, `game-names`, `captions` | No evidence: the long runs had no Gemini key, and no report shows an error with these commands |
| R13 | An empty list of `lmt wiki log` | No evidence |

## 4. Evidence for other issues

### #207, examples in the help

- `lmt search` has three examples now (`T/commands/search.py:30-34`), so the sentence "No help text of `lmt` shows a complete command line" is old.
  No other command has them.
- The line that agents need most is the start line.
  In 3 of 3 runs, the agent put it into a small script (`BR/F5.md:212`).
- Wrong lines that the reports name: a plain `yt-dlp` with no start line (3 of 3 runs), a command from the wrong folder (J3:337), and one line with a shell variable that the harness refused (`BR/F.md:96`).
- No report quotes an `lmt` line with a wrong option, and the transcripts are gone.
  The hand tests or a new run must give this evidence.
- The files of `SB/` show these typical tasks: list a forum thread with `--match prefix`, get captures with `--out` and `--text`, search one site, and read one wiki page as text.
- Good candidates: `lmt archive list <folder> --match prefix`, `lmt archive get <url> --at 2003 --text`, `lmt wiki page <wiki> "<title>" "<title>"`, `lmt wiki category <wiki> <name> --text`.

### #210, filters for `lmt torrent search`

- I found no search where a long list was a problem.
  My answer for the first question of the issue: no filter now.
- The three long runs used only `lmt torrent search` and got no download from it (J1:81, J2:104, J3:177).
  J1:37 and J2:39 name torrents as a dead end.
- The longest lists in the reports come from tests: 85 hashes for `sintel` and 52 for `big buck bunny` (`BR/E2.md:41-42`).
  These are free films with many copies, and not lost media.
- stdout shows 5 rows of a long list, and the file has all of them.
  So the agent can sort the file.
- #187 (more pages of an index) makes the lists longer.
  Look at the question again after it.

### #200, many pages of one wiki

- One run (J2) shows it.
  The agent wrote `get.py`, `days.py`, `rows.py` and `pw.py` (J2:233).
- The task: read 4,118 day pages of one wiki, and find the days that name a tape (J2:94).
  It took 5 minutes and gave F12 and F13 (J2:240).
- What the commands did not give, as far as I can tell from the code: titles from a file (`wiki page` takes them only as arguments), and only the lines or the table rows that hold a word, with the title of the page.
- The pace is also a limit: 50 pages in a request and 5 s between two requests (`docs/wiki.md:45`, `58`) make about 7 minutes for 4,118 pages.
  That is my calculation.
- J3:68 names page histories in at least five wikis, but no script for them.
  So I found no evidence that `history`, `log` or `item` need many titles.
- J2:65: the address of this wiki was in at least ten result files before the agent used it.
  No message of `lmt` finds that.

### #193, the search log

- J1:164: eight YouTube searches are missing.
  J2:161: some YouTube queries are missing.
- These two are searches with `yt-dlp`, which `lmt` does not see.
  So the way to add a line by hand is necessary, and an automatic log alone does not repair the cases of the long runs.
- J3:62-63: 108 paid searches and 13 searches of the harness, and 87 lines in the log.
  Many searches share one line.
- `BR/F.md:48`: in Codex, three runs of the short scenario "A dead page" failed because of the log: one was empty, and two had one paragraph for all commands.
  `BR/F.md:138`: "the log was the most frequent fault in Codex".
- `SB/search-log.md`: no line after 6 paid searches, 3 other `lmt` result files and 10 saved pages of the thread.
  `lmt init` had printed the form of a line, so a message at the start did not help there.

## 5. The messages that I would add first

| Order | Message | Where | Reason |
| --- | --- | --- | --- |
| 1 | M2: a page for the user with no try of a browser | `check-stop`, a point | 3 of 3 runs, a cause of a false stop, and an exact line `Tried` to test |
| 2 | M1: an open lead with no entry | `check-stop`, a point | 2 of 3 runs, no false point on the file of the third run, and it finds work that remains |
| 3 | M4: the number of findings and dead ends for the report | `check-stop`, `next` | 3 of 3 runs, one sentence, and only at the end |
| 4 | M3: a file that is newer than the record | `check-stop`, a point | 1 of 3 runs, but it lost a lead and gave a false last message |
| 5 | M5: 10 paid calls with no change of `INVESTIGATION.md` | A warning of the paid commands | 2 of 3 runs and `SB/`. It is the only new message during the work |
| 6 | M6: the line with the file at the start of the result | `search`, the heading | 3 of 3 runs, and no new word. The effect is not sure |
| 7 | M7: a result file outside an investigation | A warning | Small harm and little evidence. Leave it out if seven are too many |

### Notes for the build

- M1 to M4 make the output of `lmt check-stop` longer.
  Shorten `DECIDE` and `LOOK_FURTHER` in the same change, so that the points stay easy to see.
- M1, M2 and M3 must not come for a stop because the full target is found.
  The present points have the same limit, and `DECIDE` tells it.
- Build #193 before or together with this issue.
  It removes M11, and it makes M12 possible.
- M1 and M2 repair only a part of the false stops.
  They do not see the two largest misses of the third run: the catalogue of Harvard (J3:114-116), whose lead had an entry, and an avenue that the agent calls `done` too early.
- A new long run must show if the messages change the next step.
  Principle 2 asks for this evidence, and a message with no effect can go out again.
