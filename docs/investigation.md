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
`services/stop_check.py` is the reader, and it names these points:

- an avenue whose state is not one of the five states of the form, or that has no state;
- an avenue that is `open` or `working`;
- an avenue that is `done` while its line says that a part is not done, such as "not read", "not measured" or "try again";
- an avenue with `needs the user` whose line names no entry `U<n>`, or an entry that is not in the file;
- a line `Reason of the stop` that is missing, is empty or is not one of the four reasons;
- a total of the downloads that is missing or has no unit, or that is above the limit of its line.

The command is an aid, and the agent decides.
A stop for a find is correct with open avenues, so `next` says when an open avenue agrees with a stop.
It also names what the command does not check: if the reason is true, the leads, the plan and the search log.
With points, the exit code is also 0, because the command did its work.

The agent writes the file freely, so the reader accepts other markers of a list, a table or a strong text, and a line that continues below.
A section or a line that it cannot read goes into `not_read`, and it is no point.
With an empty `### Depth`, or with the state `intake`, the file has no approved brief.
Then `brief` is false, and the command checks nothing else, because a short task is no long run.
`tests/toolkit/commands/test_check_stop.py` makes its files from the template, so it fails when the template and the reader do not agree.
