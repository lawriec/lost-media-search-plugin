# The investigation folder

Three commands of the toolkit work on the files of an investigation.
`lmt init` makes them, `lmt log` gives the search log, and `lmt check-stop` reads `INVESTIGATION.md` and the search log before a stop.
`docs/skill.md` tells why the method needs these files, and `docs/costs.md` tells about the ledger in the same folder.
`lmt init` and `lmt check-stop` are in `commands/investigation.py`, and `lmt log` is in `commands/log.py`.

## lmt init

`lmt init <name> [--in DIR]` makes `<DIR>/<slug>/` with `INVESTIGATION.md` from `templates/INVESTIGATION.md`, and the folders `contacts/`, `posts/` and `files/`.
The template and the result of the command, also with `--json`, tell the agent to keep the headings and the lines of the state, because a later session looks for them.
The result also asks for the records of a short task with no brief, and it names `lmt log add` for each search that `lmt` does not see.
The template gives the title, the date and the sections, and the notes of the sections, which also hold the forms of the entries.
It is the one source of the section headings of the entry file.
An agent can write this file and not open the reference file that gives the forms.
The command makes no search log: the first line makes the file.
The command never writes over a file: a folder that exists gives the code `folder_exists`, a name with no letters or digits gives `invalid_name`, and a folder that cannot be made gives `not_writable`, each with exit code 2.

## The search log

The search log is `search-log.jsonl` in the investigation folder, with one JSON object on each line.
Each command that sends a request to a service for the investigation adds its own line, so the log is complete with no work of the agent.
`services/search_log.py` writes and reads the file.

```json
{"time": "2026-12-24T14:05:11Z", "command": "archive list", "input": "example.com --match prefix", "results": 212, "error": null, "files": ["files/20261224-140513-archive-list-example-com.txt"], "note": null, "by": "lmt"}
```

| Field | Content |
| --- | --- |
| `time` | The start of the command, in UTC |
| `command` | The full name of the command, or the tool or site of `lmt log add` |
| `input` | The arguments and the options as the agent gave them, or the query of `lmt log add` |
| `results` | The number of results, or `null` when the command has no number or stopped with an error |
| `error` | The code of the error, or `null` |
| `files` | The paths of the result files, from the investigation folder |
| `note` | The text of `--result` of `lmt log add`, or `null` |
| `by` | `lmt`, or `agent` for a line of `lmt log add` |

- `commands/output.py` writes the line for each command that `output.command` makes, so a command has no code for it.
  The number of results is the number of the items of the result.
  A command sets `count` of its `Result` when this number is not correct, for example 0 for an address that no archive has.
- The table `RULES` in `commands/log_rules.py` has one entry for each command, or for each group of commands.
  The entry gives the rule that tells if a run of the command writes a line, or `None` for a command that never writes one.
  - `search`, `archive`, `wiki`, `forum`, `browser`, `sheet` and `torrent` always write a line, but `forum list` with no board sends no request and writes none.
  - `ask` and `transcribe` write one with no `--dry-run`, also for a file of this computer, because the file goes to a service.
  - `frame` writes one only for an address.
  - The commands that read only files of this computer, such as `find-clip` and `compare`, never write one.
- A new command gets one entry in this table, and a test fails for a command that is not there.
  With a rule, the command also gets the option `--investigation`, and its result files go to that folder.
  The command does not declare the option and does not get its value.
  A command that needs the folder itself, for the ledger, declares it with `params.investigation_option`.
- `archive`, `sheet`, `forum thread` and `torrent search` continue after the failure of one service, and then the line has the results and also the code in `error`.
- An error also gives a line, also when the command stopped before its request, because the log then shows that this search did not run.
  A command line that click refuses gives no line, because no command started.
  A command that the user or the harness interrupts also gives no line, so the agent adds it with `lmt log add`.
- With no investigation folder, a command writes no line and gives no warning.
- A lock of the state folder covers each write, and each write is one append, so processes that write at the same time keep each line.
  A command waits at most 10 seconds for the lock, because it has its result.
- A log that cannot be written gives a warning, and the command still gives its result.
- No line holds a secret.
  `clean` of `models/clean_text.py` changes these to `***`: each key of the environment and of the `.env` file, each proxy password, a field of an address such as `api_key=`, `key=` or `token=`, and the key in the address of a torrent tracker.
  It removes the user name and the password of an address.
  It also reads an address with percent encoding inside another address, such as a tracker of a magnet link.
  An ID in a field with the name `key` or `token` is thus not in the log, because no program can tell it from a secret.
  No command has an option for a key.
  The name of a result file also comes from the cleaned text.

### lmt log

`lmt log [--investigation DIR] [--from DATE] [--to DATE] [--errors] [--empty] [--out PATH]` prints the log as a Markdown list, in the order of the time:

```text
- <time> | <command> | <input> | <results or error> | <files>
```

- The result is a number, `error:` with the code, the two together, the note of the agent, or `done` for a command with no number.
- With more than 25 entries, stdout has the last 25, and a file has all of them, because a later session needs the last searches first.
- `--errors` and `--empty` together give the entries of the two kinds.
  A step of `lmt log add` has no number of results, so it is not in `--empty`.
- `--out` writes a Markdown file that starts with a mark, and it replaces the full file at the next call.
  It never writes in the place of `search-log.jsonl`.
  A file with no such mark is the work of a person or an agent, and the command refuses to write over it with `not_writable` (2).
