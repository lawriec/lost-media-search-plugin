# 2026-12-21: research on Gemini for video

A research report for PRD 0002, from an agent that the design session started.
The text is word for word, apart from the format and the name of one network.
A path under `/tmp` names a temporary folder that does not exist now.
PRD 0002 holds the decisions that are in force.

## Video research: send video to Gemini or use contact sheets, and which model

**Answers:**

- **Question 1:** Use Gemini as the default video route.
  Keep contact sheets for a small number of jobs.
  For most jobs a Gemini call costs less money than Claude reading sheets, it hears the sound, and it uses none of the host model's context.
  Sheets are better for small text that the agent must check itself, for privacy, and for work when the free-tier limit is used up.
- **Question 2:** Make `gemini-helium` the default.
  Use Flash-Lite for bulk scans.
  Step up to Carbon only when a hard question fails on Helium at high resolution.

Gemini facts are from the Google AI Studio docs, read on 2026-12-21.
Claude facts are from platform.claude.com.

### Models (paid Standard tier, USD per 1M tokens)

| Model | Free tier | Input | Output (with thinking) | Cache read | Notes |
|---|---|---|---|---|---|
| `gemini-helium` | yes (you measured 20 requests a day) | 1.50 | 7.50 | 0.075, implicit only | "Default general-purpose". Video processing defaults to auto. |
| `gemini-4-hydrogen` | yes | 1.50 | 7.50 | 0.075 | Stable. "Everyday coding and agentic workflows". The docs do not compare it with Helium. |
| `gemini-4-neon` | no | 3.00 | 15.00 | 0.15 | "Frontier-level" |
| `gemini-4-carbon` | no | 4.00 | 20.00 | 0.20 | "Strongest", "multimodal precision" |
| `gemini-3.1-pro-preview` | no | 2.00 (4.00 above 200k) | 12/18 | 0.20 | Preview. A generation older. |
| `gemini-3.5-flash-lite` | yes | 0.30 (audio the same) | 2.50 | 0.03 | Stable. The cheapest current model for agentic video. |
| `gemini-3.1-flash-lite` / `gemini-2.5-flash-lite` | yes | 0.25 (audio 0.50) / 0.10 (audio 0.30) | 1.50 / 0.40 | | older |
| `gemini-omni-1.2-flash` | no | | | | It **generates** video. It does not read video. Do not use it for this. |

Sources: <https://aistudio.google.com/docs/pricing>, <https://aistudio.google.com/docs/models>, /docs/models/gemini-helium, /docs/models/gemini-4-hydrogen, /docs/models/gemini-3.5-flash-lite, /docs/gemini-4

- **Quality:** no page gives video or audio quality numbers for any model.
- **"latest" aliases:** the general docs describe them (for example `gemini-flash-latest`), but no model page lists one for these models.
  Pin explicit IDs.
- **Price change on 2027-01-12:** a cache write on a Gemini 4 model will cost 1.25× the input price.

### Video facts

Source: <https://aistudio.google.com/docs/video-understanding> unless noted.

