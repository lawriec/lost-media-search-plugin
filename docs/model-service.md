# The model service

The commands `lmt ask` and `lmt transcribe` send audio and video to the Gemini API of Google.
`docs/toolkit.md` tells how the toolkit works: the start command, the output contract, the shared core and the tests.
`docs/costs.md` tells about the money: the ledger, the prices, the estimate and the cost limit.
This file tells how the two commands use the service, and how the benchmark tests a model.

| Module | Role |
| --- | --- |
| `commands/gemini.py` | The options and the results of the two commands |
| `services/gemini.py` | One question about one source or several ones, and the doctor checks of the key and the model |
| `services/asked_media.py` | One source of a question: its tokens, its upload, and its part of the request |
| `services/transcription.py` | The parts of a transcript, the resume and the file |
| `services/media_source.py` | A file or a YouTube URL: its type, its length, its range and its tokens |
| `services/model_service.py` | The calls of the service: upload, question, lookup and errors |
| `client/ffmpeg.py` | The length and the streams of a file, the sound of a file, and a cut |
| `models/transcript.py` | The lines of a transcript, and how two parts join |

## The model

- The default is `gemini-helium`, and `--model` or `LMT_GEMINI_MODEL` selects another one.
  The default is a fixed name, because the service has no name that follows its newest general model.
  The names that end in `latest` are only in `v1beta`, so they do not work here.
- `lmt doctor` looks up the selected model with no generation request.
  While the default is in use, the check also names each general model that is not in `KNOWN_MODELS`.

## Requests

The toolkit sends REST requests to `v1` with `http.Client`, and it does not use the library of Google.
The library makes the start of each command slower, and it does its own retries with no message.

- The key goes only in the header `x-goog-api-key`, so no URL and no error message holds it.
- Each request has a time limit of 120 s, and `store: false`.
- A daily limit stops the command at once with exit code 5 and the code `daily_limit`, because a retry cannot help.
  The code of the error is `quota_exceeded`, or the body names a quota with `PerDay`.
  Another 429 gets the usual retries, apart from a refusal about money.
- A refusal about money, for a question or an upload, gives `request_refused` (4) with no retry, and the next step sends the user to the page that the message of the service names.
  A project with no credit gives 402, and a project at its spending cap gives 429.
  When the message names no page, the next step gives the billing page of AI Studio.
- A bad key gives `bad_key` (3), a model that does not exist gives `unknown_model` (2), and another refusal gives `request_refused` (4) with the message of the service.
- The result gives no token count, and the ledger has the tokens of each answer.
- When the answer is near to a published text, the service gives 400 with the code `recitation`, and the command gives `recitation` (4).
  The refusal is not the same each time.
  Of one reading of a novel, the service refused 176 s in 8 of 9 requests, 88 s in 1 of 6, and 44 s in 0 of 8.
  It gave a summary and a translation of the 176 s.
- An answer that stopped before its end gives a warning from `ask`.
  An answer with no text gives `no_answer_text` (4).

## The media

- The help of the two commands tells that the media goes to Google, and that the user permits the uploads one time, with the brief.
  `--dry-run` gives no next step, because that permission covers each upload.
- A URL must be a public YouTube video, which the service reads directly.
  The free tier takes 8 hours of YouTube video a day.
  Each form of a YouTube URL becomes `https://www.youtube.com/watch?v=<id>`.
- A second question about a file uses the same upload.
  `transcribe` sends only the sound, so it has its own upload of the file.
  `uploads.json` in the state folder keeps the name of the upload with the hash of the file for 47 hours, because the service deletes a file after 48.
  Before each use, the command asks if the service still has the file.
  A lock for each file makes a second command wait for the upload of the first.
- Audio in a format that the service does not take goes out as FLAC.
  Video in such a format stops the command, and the message gives the ffmpeg line, with the path of the ffmpeg that the toolkit uses.
- The service can fail to read the picture of a file in a format that it takes, and it gives no error.
  It did this with a DivX file in AVI of 9 minutes, and not with the first 8 seconds of the same file (checked 2026-12-22).
  In the static mode, the tokens of the media show it.
  A second of sound uses about 33 tokens, of a silent film about 70, and of a film with sound about 104.
  Between 20 and 50 a second, `ask` gives a warning with the ffmpeg line, which corrected this file.
  A lower count shows that the length in the file is wrong, so it gives no warning.
  In the mode `auto`, a low count is usual, so the command gives no warning there.
- A file of up to 2 GB goes out in full, also with a range.
- A file of more than 2 GB needs a range, and then only a cut of that range goes out.
  With no range, the command stops with `too_large` (2), and media that is too long for the model gives the same code.
  The cut has no new encoding, so a video starts at the key picture before the range.
- A video with no range uses the mode `auto`, where the model loads only the parts that it needs.
  The request must name this mode: with no mode, the service loads the full video.
- A range uses the static mode, because offsets work only there.
  `--high-detail` also uses it, and then the model loads the full range or the full video.
- The times in an answer count from the start of the full media, also with offsets.
  A note with the range tells this to the model.
  With no note, the model gave the time of a word in a sound file from the start of the range in 2 of 4 calls, and with the note in 0 of 8 (checked 2026-12-25).
  For a cut, a note tells the model where the cut starts, and the length of the cut gives that time.