- A damaged line gives a warning with its number, and the other lines stay.
  A log that cannot be read gives `no_file` (2).

`lmt log add TOOL QUERY --result TEXT [--file PATH[,PATH...]]` adds a step that `lmt` does not see, such as a search in a browser or with yt-dlp.
A path of `--file` must exist.
The line is the one work of this command, so a log that cannot be written is an error here.
`lmt log` is a command and also the group of `add`, so an option goes after `add`.

The commands do not read and do not change a `search-log.md` that an agent wrote by hand.

## lmt check-stop

`lmt check-stop [--investigation DIR]` reads `INVESTIGATION.md` before the agent stops, and prints each point that does not agree with a stop.
It changes no file and sends no request.
`services/stop_check.py` checks the file, `services/open_steps.py` gives the open leads and entries, and `services/step_points.py` gives the points on them.
`services/report_count.py` counts the findings and the dead ends, and `services/entry_file.py` reads the lines for the others.
The command names these points:

- an avenue whose state is not one of the five states of the form, or that has no state;
- an avenue that is `open` or `working`;
- an avenue that is `done` while its line says that a part is not done, such as "not read", "not measured" or "try again" (the reader knows only some words);
- an avenue with `needs the user` whose line names no entry `U<n>`, or an entry that is not in the file;
- a line `Reason of the stop` that is missing, is empty or is not one of the four reasons;
- a total of the downloads that is missing, has no unit, is still the text of the template, or is above its limit;
- an open entry that gives a page to the user, while nobody opened the page in a browser;
- an open lead with no entry for the user.

Words after the total and its limit are a note, also when they hold a third size.
But with a word such as "plus" before that size, the line goes into `not_read`, because the size can be missing in the total.
A total above its limit is a point that asks for the true total and an entry, because an agent could otherwise hide it.

The last two points are stricter than the list of the open steps, because a point must show a step that the agent forgot.
Neither of them comes when the reason of the stop is a full or a probable find of the full target, because open steps agree with such a stop.

- **The page** has a line `Tried` that names no browser.
  A browser that nobody tried, such as "a browser: not tried", counts as no browser.
  With no line `Tried`, or with `none` in it, the entry counts only when its text tells that the page refused a program, such as "refuses a script" or "HTTP 403".
  An entry that names `lmt browser` or the harness then does not count.
  The heading must tell of a page, or the entry must give an address to open, so a message, a purchase, a visit or a decision does not count.
  An entry that names a captcha, a proof of a person or a sign-in does not count, because the agent must never do such a step.
  An entry whose heading asks for a search by picture, such as in Google Lens, does not count, if the heading gives no address.
- An item that a word calls closed in a form that is not clear gives neither of the two points, and it stays in the list below.
- **The lead** names no `U<n>`, and no entry names the lead.
  An entry that is `done` also counts, because the lead can wait for a reply.
  The depth `plan only` gives no such point, and `plan and leads` gives one only for a lead of high or medium priority.
  A depth in other words counts as `plan and leads`, which is the default of the method.

Apart from the points, the command lists each open lead and each open entry of `## For the user`, with its line, its start and, for a lead, its next action.
One sentence above the list asks the agent to make sure that it cannot do the step alone by another route.
The list adds no point, because the command cannot tell if the user is really necessary.
The list leaves out only an item with a clear end, such as `closed` or `done` in its first field, its last field or its line `State`, or a field that holds only such a word.
A wrong line costs less than a missing one.

After the points and the open steps comes the section "The search log".
It gives the number of entries, and the number of entries after the last change of `INVESTIGATION.md`.
It also gives the last 10 entries with an error and the last 10 with no result, each one on a line of at most 300 characters.
The section ends with a reminder to compare the log with `INVESTIGATION.md` and to update the file, because the command cannot tell if the file has each result.
The reminder also comes when no entry has an error.
For an empty log, the section has only one sentence, which names `lmt log add`.
The section is no point, and it does not change the exit code.
A short task with no brief also gets the section, because it keeps the same records.

The command is an aid, and the agent decides.
A stop for a find is correct with open avenues, so `next` says when an open avenue agrees with a stop.
It puts the open work before the correction of the file, because an agent can also change a line only to make the list empty.
It also names what the command does not check: if the reason is true, and the plan.
The toolkit does not count the downloads, so with no points, `next` tells which bytes the total holds.
With no points, `next` also gives the number of the findings and of the dead ends, because the report must name each one.
A blind spot in `## Dead ends` is not in this number.
A section that is empty, or whose form is not clear, gives no number, because a wrong number is worse than none.
With points, the exit code is also 0, because the command did its work.
With no `INVESTIGATION.md`, the command gives `no_investigation` with exit code 2.

The agent writes the file freely, so the reader accepts a list, a table, a heading, a checkbox or a strong text.
A line can also continue on the next one.
A section or a line that it cannot read goes into `not_read`, and it is no point.
An example is a line of the downloads with two totals, because the reader does not guess which one is the total.
With an empty `### Depth`, or with the state `intake`, the file has no approved brief.
Then `brief` is false, and the command checks nothing else, because a short task is no long run.
But when the text at the top of the brief gives a depth or an approval, the command does its checks, and the empty depth is a part of `not_read`.
The tests of the command make their files from the template, so they fail when the template and the reader do not agree.
