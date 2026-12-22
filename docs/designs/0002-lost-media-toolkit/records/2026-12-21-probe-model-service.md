# 2026-12-21: facts about the model service from the build

The build of `lmt ask` and `lmt transcribe` sent these requests to the Gemini API, with a key and with `curl` or `httpx`.
Each fact is from an answer of the service on 2026-12-21, unless the text says otherwise.

## The default model

The question was: does Google offer a name that follows its newest model?

- `v1`, the stable API, has no name with `latest`: a lookup gives 404.
- `v1beta` has `gemini-flash-latest`, `gemini-pro-latest` and `gemini-flash-lite-latest`.
  `gemini-3.8-flash` answers a request for `gemini-flash-latest`, and that model is older than `gemini-helium`.
- A lookup of such a name does not show its target.
  Only the field `model` of an answer shows it, and that needs a generation request.
- There is no `gemini-helium-latest`.
  The docs of Google call `gemini-helium` the default general-purpose model and a stable name, and stable models usually do not change.

So no name follows the general tier, and the rule of the PRD keeps the fixed default `gemini-helium`.
`lmt doctor` names each general model that the toolkit does not know.

## Requests

- A REST request about a video with no `processing` loads the full video in static mode: 56,664 input tokens and 0.086 USD for one question about a film of 9 minutes.
  With `"processing": "auto"`, the model loads only the parts that it needs.
- `start_offset` and `end_offset` work in static mode on an uploaded audio file, on an uploaded video and on a YouTube URL.
  An end after the end of the media is cut to it.
  A start after the end gives 400 `invalid_request`.
- With offsets, the times in the answer count from the start of the full media, for audio and for video.
- `content_layers: ["audio"]` on a YouTube URL sends only the sound: 300 tokens for 10 s.
- One second of audio is about 30 tokens, one second of video about 100, and one second with high detail about 310.
- Prices of `gemini-helium` for one million tokens: input 1.50 USD, output and thought 7.50 USD, cached input 0.075 USD.
- Matroska (`video/x-matroska`) works, and the docs do not list it.

## Files

- An upload is a request for an address, then the bytes to that address.
  A video of 57 MB was `PROCESSING` for 17 s.
- A file that does not exist, or that was deleted, gives 403 and not 404.

## Errors

- A key that is not correct gives 400 with the reason `API_KEY_INVALID`, and a model that does not exist gives 404.
- The docs name the error code `quota_exceeded` for the daily limit, and `rate_limit_exceeded` and `too_many_requests` for a short limit.
  The older form of the body has `RESOURCE_EXHAUSTED` with a `quotaId` that contains `PerDay`.
  No request of the build got a 429, so these forms are from the docs.

## The Google library

`google-genai` added 1.1 s to the start of each `lmt` command.
It also does its own retries with no message.
The toolkit needs five calls, so it sends them with its own HTTP client.

## The transcript

- Parts of 130 s of the film "Duck and Cover" gave a correct text with correct speakers.
- Two minutes of speech gave about 680 output tokens and 1,300 thought tokens.
  So a part of 10 minutes stays far below the output limit of 65,536 tokens.
- The numbers of the speakers can change from one part to the next.
- The full film "Duck and Cover" (9:15) in one part took 24 s: 17,908 input tokens and 5,170 output and thought tokens, which cost 0.066 USD.
  This is about 0.43 USD for one hour of speech.

## A question in high detail

A question about the seconds 44 to 52 of the film in high detail used 2,564 input tokens and 718 output and thought tokens, which cost 0.009 USD.

## The benchmark run

`uv run task bench` ran the benchmark on 2026-12-21 with `gemini-helium`, and `gemini-helium` was also the judge.
A person's check was not possible, so the build agent read each answer against its correct answer, and agreed with each mark.

| Questions | Correct | Cost of one question in USD | Mean | Slowest answer |
| --- | --- | --- | --- | --- |
| Audio | 28 of 28 | 0.003 to 0.016 | 0.005 | 13 s |
| False questions | 6 of 6 | 0.004 to 0.010 | 0.005 | 11 s |
| Video | 12 of 12 | 0.019 to 0.088 | 0.039 | 42 s |

The questions cost 0.63 USD and the marks 0.16 USD.
The most expensive video question asks for a thing that the film does not show, so the model loaded much more of the film.

Six of the seven sources came from their public sites.
Wikimedia gave 429 for `Telephone.ogg` in each of two runs, some minutes apart, to the client name `lost-media-toolkit/1.2.1`.
The run then used the copy of the file that the design session had.
The seconds 200 to 230 of the laughter clip come from a comparison of the loudness curve of the old clip with the episode (correlation 0.97).
