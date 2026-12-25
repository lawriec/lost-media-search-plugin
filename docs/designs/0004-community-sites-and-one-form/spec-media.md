# 0004: Community sites, the search log and one form, technical specification of the media commands

Status: Active

For [PRD 0004](prd.md).

This file gives the structure of `lmt compare`, of several sources for `lmt ask`, of `lmt sheet`, of `lmt text`, of the titles from a file for `lmt wiki page`, and of the examples in the help.
The PRD holds the decisions, and this file does not change them.
The mark "Proposed:" shows a detail that neither the PRD nor a record decides.
Such a detail is binding for the build, and the build can change it with a reason.
The rules for each new command are in [spec-forms.md](spec-forms.md).

## lmt compare (#195)

### The research

The package does the research before it writes the command, and its record is `records/<date>-research-compare-recordings.md`.

- **The techniques.**
  - Sound: the method of `lmt find-clip` in `services/clip_match.py`, extended to each shared part of two whole recordings.
  - Sound: Chromaprint, the fingerprint of AcoustID.
  - Sound: landmark fingerprints, which pair the peaks of a spectrogram.
  - Picture: the `signature` filter of ffmpeg, which is the MPEG-7 video signature.
    The package first tests if the ffmpeg of the toolkit has this filter.
  - Picture: perceptual hashes of frames, with an alignment of the two sequences.
  - Picture: vPDQ and TMK of Meta.
  - Picture: phase correlation, to correct a shift.
  - Cuts: the times between the changes of scene.
  - Two or more of these together.
  - Before each comparison: a search over speed factors, such as 25/24, 24/25 and 1000/1001.
- **The cases.**
  1. The same recording with another encode, size or quality.
  2. A raw copy of a tape against a recording of a TV screen with a camera.
  3. Another speed, such as PAL against NTSC.
  4. A replaced or missing sound track.
  5. A shared part inside two recordings that are different in all other parts.
  6. Two episodes of one show with the same opening, which are not the same recording.
- **The material.**
  The package makes each case from media with a free licence, with ffmpeg where a real pair does not exist.
  For case 2, it also looks for one real pair.
  The research material does not go into the repo.
- **The measurements.**
  For each technique and each case: the correct matches, the false matches, the error of the times, and the time and the memory for two recordings of two hours.
- **The selection.**
  The order of the criteria is the order of the PRD.
  1. Correct results on the six cases.
  2. No new dependency, or else only a library that principle 4 permits.
  3. The time and the memory for two recordings of two hours.
     Proposed: at most 5 minutes and 2 GB on the computer of the build.
- A technique that needs a model is out, because the command has no model and no cost.
- When no technique gives a correct result for a case, the docs and the help name the case, as the issue permits.

### The command

`lmt compare FILE FILE... [--limit N] [--out PATH]`

- It takes two or more local audio or video files.

- Proposed: the result has these fields.

  | Field | Content |
  | --- | --- |
  | `files` | For each file: `file`, `duration`, and what the command could read: `sound`, `picture` |
  | `shared_parts` | For each pair of files and each shared part: `a`, `b`, each with `file`, `start` and `end` (`at` and `time`), `duration`, `speed`, `score`, `verdict` and `by` (a list of `sound` and `picture`) |
  | `only_in` | For each file: the parts of 5 s or more of each file that have no match in another file, with `file`, `start`, `end`, `duration` and `by` |
  | `skipped` | Each file that the command cannot use, with the reason |

- `verdict` uses the words `match` and `weak` of `lmt find-clip`.
  A part with the verdict `none` is no shared part, so the result leaves it out.
  The thresholds come from the research, and the help says what a score proves and what it does not prove.

- `--limit` is the most shared parts for each pair of files, with the longest first.
  It does not change `only_in` or the file of `--out`.

- `only_in` uses only the parts with the verdict `match`.
  It counts the sound and the picture alone, and `by` tells which one has no match.
  So another dub or a changed scene does not hide behind the other one.

- A file shorter than 10 s goes into `skipped`, because the search compares windows of 10 s.

- `speed` is the factor between the two files, as in `lmt find-clip`.

- The command reads a file with the ffmpeg of the toolkit and writes no copy of the media.

- Proposed: `lmt find-clip` stays as it is.
  If the selected technique also finds a short clip in a long recording with results that are as good, the report of the package proposes to join the two commands, and the maintainer decides.

- The skill tells when to use the command: many uploads with similar titles, before the agent watches or downloads more.
  `techniques/audio-and-video.md` gets this text, with what a score proves.

- `docs/media.md` tells the selected technique, its limits and its tests.

## Several sources for lmt ask (#196)

`lmt ask QUESTION --source SOURCE[@START-END] ...`, and the present form `lmt ask SOURCE QUESTION` stays for one source.

- `--source` can repeat, and it also takes a list with commas, as [the forms](spec-forms.md) ask for each option with several values.
  A value that names an existing file is one source, because a file name can have a comma.
  A source is a file or a YouTube address, and `@START-END` gives its part with two times of the type `TIME`.
  With the option, the command takes the question as its one argument, and `--start` and `--end` are not permitted.