- **Tokens per frame:** at low or medium (the default) resolution a frame is 70 tokens, and at high it is 280 (<https://aistudio.google.com/docs/media-resolution>).
  The video page gives 66 and 258, so the docs disagree.
  - **Audio:** the docs say 25 or 32 tokens per second.
    **Your Helium audio run measured 30.0 tokens per second.**
  - So static mode costs about 100 tokens per second at low resolution and about 310 at high.
- **Frame sampling:** 1 frame per second by default.
  You can set `fps` from above 0 up to 24, in static mode only.
- **Clipping:** `start_offset` and `end_offset` (for example `"1200s"`), in static mode only.
- **Layers:** `content_layers` can be frames, audio or transcript, in static mode only.
- **Agentic mode:** the model moves along the timeline and loads only the frames, audio or transcript that it needs.
  - It uses "up to 88% fewer total tokens" on long videos, with about 7% better quality.
  - On short clips or broad questions it can use more tokens and start more slowly.
  - Auto mode (the Helium default) sends short videos to static and long videos to agentic.
    You cannot set fps or offsets in auto mode.
  - Auto needs google-genai 2.34.0 or later.
    REST calls and background requests fall back to static.
- **Maximum length:** 3 h at low resolution or 1 h at high, with a 1M-token context.
- **File size:** the Files API page says 2 GB per file, 20 GB per project and deletion after 48 h, at no cost (<https://aistudio.google.com/docs/files>).
  The video page says 20 GB paid and 2 GB free, so the docs disagree.
  Send a file inline only when the whole request is under 20 MB.
- **Caching:** for Gemini 4 models, implicit caching only, with no storage fee and a 24 h best-effort TTL.
  Put the video first so that it is the shared prefix (<https://aistudio.google.com/docs/caching>).
- **YouTube URLs:** preview, at no charge.
  Public videos only.
  Up to 8 h a day on the free tier and no limit on paid.
  Up to 10 videos per request.
- **Privacy:** on the free tier, Google uses the content to improve its products.
  On the paid tier it does not.

### Cost of the four jobs

These are estimates.
I assume 300 prompt tokens and 500 output tokens per answer, 15,000 output tokens for the transcript, and static processing.
Agentic mode can make (b) much cheaper.

Arithmetic, as one example: (a) Helium at low resolution = 600 s × 100 = 60,000 tokens, plus 300 for the prompt.
60,300 × $1.50/M = $0.090, plus 500 × $7.50/M = $0.004, so $0.094.

| Job | Helium | Carbon | 3.5 Flash-Lite |
|---|---|---|---|
| (a) 1 question, 10 min, low / high | $0.094 / $0.28 | $0.25 / $0.76 | $0.019 / $0.057 |
| (b) 10 questions, 60 min, low, no cache (10 × 360k) | $5.44 | $14.51 | $1.09 |
| (b) with implicit cache (1 full + 9 × 360k at the cache price) | $0.82 | $2.20 | $0.22 |
| (c) 50 × 5 min, low / high | $2.46 / $7.18 | $6.56 / $19.16 | $0.52 / $1.46 |
| (c) frames only at fps 0.2 (300 × 0.2 × 70 = 4.2k per video) | $0.52 | $1.40 | $0.13 |
| (d) 60 min audio transcript (108k in, 15k out) | $0.27 | $0.73 | $0.07 |

High resolution for 60 minutes is about 1.12M tokens.
That is more than the 1M context, so (b) needs low resolution, agentic mode or clipping.

On the free tier, (b) uses 10 of Helium's 20 daily requests, and (c) needs 2.5 days.

**Contact sheets that Claude reads.**
One sheet is 1280×1772 px, which is ⌈1280/28⌉×⌈1772/28⌉ = 46×64 = 2,944 tokens, or 184 per frame (<https://platform.claude.com/docs/en/build-with-claude/vision>).
Opus 5.5 input costs $4/M (cache write $5, cache read $0.20). Sonnet 5.5 costs $2/M (cache write $2.50, cache read $0.10) (<https://platform.claude.com/docs/en/about-claude/pricing>).

| Job | Every 5 s: tokens, Opus / Sonnet | Every 10 s: tokens, Opus / Sonnet |
|---|---|---|
| (a) | 8 sheets = 23,552: $0.10 / $0.05 | 4 sheets = 11,776: $0.06 / $0.03 |
| (b) no cache | 45 sheets = 132,480 each turn: $5.40 / $2.70 | 23 sheets = 67,712: $2.81 / $1.40 |
| (b) prompt cache | $1.00 / $0.50 | $0.56 / $0.28 |
| (c) | 200 sheets = 588,800: $2.86 / $1.43 | 100 sheets = 294,400: $1.68 / $0.84 |
| (d) | not possible (no sound) | not possible |

**The savings from sheets are small or negative.**

- A sheet frame costs 184 Claude tokens.
  A Gemini frame costs 70 tokens, and Helium's price per token is lower than Opus's.
- For job (c) at the same sampling rate (one frame each 5 s): Helium $0.52 against Opus sheets $2.86.
- Sheets only win on money for job (a), at 10 s against Gemini with sound.
- The larger cost is context.
  Job (b) puts 68k to 132k tokens into the host model and keeps them for each turn after.
  Users on a subscription pay that from their usage limit.

### What each route can and cannot do

| Need | Gemini low | Gemini high | Sheet tile | Full single frame |
|---|---|---|---|---|
| Small text or a corner logo | weak (the docs say use high for OCR) | good | good only for an SD source; a 1080p tile is shrunk about 6× | best |
| Sound and picture together | yes | yes | no (needs a transcript) | no |
| Exact times | MM:SS, accuracy not documented | same | known to the sample step (±2.5 to 5 s) | exact |
| Short events (2 to 4 s) | 1 fps catches them | same | 10 s misses them | only if you know the time |
| Privacy | upload to Google; free tier used for training | same | stays local | local |
| Free-tier limit | 20 requests a day | same | none | none |
| Very long files | 3 h (low), more with agentic | 1 h | any length, but context grows | any |
| Video only at a URL | YouTube direct, at no charge | same | the prototype opens URLs | yes |

**The test film shows the limits of sheets.**
The answers are in `claude_sheet_answers.md`, and I wrote the ground truth myself, so the bias is high.

- **10 s sheets:** 4.5/12.
  They missed the title card, the producer credit, the chalkboard and the EXIT sign.
  They read the bus plate as "42" (the plate shows "62").
  They counted one explosion where there are two.
- **5 s sheets:** 11/12.
- **Both sets missed "THE END" and "TELEVISION RIGHTS RESERVED".**
  The sampler leaves the last seconds of the file with no tile, so the tool must always add a tile at the end of the file.

### Recommendation

- **Question 1:** make Gemini the main video route.
  - Use auto/agentic mode for long videos and many questions.
  - Use static mode with `fps` and offsets for scans.
  - Use high resolution for questions about text or logos.
- Keep a small local frame tool, without a separate "video reader" stage, for these jobs:
  - single full-size frames at exact times, so that Claude can check a Gemini claim.
    This is cheap and fixes Gemini's undocumented timestamp accuracy.
  - a sheet for a quick look when the Gemini quota is used up or the user does not want an upload.
- **Question 2:**
  - **Default:** `gemini-helium`.
    It is on the free tier, it got 19/19 in the audio test, and it supports agentic video.
  - **Bulk scans:** `gemini-3.5-flash-lite`, about 5× cheaper.
  - **Hard questions:** `gemini-4-carbon`, about 2.7× Helium, only after a Helium answer at high resolution fails or contradicts a frame.
  - Neon is between the two and has no clear role.
    Do not use 3.1 Pro (preview, older).
    The benchmark must decide this with real results.

### How to run the test

```text
cd /tmp/claude-1000/s/061605493989/scratchpad/gemini-video
uv run gemini_video_bench.py --dry-run
export GEMINI_API_KEY=...
uv run gemini_video_bench.py --out helium_default.json                  # 12 requests
uv run gemini_video_bench.py --media-resolution high --out helium_high.json
uv run gemini_video_bench.py --processing static --fps 0.2 --out helium_s02.json
uv run gemini_video_bench.py --model gemini-3.5-flash-lite --out fl.json
```

The 20-a-day free limit allows one Helium run plus 8 more questions a day.

- **Robustness:** the script keeps `gemini_bench.py`'s request code: 120 s time limit, one SDK attempt and its own visible retries.
  It saves after each answer, stops when a request gets no answer (exit code 1), and resumes when you run the same command again.
- **Usage:** it records each request's usage (input, cached, thought and tool-use tokens) and an estimated paid price.
- **Settings:** a resume refuses an output file that holds other settings.
  The resolution field is `resolution`, which matches the SDK's `VideoContent` type (google-genai 3.12.0).
- **Tests:** I tested the dry run, the missing-key path, and a fake client (retry, stop, resume, price).
  I made **no real API call**.

### What I could not check

- Any real Gemini answer, token count or cache hit for video.
- Agentic-mode cost on this film.
- Whether `temperature` is ignored.
- The 66/258 against 70/280 tokens per frame, and the 25/32 against 30 tokens per second for audio.
- The real file size limit.
- How Helium and Hydrogen differ.
- Gemini's timestamp accuracy.
- That the film has no mushroom cloud anywhere.
  I checked every 5 s and at 1 fps in several parts, not at every frame.

Files are in /tmp/claude-1000/s/061605493989/scratchpad/gemini-video:

- gemini_video_bench.py
- video_bench.json
- claude_sheet_answers.md
- s5/ and s10/ (the sheets)
- f1/ (one frame per second)