- `--dry-run` sends nothing, and gives the tokens and the cost from the length: 30 tokens for each second of audio, 100 of video, and 310 with `--high-detail`.
  For a video in the mode `auto`, the number is at most 85,000.

## Several sources in one question

`lmt ask QUESTION --source SOURCE[@START-END]...` asks one question about at most 10 sources.
`lmt ask SOURCE QUESTION` is the form for one source, with `--start` and `--end`.

- A source is a file or the address of a YouTube video, and one question can have files, sound and addresses together.
- The option can repeat, and it takes a list with commas.
  A value that names an existing file is one source, because a file name can have a comma.
- Two times after the last `@` are the range of the source.
  Each other `@` is a part of the name, and the full text of an existing file has no range.
  An address with another text after an `@` at its end stops the command with `invalid_input`.
  Otherwise the service would read the full video, because YouTube ignores such an end.
  `--start` and `--end` do not go with `--source` (`invalid_input`), because one range for all sources would hide which source it cuts.
- `--high-detail` is for each video of the question.
- The sources have the names `source 1`, `source 2` and so on, in the order of the command line.
  In the request, the name stands before its source, with the note on its range.
  The instruction tells the model to give each time with the name of its source.
- The result has `sources` in place of the fields of one source, also when `--source` comes one time.
  Each row has `name`, `source`, `kind`, `duration` and `range`, and the plain text repeats each name with its source.
- An error about one source names it.
  When an upload fails after another one, `not_done` names the files that the service already has.
- The service gives one count of tokens for all sources.
  The warning about a missing picture thus needs a film file with sound as each source, with a range or `--high-detail`.
  It comes when the mean count is near that of the sound alone, and it cannot tell which film has the problem.
  A missing picture in one film of several can also give no warning.

The limits of one request, for `gemini-helium`:

| Sources | The documentation | The calls of 2026-12-25 |
| --- | --- | --- |
| YouTube addresses | At most 10 videos, in the part about YouTube addresses | The service took 22 parts of 6 videos |
| Uploaded videos | No number | It took 22, and it took 60 |
| Sound files | No number | It took 22 |
| Uploaded videos, sound files and YouTube addresses together | No number | It took 12, with 4 of each kind |

- The command stops at more than 10 sources with `too_many_sources` (2) before it reads a file.
  10 is the only number that the documentation gives, and it can start to apply at any time.
  The limit is the same for sound, so that there is one rule.
- The answers named the correct colour or sound for each one of 22 uploads.
  With 22 parts of 6 YouTube videos, the model counted 6 sources.
- Each video has its own mode, so `auto` and the static mode go together in one request.
- All sources together must fit into the 1,048,576 tokens of the model, or the command stops with `too_large`.

## Transcripts

- The command sends only the sound: a FLAC file with one channel, or the audio layer of a YouTube video.
  The FLAC file has the sound of the full file, also with a range.
  When the sound of a film starts after the picture, the file starts with silence of that length, so each time agrees with the film.
- A part has the length `--part`, which is `10:00` by default and at least `1:00`, and the next part starts 5 s before the end of the part.
  A rest of up to half a part goes with the part before it.
  `transcript.join` removes the lines that two parts share.
- The length of a YouTube video is unknown to the command, so it needs `--end`.
- The requests are 13 s apart, which stays below 5 in each minute.
- After each part, the command writes the file again and keeps the part in `transcripts/` of the state folder.
  When this folder cannot be written, the command still writes the file, and it stops with `not_writable`, because a new run would pay again for the part.
  When it stops at a limit or an error, the same command continues with the part that has no answer.
  A command never skips a part, because a reader cannot see the gap.
  The state folder gets each part before the file, so a file that cannot be written (`not_writable`, 2) loses no paid part.
  A path of `--out` that cannot be written stops the command before the first request (`not_writable`, 2).
- An answer that stopped before its end gives `part_not_complete` (4), and a smaller `--part` corrects it.
- After a `recitation` refusal, the same command often gets the same refusal.
  The message thus gives the range from the refused part to the end, with `--part 1:00`.
  The finished parts are not in this range, so the user does not pay for them again.
  When parts of 1 minute do not divide the refused part, the message says to try again, and then gives the ranges of two halves.
- The numbers of the speakers can change from one part to the next.

## The benchmark

The benchmark is the test for a new default model.
It is in `tests/toolkit/benchmark/`, and its `README.md` tells what each file holds.

`uv run task bench` asks each question with the code of `lmt ask`.
Then a fixed judge model marks each answer against the correct one.
It has no ledger, so no cost limit stops it.
The task needs `GEMINI_API_KEY`, it costs about 0.80 USD with the marks of the judge, and CI does not run it.

- `-- --model NAME` tests another model, and `-- --interval 0` is for a key with billing.
- The first run downloads the sources from their public sites.
  Wikimedia can refuse the file of the telephone clip with 429.
  The message then gives the path where you put the file that you got with a browser.
- `benchmark-results/<model>.json` holds each answer, its mark, its tokens and its cost.
  Git does not keep this folder.
- A run that stops continues with the same command, because it asks only the questions with no answer.
  To start again, delete the result file.
- The exit code is 1 when a score is below `required.json`.
  The output then gives each answer that is not `CORRECT`.
- The judge can be wrong, and the default judge also marks its own answers.
  Before you select a new default model, read each answer in the result file, also those with the mark `CORRECT`.