- The package first reads the limits in the documentation of the model service, and tests them with real calls: the most uploaded videos, the most YouTube addresses, audio files, and a mix.
  On 2026-12-24, the documentation gave at most 10 videos in one request for a Gemini 2.5 model or a later one, in its part about YouTube addresses.
  On 2026-12-25, the service took more in each test: 60 uploaded videos, 22 parts of 6 YouTube videos, 22 sound files, and a mix of 12.
- The command stops before the call with `too_many_sources` when there are more than 10 sources.
  This is the documented limit, and it applies to each kind of source.
- The estimate, `--dry-run` and the cost limit count all sources before the call.
- The command gives each source a name in the request: `source 1`, `source 2`, in the order of the command line.
  The help tells the agent to ask for the source of each time, and the result repeats the list of the names with their files.
- The command tells the model the range of each source, also in the form for one source.
  With no such note, the model often counted the times of a sound file from the start of the range.
- The ledger gets one line for the call, with each source.
- The skill tells to use this for a few short clips, and `lmt compare` for many long recordings.
- `docs/model-service.md` gets the limits with the date of the test.

## lmt sheet (#199)

`lmt sheet ITEM... [--columns N] [--limit N] [--out PATH]`

- `ITEM` is an identifier of archive.org or the address of an item.
- The command reads the list of the files of the item, and gets the frames in `<identifier>.thumbs/`.
  The file name of a frame gives its time in seconds.
- It writes one PNG for each item, with the time below each frame and the identifier at the top.
  Proposed: with more than 120 frames, it takes frames at equal distances, and `--limit` changes the number.
- The result has `sheets` (`item`, `frames`, `of`, `path`) and `no_frames`, which names each item with no folder of frames.
- An item that fails does not stop the others.
- The requests go through the HTTP client of the toolkit, with the pace of `archive.org`.
- **YouTube.**
  The package tests if `yt-dlp` gives the preview pictures of a video with a documented format, with no new code.
  If so, the skill gets the line for `yt-dlp`, and the command takes the downloaded pictures as a local folder.
  If not, the report of the package says so, and nothing is built.
- Proposed: the command makes the picture with the ffmpeg of the toolkit, so that it needs no new dependency.
  The package finds a way to write the labels that works on Linux, macOS and Windows with no font of the system.
  If there is none, it adds Pillow, which principle 4 permits.
- With one item, `--out` is the file of the sheet.
  With more items, it is a folder.
- `sources/internet-archive.md` tells to use the command before a download of a long tape.
- `docs/media.md` gets the command.

## lmt text (#201)

`lmt text FILE... [--out PATH] [--charset NAME]`

- It gives the readable text of a saved HTML page, with its title and its links, as `lmt archive get --text` gives it for a capture.
- With one file, `--out` is the text file.
  With more files, it is a folder.
- The package first compares the code of `services/pages.py`, which uses Beautiful Soup, with the large libraries for this job, on a set of old pages.
  - The set has pages with frames, with tables for the layout, with a charset that the page does not declare, and with text in a `noscript` or a `noframes` part.
  - The measure is how much of the visible text each one keeps.
    A lost media search needs all the text of a page, also the text at the side, so a library that keeps only the main article loses.
  - A library comes in only if it gives more of the text, and if principle 4 permits it.
- Then the package chooses one of two ways: a small command that uses the selected code, or a line in the skill for an existing tool.
  The PRD expects the command.
- The command uses the charset rules of `lmt archive`, with the correction of issue #190.
- For a page with frames, the result names the address of each frame.
- The record of the comparison is `records/<date>-compare-page-text.md`.
- `docs/archives.md` or a new part of `docs/toolkit.md` tells how the text is made, and the skill names the command where it now tells the agent to write a script.

## The titles from a file for lmt wiki page (#200)

`lmt wiki page WIKI [TITLE...] [--titles-file PATH]`

- `--titles-file` takes a file with one title on each line, and `-` reads the standard input.
  An empty line does not count.
- The command reads 50 titles in a request, with the pace of the wiki, and writes the text of each page to a file, as now.
- When a request fails, the command continues with the next titles.
  `not_read` names each title that failed, with the code of its error, and the result is partial.
- The help gives the task of the evidence as an example: the pages of a category into text files, and then a search in the files with the tools of the harness.
- `history`, `log` and `item` do not change.

## The examples in the help (#207)

- The help of each command ends with a part "Examples", with two or three complete lines.
  `lmt search` has this part now, and it gives the form.
- Each example shows one typical task with real values.
  The record `records/2026-12-24-research-messages.md`, section 4, gives candidates.
- A test finds each example line in each help text and checks it against the real command: the subcommand exists, each option exists, and the values have a valid form.
  The test fails for an example with an option that the command does not have.
  Proposed: it uses the checker that now checks the `lmt` lines of the skill.
- This package is the last one of version 4.0.0, so that each example has the final options.

## Open points

- Settled: `lmt compare` aligns rows of the sound and rows of the picture, with a search over the speed and only `numpy`.
  [The record](records/2026-12-24-research-compare-recordings.md) gives the measurements and the reason, and `docs/media.md` gives the thresholds.
- The limits of the model service for several sources.
  Answer: the documentation gives 10 videos, the service took more in each test, and the command permits 10 sources.
- If `yt-dlp` gives the preview pictures of YouTube.
- The form of `--source` when a file name holds the character `@`.
  Answer: the last `@` with two valid times after it is the mark, but not when the full text names an existing file.
