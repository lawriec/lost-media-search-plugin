# 0004: Community sites, the search log and one form, technical specification of the search log and the messages

Status: Complete

For [PRD 0004](prd.md).

This file gives the structure of the search log (issue #193) and of the six messages (issue #208).
The PRD holds the decisions, and this file does not change them.
The mark "Proposed:" shows a detail that neither the PRD nor a record decides.
Such a detail is binding for the build, and the build can change it with a reason.
The evidence for each message is in the record `records/2026-12-24-research-messages.md`, which this file calls "the record".
The rules for each new command are in [spec-forms.md](spec-forms.md).

## The search log

### The file

- The file is `search-log.jsonl` in the investigation folder, beside `ledger.jsonl`.

- `docs/toolkit.md` gives the rule for the investigation folder: the nearest folder upward that holds `INVESTIGATION.md`.
  With no such folder, a command writes no line, and it gives no warning for that.

- Proposed: a line has these fields.

  | Field | Content |
  | --- | --- |
  | `time` | The start of the command, ISO 8601 in UTC |
  | `command` | The command and its subcommand, such as `archive list` |
  | `input` | The arguments and the options, as the agent gave them |
  | `results` | The number of results, or `null` when the command has no number or stopped with an error |
  | `error` | The code of the error, or `null`. A command that continued after a failure has the code and its results |
  | `files` | The paths of the result files, relative to the investigation folder |
  | `note` | The text of `lmt log add`, or `null` |
  | `by` | `lmt`, or `agent` for a line of `lmt log add` |

- No line holds a key, a password, or the value of an option that holds one.
  An address with a user name and a password goes into the log with the two parts removed.
  The name of a result file also comes from the cleaned text, because the log names the file.
  In an address, a field such as `key=`, `token=` or `passkey=` and the key in the path of a torrent tracker are also `***`, also with percent encoding.
  The log can then lose an ID with such a name, and this is better than a key in the file.

- The write is one append with a lock, as for the ledger, so that commands that run at the same time lose no line.
  A command has its result at that time, so it waits at most 10 seconds for the lock.

- A failure to write the log is a warning, and the command still gives its result.

### Which commands write a line

| Writes a line | Writes no line |
| --- | --- |
| `search`, `forum`, `archive`, `wiki`, `torrent search`, `torrent info`, `torrent get`, `browser`, `sheet`, `ask` and `transcribe` also for a local file, and `frame` with an address | `doctor`, `init`, `check-stop`, `cost`, `log`, `text`, `game-names`, `find-clip`, `compare`, `captions`, and `frame` with a local file |

The rule: a command writes a line when it sends a request to a service for the investigation.
So `ask` and `transcribe` write no line with `--dry-run`.
A command of the left column that stops with an error also writes its line, also when the error came before the request: the log then shows that this search did not run.
A command line that click refuses writes no line, and neither does a command that is interrupted.

Each command of the left column has `--investigation DIR`, and this package adds the option where it is missing.
The option is for the log and for the result files of the command, as for a paid command.

`commands/output.py` writes the line for each command of the left column, so that a new command gets it with no code of its own.
The table is `RULES` in `commands/log_rules.py`, with one entry for each command or for each group.
`output.command` also adds the option `--investigation` from this table.

### lmt log

`lmt log [--investigation DIR] [--from DATE] [--to DATE] [--errors] [--empty] [--out PATH]`

- It prints the log as a Markdown list, one line for each entry, in the order of the time: `- <time> | <command> | <input> | <results or error> | <files>`.
  With more than 25 entries, stdout has the last 25, and a file has all of them, as for each large result.
- `--errors` keeps the entries with an error, and `--empty` keeps the entries with no result.
- `--out` writes the Markdown to a file.
  The command never writes over a `search-log.md` that a person or an agent wrote.
  It puts a mark at the start of its file, and it refuses to write over a file with no such mark.

`lmt log add <tool or site> <query or address> --result TEXT [--file PATH[,PATH...]]...`

- It adds one line with `by: agent`, for a step that `lmt` does not see.
- `--file` takes commas and repeats, as each option that takes several values.
- The help names the cases: a search in a browser, a search with `yt-dlp`, the web search of the harness, and a page that the user opened.

### What changes in the method

- `lmt init` makes no `search-log.md`, and its result no longer gives the form of a line.
  The template `templates/search-log.md` goes.
- `SKILL.md` and `techniques/intake-and-records.md` say that `lmt` writes the log, and that the agent uses `lmt log add` for each other search.
- The skill tells the agent to read the log with `lmt log` when it continues an investigation in a new session.
- An investigation folder of an older version keeps its `search-log.md`.
  The commands do not read it and do not change it.
- `acceptance/` and `docs/investigation.md` get the new facts.
- These places also name `search-log.md` or the present check, and the package corrects them: the condition of the avenue of the directories in `templates/INVESTIGATION.md`, the improvement review in `CONTRIBUTING.md`, and the text `DECIDE` of `commands/investigation.py`, which says that the command does not read the search log.
- The design folders 0002 and 0003 are complete, and nobody changes them.

### The log at a stop

`lmt check-stop` prints a section "The search log", after the points and the open steps.

- Proposed: the section has the number of entries, the number of entries after the last change of `INVESTIGATION.md`, the entries with an error, and the entries with no result.
  It shows at most 10 entries of each kind, and it names `lmt log` for the full list.
- The section ends with this reminder: "Compare the search log with INVESTIGATION.md, and update the file before you stop: each result that you used, each dead end, and each place that gave an error."
- The section is no point, and it does not change the exit code.
- With an empty log, the section has one sentence: the log is empty, `lmt` writes its own searches there, and each other search goes into it with `lmt log add`.
- A file with no approved brief also gets the section, because a short task keeps the same records.

## The six messages

Each message has a condition, and it prints only when the condition is true.
The build keeps the words of each text close to this file, and it can make a text shorter.

### 1. A page for the user that nobody opened in a browser

- **Where:** a point of `lmt check-stop`.
- **Condition:** an open entry of `## For the user` has a line `Tried`, and that line does not have the word "browser".
  An entry with no line `Tried` also counts when it has the words "refuse", "script" or "403".
  In an entry with no line `Tried`, the words must tell that a page refused a program, because a script is also a part of a film and a person can also refuse.
  An entry that names a captcha, a proof of a person or a sign-in does not count, and neither does an entry whose heading tells of no page, such as a message, a purchase or a visit.
  An entry whose heading asks for a search by picture, with no address, also does not count.
  A browser that the line calls not tried is no browser.
- **Text:** "U8 gives a page to the user, and its line `Tried` names no browser.
  Open the page in the browser of the harness, or with `lmt browser`, before the stop."
  With no such line, the text is "and it has no line `Tried` with a route".
- **Evidence:** 3 of 3 runs (the record, M2).

### 2. An open lead with no entry

- **Where:** a point of `lmt check-stop`.
- **Condition:** the brief is approved, a lead is open, and its line names no entry `U<n>`.
  A lead that an entry names has an owner, for example in the line `For`, so it gives no point.
  This is also true for an entry that is done, because the lead can wait for a reply.
  With the depth `plan only` there is no point.
  With `plan and leads`, only a lead of high or medium priority counts.
- **Text:** "L26 (high) is open, and its line names no entry `U<n>`.
  Do its next action, or write the entry for the user."
- **Evidence:** 2 of 3 runs, and no false point on the file of the third run (the record, M1).

### 3. The count for the report

- **Where:** the next step of `lmt check-stop`.
- **Condition:** the brief is approved, and the command found no point.
  A section with no finding or no dead end, or with a form that is not clear, gives no number, and a blind spot is no dead end.
- **Text:** "INVESTIGATION.md has 17 findings (F1 to F17) and 14 dead ends.
  The report gives a line for each one, with its method, and the status word."
- The package makes the present texts `DECIDE` and `LOOK_FURTHER` of `commands/investigation.py` shorter in the same change, so that the points stay easy to see.
- **Evidence:** 3 of 3 runs (the record, M4).

### 4. Many paid calls with no record

- **Where:** a warning of each paid command.
  The check is in `services/ledger.py`, which each paid command calls, so `lmt forum search` gets it with no code of its own.
- **Condition:** the last 10 paid calls in `ledger.jsonl` are all newer than the last change of `INVESTIGATION.md`.
  The warning comes when the count of the calls after that change reaches 10, 20 and 30, and not at each call.
  The check runs after each call and not after each command, so no command can pass a number.
  After 30, the warning does not come again before a change of the file.
- **Text:** "INVESTIGATION.md did not change in the last 10 paid calls.
  Write the findings, the leads and the dead ends now, because a later session reads only the files."
- The number 10 is a selected number and not a measurement.
- **Evidence:** 2 of 3 runs, and one real folder (the record, M5).

### 5. The line with the file, at the start

- **Where:** the first line of each list of a result, in `commands/output.py`.
- **Condition:** the file has more rows than the output shows, as now.
- **Text:** "34 results for '...'.
  The first 20 are here, and all 34 are in `<file>`."
  The second number is there because the summary can also give a larger number, which the service has.
  The line is no longer at the end.
- When the file has no more rows, the line does not tell of more rows.
  It gives the path with "The full text is in", because the file of `lmt search` has the full snippets.
- **Evidence:** 3 of 3 runs (the record, M6).

### 6. An operator that a wiki does not know

- **Where:** the result of `lmt wiki search`.
- **Condition:** the result is empty, the words have `intitle:` or `insource:`, and `is_wikimedia` of `services/wiki_api.py` is false.
- **Text:** "lostmediawiki.com probably does not know `intitle:`, and such a wiki gives an empty list.
  Search with no operator."
  The word "probably" is there because another wiki can have the search engine of Wikimedia.
  The text is in the summary, so the plain text and the JSON output have it.
- **Evidence:** the trap is a fact of the service (`docs/wiki.md`).
  No run shows the error of an agent (the record, M10).

### Rules for the messages

- The points of the messages 1 and 2 do not come for a stop because of a find, full or probable, of the full target.
  The present points come, and `next` tells when an open avenue agrees with such a stop.
- Each message has a test for its condition and a test for the case where it must not print.
- The tests of `lmt check-stop` make their files from the template, as now.
- `docs/investigation.md` and `docs/toolkit.md` tell each message with its condition.
- The skill does not repeat the messages.

## Open points

None.

Settled by the build:

- The threshold of message 4 stays 10, 20 and 30 calls.
  No measurement gives a better number, and the next long run can give one.
- `lmt check-stop` does not read a hand-written `search-log.md` of an older folder for its section.
  The skill tells the agent to read the end of such a file when it continues an older investigation.
