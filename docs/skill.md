# The skill

The plugin has one skill, `lost-media-search`, in `plugins/lost-media-toolkit/skills/lost-media-search/`.
The skill holds the method of an investigation and the guide to the toolkit.
`docs/toolkit.md` tells how the toolkit works.

## Files

| Path in the skill folder | Content |
| --- | --- |
| `SKILL.md` | The frontmatter, the words, the start command of the toolkit, the method, the two lenses, the rules for people, money and downloads, the report, and the routing table |
| `sources/` | One file for each kind of source, such as web archives or video sites |
| `techniques/` | One file for each technique, such as the intake and the records, or contacts |
| `media/` | One file for each kind of media, such as film and TV |
| `regions/` | One file for each region or language group |
| `toolkit/` | The toolkit `lmt`, and `yt-dlp.conf`, the options of yt-dlp for lost media |
| `LICENSE` | A copy of the licence text. `docs/plugin.md` tells about the licence |

- The routing table is the table in the section `## Where to read` of `SKILL.md`.
  It has one row for each reference file, with the columns "When", "Read" and "It gives".
  The agent reads a reference file only when its row matches the next step of the plan.
- A reference file is directly in one of the four reference folders, with no deeper folder.
- A reference file does not name another reference file, so that no file sends the agent on to a third file.
- `techniques/intake-and-records.md` holds the forms of the brief, the search log, the findings and the contact records.
  `lmt init` writes the headings of `INVESTIGATION.md`, and the file gives the content of each section.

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
  The output of `-J` and `-j` can still hold cookies, and `--load-info-json` cannot use a data file with no formats.
- yt-dlp does not save a copy when its name is there, and its exit code is then 0.
  So the name has the height, the format and the times of a cut.
- `tests/toolkit/commands/test_yt_dlp_options.py` runs the start command of the skill with uvx, a web server on the computer, and a user who has an invented cookies file.
  It is one of the tests of `uv run task start`, and the workflow `Systems` runs it on Windows and macOS.
  It does not test the short progress output, the retries of a server error and the picture.

## Rules for the text

- The text uses ASD-STE100 Simplified Technical English and the words of `GLOSSARY.md`.
- The text is neutral about the harness.
  It has no variable of one harness, such as `${CLAUDE_SKILL_DIR}` or `$ARGUMENTS`, and no tool name of one harness.
  It gives each path relative to the skill folder, and it tells the agent to give tools the absolute path.
- `SKILL.md` gives the full start command of the toolkit once.
  The other files write only `lmt <command>`.
- The frontmatter has only the fields of the Agent Skills standard, because a claude.ai upload refuses other fields.
  The description has at most 1,024 characters.
- `SKILL.md` has fewer than 300 lines.
  After compaction, Claude Code keeps only the first 5,000 tokens of a skill, so a short file loses less.
- Each other Markdown file has at most 500 lines.
  A reference file with more than 100 lines starts with a list of its sections.
- Each `curl` line to a web address sends the User-Agent `lost-media-toolkit`, which names the product and no person.
  It has no version, because no check keeps a number in the skill files current.
- `SKILL.md` gives the rule for `robots.txt` and for refusals once, and a reference file does not repeat it.
  A reference file gives how a site answers a plain request, the pace that the site asks for, the best route and the date of the check.
- No file of the plugin names the design history.
  The plugin tells what the system is now.

## Checks

| Gate | What it checks |
| --- | --- |
| The hook `skill structure` (`harness skill`) | The frontmatter; each reference file is in exactly one row of the routing table, and each row names a file that exists or a file that is not written yet; each path in a code span that starts with a reference folder or `toolkit/` exists; no variable of one harness |
| The hook `design history` (`harness design-history`) | No live file names the design history: its folder, its designs and their files, or a package number. `CONTRIBUTING.md` names the live files |
| The hook `versions` (`harness versions`) | The plugin manifest, the marketplace file, the toolkit package and the root package have one version |
| The hook `licence copy` (`harness copies`) | `LICENSE` in the skill folder is equal to `LICENSE` at the repo root |
| The hook `SKILL.md file length` | `SKILL.md` has fewer than 300 lines |
| The hook `skill reference file length` | Each other Markdown file of the skill has at most 500 lines |
| The toolkit test `test_skill_commands.py` | Each `lmt <command>` in a Markdown file of the skill is a command of the toolkit, each option after it is an option of that command, the template of `INVESTIGATION.md` has the level 2 headings that `techniques/intake-and-records.md` describes, and each `curl` line to a web address sends the User-Agent of the product |

The Markdown link check does not see a path in a code span, so the hook `skill structure` checks such paths.
The toolkit test reads `lmt` and the next word as a command, also in prose.
It reads the long options after the command up to the end of its code span or line, or to `|`, `;`, `&` or `#`, so give an option in the same code span as its command.
So in prose about the toolkit, put `lmt` in a code span.
The hook `skill structure` reads each `!` before a backtick as a shell injection of one harness, so write a name that ends with `!` outside a code span.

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
| `not checked` | An address with a placeholder, a `curl` line with a placeholder in its header, its user or its cookie, a `curl` line that sends data or that the check cannot read, an FTP address, the target of `lmt wayback` or `lmt commoncrawl`, an address of `example.com`, or a name that is possibly not a host |
| `answers` | A success status. The detail names the new host after a redirect to a different one, which can be a login page or the home page of a new owner |

The skill can name an address because it is gone, for example as the target of a search in the archives, and then `gone` is the correct state.
So read each line with `gone`, and correct the ones that the skill gives as a working address.

The check does not read the content of an answer, apart from the marks of a challenge page.
So an address that answers can still give a wrong page or an error text.

## Files that are not written yet

The hook `skill structure` can have an argument `--not-written` in `prek.toml` for each reference file that the routing table names but that does not exist yet.
Now each file exists, so the hook has no such argument.
When you write such a file, remove its line, because the check fails when a file on the list exists.
