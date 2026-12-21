# The model service

The commands `lmt ask` and `lmt transcribe` send audio and video to the Gemini API of Google.
`docs/toolkit.md` tells how the toolkit works: the start command, the output contract, the shared core and the tests.
This file tells how the two commands use the service, and how the benchmark tests a model.

| Module | Role |
| --- | --- |
| `commands/gemini.py` | The options and the results of the two commands |
| `services/gemini.py` | One question, and the doctor checks of the key and the model |
| `services/transcription.py` | The parts of a transcript, the resume and the file |
| `services/media_source.py` | A file or a YouTube URL: its type, its length, its range and its tokens |
| `services/model_service.py` | The calls of the service: upload, question, lookup and errors |
| `client/ffmpeg.py` | The length and the streams of a file, the sound of a file, and a cut |
| `models/transcript.py` | The lines of a transcript, and how two parts join |

## The model

- The default is `gemini-helium`, and `--model` or `LMT_GEMINI_MODEL` selects another one.
  The default is a fixed name, because each new default model must pass the benchmark first.
- `lmt doctor` looks up the selected model with no generation request.
  While the default is in use, the check also names each general model that is not in `KNOWN_MODELS`.

## Requests

The toolkit sends REST requests to `v1` with `http.Client`, and it does not use the library of Google.
The library makes the start of each command slower, and it does its own retries with no message.

- The key goes only in the header `x-goog-api-key`, so no URL and no error message holds it.
- Each request has a time limit of 120 s, and `store: false`.
- A daily limit stops the command at once with exit code 5 and the code `daily_limit`, because a retry cannot help.
  The code of the error is `quota_exceeded`, or the body names a quota with `PerDay`.
  Another 429 gets the usual retries.
- A bad key gives `bad_key` (3), a model that does not exist gives `unknown_model` (2), and another refusal gives `request_refused` (4) with the message of the service.
- An answer that stopped before its end gives a warning from `ask`.
  An answer with no text gives `no_answer_text` (4).

## The media

- A URL must be a public YouTube video, which the service reads directly.
  Each form of a YouTube URL becomes `https://www.youtube.com/watch?v=<id>`.
- A file goes to the service one time.
  `uploads.json` in the state folder keeps the name of the upload with the hash of the file for 47 hours, because the service deletes a file after 48.
  Before each use, the command asks if the service still has the file.
- Audio in a format that the service does not take goes out as FLAC.
  Video in such a format stops the command, and the message gives the ffmpeg line.
- A file of more than 2 GB needs `--start` and `--end`, and then only a cut of that range goes out.
  The cut has no new encoding, so a video can start some seconds early.
- A video with no range uses the mode `auto`, where the model loads only the parts that it needs.
  The request must name this mode: with no mode, the service loads the full video.
- A range uses the static mode, because offsets work only there.
- The times in an answer count from the start of the full media, also with offsets.
  For a cut, the instruction tells the model where the cut starts.
- `--dry-run` sends nothing, and gives the tokens from the length: 30 for each second of audio, 100 of video, and 310 with `--high-detail`.
  It is the upper limit for a video in the mode `auto`.

## Transcripts

- The command sends only the sound: a FLAC file with one channel, or the audio layer of a YouTube video.
- A part has `--part-minutes`, with 10 as the default, and the next part starts 5 s before the end of the part.
  A rest of up to half a part goes with the part before it.
  `transcript.join` removes the lines that two parts share.
- The length of a YouTube video is unknown to the command, so it needs `--end`.
- The requests are 13 s apart, which stays below 5 in each minute.
- After each part, the command writes the file again and keeps the part in `transcripts/` of the state folder.
  When it stops at a limit or an error, the same command continues with the next part.
  A command never skips a part, because a reader cannot see the gap.
- An answer that stopped before its end gives `part_not_complete` (4), and a smaller `--part-minutes` corrects it.
- The numbers of the speakers can change from one part to the next.

## The benchmark

The benchmark is the test for a new default model.
It is in `toolkit-tests/tests/benchmark/`, and its `README.md` tells what each file holds.

`uv run task bench` asks each question with the code of `lmt ask`.
Then a fixed judge model marks each answer against the correct one.
The task needs `GEMINI_API_KEY`, it costs about COST, and CI does not run it.

- `-- --model NAME` tests another model, and `-- --interval 0` is for a key with billing.
- The first run downloads the sources from their public sites.
- `toolkit-tests/benchmark-results/<model>.json` holds each answer, its mark, its tokens and its cost.
  Git does not keep this folder.
- A run that stops continues with the same command, because it asks only the questions with no answer.
  To start again, delete the result file.
- The exit code is 1 when a score is below `required.json`.
  The output then gives each answer that is not `CORRECT`, for a person to check, because the judge can be wrong.
