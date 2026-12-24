# The investigation folder

Two commands of the toolkit work on the files of an investigation: `lmt init` makes them, and `lmt check-stop` reads `INVESTIGATION.md` before a stop.
`docs/skill.md` tells why the method needs these files, and `docs/costs.md` tells about the ledger in the same folder.
The two commands are in `commands/investigation.py`.

## lmt init

`lmt init <name> [--in DIR]` makes `<DIR>/<slug>/` with `INVESTIGATION.md` from `templates/INVESTIGATION.md`, `search-log.md` from `templates/search-log.md`, and the folders `contacts/`, `posts/` and `files/`.
The template and the result of the command, also with `--json`, tell the agent to keep the headings and the lines of the state, because a later session looks for them.
The result also asks for the records of a short task with no brief, and gives the form of a line of the log, because an agent can write the log and not open it first.
The template gives the title, the date and the sections, and the notes of the sections, which also hold the forms of the entries.
It is the one source of the section headings of the entry file.
The new log holds only a note with the form of a line.
An agent can write these files and not open the reference file that gives the forms.
The command never writes over a file: a folder that exists gives the code `folder_exists`, a name with no letters or digits gives `invalid_name`, and a folder that cannot be made gives `folder_not_made`, each with exit code 2.

## lmt check-stop

`lmt check-stop [--investigation DIR]` reads `INVESTIGATION.md` before the agent stops, and prints each point that does not agree with a stop.
It changes no file and sends no request.
`services/stop_check.py` checks the file, `services/open_steps.py` gives the open leads and entries, and `services/entry_file.py` reads the lines for both.
The command names these points:

- an avenue whose state is not one of the five states of the form, or that has no state;
- an avenue that is `open` or `working`;
- an avenue that is `done` while its line says that a part is not done, such as "not read", "not measured" or "try again" (the reader knows only some words);
- an avenue with `needs the user` whose line names no entry `U<n>`, or an entry that is not in the file;
- a line `Reason of the stop` that is missing, is empty or is not one of the four reasons;
- a total of the downloads that is missing, has no unit, is still the text of the template, or is above its limit.

Words after the total and its limit are a note, also when they hold a third size.
But with a word such as "plus" before that size, the line goes into `not_read`, because the size can be missing in the total.
A total above its limit is a point that asks for the true total and an entry, because an agent could otherwise hide it.

Apart from the points, the command lists each open lead and each open entry of `## For the user`, with its line, its start and, for a lead, its next action.
One sentence above the list asks the agent to make sure that it cannot do the step alone by another route.
The list is no point, because the command cannot tell if the user is really necessary.
The list leaves out only an item with a clear end, such as `closed` or `done` in its first field, its last field or its line `State`.
A wrong line costs less than a missing one.

The command is an aid, and the agent decides.
A stop for a find is correct with open avenues, so `next` says when an open avenue agrees with a stop.
It puts the open work before the correction of the file, because an agent can also change a line only to make the list empty.
It also names what the command does not check: if the reason is true, the steps of the leads, the plan and the search log.
The toolkit does not count the downloads, so with no points, `next` tells which bytes the total holds.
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
