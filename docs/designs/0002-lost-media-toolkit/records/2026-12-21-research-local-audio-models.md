# 2026-12-21: research on local audio models

A research report for PRD 0002, from an agent that the design session started.
The text is word for word, apart from the format and the name of one network.
A path under `/tmp` names a temporary folder that does not exist now.
PRD 0002 holds the decisions that are in force.

## Audio round 2: findings

**Short answer:** Yes, small local audio models now run on an ordinary CPU, and the best ones answer speech questions well.
They are unreliable for non-speech sounds: they invent applause, instruments and the names of pieces.
The torch-free report pipeline, where Claude reads a report and the spectrogram pictures, scored highest on the benchmark, and its install is the smallest.
Music identification needs a fingerprint database.
No local model can do it.

All files are in `/tmp/claude-1000/s/061605493989/scratchpad/audio2/`:

- `scripts/audio_report.py` is the pipeline.
- `scripts/run_alm.py` asks the questions through llama-server.
- `scripts/bench.json` holds the questions and the ground truth.
- `out/alm_*.json` holds the raw answers and timings for each model.
- `out/pipe/` holds the pipeline reports and pictures.
- `out/pipeline_answers.md` holds my answers from the reports.

I deleted the large models and the environments after the tests.
Total download was about 17 GB.

### 1. Survey (late 2026, CPU with 16 GB RAM)

| Model | Disk (Q4 + projector) | Runtime | Licence | Max audio | uv level | Tested |
|---|---|---|---|---|---|---|
| LFM3-Audio-2B (Liquid, new) | 1.1 + 0.3 GB | llama.cpp ≥ b11960; also Ollama and Llama.app | LFM Open v1.0: free below USD 10M yearly revenue | 32k-token context; 150 s worked | 3 (release binary) | Yes |
| LFM3-Omni-2B | 1.1 + 0.3–0.5 GB | llama.cpp | LFM Open | same | 3 | No |
| Qwen2.5-Omni-3B | 2.1 + 1.5 GB | llama.cpp | Qwen *Research* (non-commercial) | not stated | 3 | Yes |
| Qwen2.5-Omni-7B | 4.7 + 1.5 GB | llama.cpp | Apache-2.0 | not stated | 3 | No (download budget) |
| Qwen3-Omni-30B-A3B | about 18 GB | llama.cpp | Apache-2.0 | – | 3 | No: too large for 16 GB |
| Qwen3.5-Omni | – | API only (no open weights found) | – | – | – | – |
| Voxtral Mini 3B 2507 | 2.5 + 0.7 GB | llama.cpp | Apache-2.0 | 40 min | 3 | Yes |
| Gemma 4 E4B (E2B in round 1) | 4.6 + 0.6 GB | llama.cpp, ONNX | Apache-2.0 | **30 s** (longer audio is cut) | 3 | Yes |
| Ultravox 0.5 1B | 0.8 + 1.4 GB | llama.cpp | MIT + Llama | – | 3 | No |
| Phi-4-multimodal 5.6B | about 5 GB int4 | transformers; onnxruntime-genai (no CPU ONNX build is published) | MIT | – | 1 in principle | No |
| MiDashengLM-7B (good audio captions) | 16 GB bf16 | transformers only, no GGUF | Apache-2.0 | – | 1 (torch) | No: not CPU-practical |
| Audio Flamingo 3 / Kimi-Audio / Step-Audio 2 mini | 7–8B | transformers, GPU | AF3 is non-commercial | – | – | No |
| Samsone (99–356M), Mizar (159M) | tiny | research code, Sept 2026 | – | – | – | No |

### 2. Benchmark

There are 7 clips of 30–45 s from public-domain or CC0 sources:

1. LibriVox English speech
2. Musopen Chopin Fantaisie-Impromptu, solo piano
3. Duck and Cover (1951): the "Bert the Turtle" song
4. Duck and Cover: narration over music
5. The Beverly Hillbillies: dialogue, laugh track, banjo bridge
6. LibriVox Japanese speech (Soseki)
7. Commons telephone recording: pick-up, dial tone, DTMF dialling, ringback

There are 4 questions for each clip, 28 in total.
Marks: C = correct, P = partly, W = wrong.
All runs used llama.cpp b13563 on CPU with 6 threads, temperature 0 and reasoning off.

| Clip | LFM3-Audio-2B | Qwen2.5-Omni-3B | Gemma 4 E4B | Voxtral Mini | Pipeline |
|---|---|---|---|---|---|
| 1 speech | C C P C | C C C C | W P P C | W P P C | C C C C |
| 2 piano | C P C W | C P P W | C W W W | W P P W | C P C W |
| 3 song | C C C P | C C C C | C P P C | C C P C | C C C P |
| 4 speech over music | C C C C | P C C C | C C C C | W C C C | C C C C |
| 5 laughter | C C C C | P P C C | P W C P | W W C W | C C C C |
| 6 Japanese | C W C C | C C C C | C W C C | C W C P | C C C C |
| 7 telephone | W C C C | P C C P | P W W C | W W C C | P C C C (C with the zoom picture) |
| **C / P / W** | 22 / 3 / 3 | 20 / 7 / 1 | 13 / 7 / 8 | 12 / 6 / 10 | 24 / 3 / 1 (25 / 2 / 1 with zoom) |

**False-premise probes** (6 questions about things that are not in the clip):

- LFM3 scored 1 C, 1 P, 4 W. It invented a singer ("a Christmas carol"), applause, a piano where the music is plucked strings, and "one" ring where there are 5.
- The pipeline answered all 6 correctly with the zoom picture.

**Typical model errors:**

- Gemma and Voxtral said there was music in plain speech.
- Voxtral refused ("I can't listen to audio") in 5 of 28 answers.
  This is not a prompt-cache fault: a run with the cache off gave the same refusals.
- Qwen named the piano piece "La campanella" by Liszt, and LFM3 named it "Rite of Spring".
  Both are wrong and confident.

**Speed and memory on CPU** (i7-8750H):

| | Disk | RAM | Time per answer |
|---|---|---|---|
| LFM3-Audio-2B | 1.4 GB | 2.7 GB | about 5 s, audio encoding included; 150 s clip: about 25 s. GPU note (Vulkan build, GTX 1060): 1.1–1.7 s |
| Qwen2.5-Omni-3B | 3.6 GB | 5.5 GB | first question on a clip 25–46 s; follow-ups about 3 s (prompt cache) |
| Gemma 4 E4B | 5.1 GB | not measured | first question 18–27 s; follow-ups 2–7 s |
| Voxtral Mini | 3.2 GB | not measured | first question 20–58 s; 40–60 s each without the cache |
| Pipeline | about 1.1 GB | about 1 GB peak | 4–9 s for each 30–45 s clip, then Claude reads the report |

The pipeline install is about 1.1 GB with no torch: a 528 MB venv, Whisper small 464 MB, and the CED tagger at 10 MB (mini) or 86 MB (base).

### 3. The pipeline

**Contents:**

- Whisper transcript with times and the language.
- A tagger timeline in 2 s windows, plus segments for speech, music, laughter and other key classes.
- Signal facts: format, levels, cutoff estimate, 50/60 Hz hum, silence and clipping.
- Two spectrogram pictures: the full band, and a 0–4 kHz zoom.

**Lightest tagger:** `mispeech/ced-base` or `ced-mini` (Apache-2.0).
The official ONNX file takes the raw waveform, so the only runtime is onnxruntime plus numpy.
CED-mini found the laughter and the dialling as well as CED-base did.
A torch AST environment for comparison was 1.1 GB.

**Problems I found:**

- faster-whisper 1.2.1 cannot decode files with PyAV 19.1 (`metadata_errors` TypeError).
  The fix is to decode with imageio-ffmpeg and pass the array.
- The cutoff estimate is crude.
  A 15.7 kHz TV line-whine and the natural high-frequency roll-off of piano confuse it, so the pictures must carry that information.
- The laughter showed only below the 0.3 segment threshold ("Snicker" 0.42 in the timeline).
  The report should also list weak hits for rare classes.
- The full-band picture hid the ringback tones.
  The 0–4 kHz zoom showed them.
- Whisper small missed most of the sung lyrics.
  Large-v3-turbo got them, but it is slower.

**Bias:** I wrote both the ground truth and the pipeline answers.
Treat the pipeline score as an upper bound.

### 4. Music recognition (official routes only)

**AcoustID:**

- The terms say to register an application key and "ship it with your application".
  The service is free for non-commercial and open-source use, at 3 requests a second at most.
- **From 1 January 2027 every lookup also needs a user key** (error 21 `user_key_required`).
  Each user then needs an AcoustID account (sign in with MusicBrainz, Google or an email link) and must approve the app through acoustid.org/link with a short code.
- I did not register a key.
  With the documented example key, which is only for trying the service and stops working after a few days:
  - Whole files matched: "In the Mood" by Glenn Miller (score 0.97), and the Musopen Chopin, which matched down to the pianist, Frank Lévy (0.999).
  - 30–40 s excerpts returned no result.
    AcoustID identifies whole files, not excerpts.
- **Fingerprint with uv only:**
  - No PyPI wheel carries fpcalc or libchromaprint. pyacoustid needs one of them, and pychromaprint is a source package only.
  - Only the Linux x86_64 imageio-ffmpeg build has the `chromaprint` muxer.
    Its fingerprint was identical to the fpcalc output.
  - The Windows, macOS and Linux arm64 builds do not have it.
  - Chromaprint v1.6.2 (Oct 2026) publishes fpcalc binaries of 1.3–2.7 MB for all platforms (level 3).

**AudD:**

- Official API.
  The `test` token gives 10 requests a day with no account.
  After signup there are 300 free requests in 14 days, with no card.
- It identified 20 s excerpts of "In the Mood" and the Chopin.
  It found nothing for the Beverly Hillbillies incidental music.

**Others:**

- ACRCloud: 14-day trial with an account, then you pay for use.
  Not tested.
- ShazamKit: needs an Apple developer account and tokens, and is built for Apple apps.
  It does not suit a cross-platform CLI.
  I did not check this again this session.
- MusicBrainz: after a match, look up the MBID with no key, at 1 request a second, with a User-Agent.

**What a local model can do:** describe the music, partly correctly (instruments are often wrong).
It cannot identify a recording, and it invents names of pieces with confidence.
Identification needs a fingerprint database.

### 5. Recommendation

- **Baseline:** the report pipeline.
  It uses only PyPI wheels (faster-whisper small int8, onnxruntime with CED-mini or CED-base, imageio-ffmpeg), about 1.1 GB, 4–9 s for each clip on CPU and no torch.
  It gave the best accuracy and it fails honestly: "cannot tell" rather than an invented answer.
  It also lets the host model use its own knowledge.
  For example, the names "Pearl" and "Uncle Jed" in the transcript pointed to The Beverly Hillbillies.
- **Optional extra:**
  - LFM3-Audio-2B through the llama.cpp release binary, off by default.
    It is fast (about 5 s) and good on speech questions, but it is unsafe on non-speech questions and on identification.
    It is a fallback for offline use or for a host that cannot read images, not a source of truth.
  - Music identification: AudD (`AUDD_API_TOKEN`) for excerpts.
    AcoustID with fpcalc for whole files, if the maintainer registers an application key and users accept a per-user key from 2027.
- **Leave out:**
  - Qwen2.5-Omni-3B: research-only licence, and slow on the first question.
  - Voxtral Mini and Gemma 4 E4B as audio-question tools: weak on non-speech, and Gemma has a 30 s limit.
  - CLAP, and torch-based AST.
  - Unofficial Shazam clients.
- **Still needs a hosted model such as Gemini** (not tested here):
  - Counting events and fine timbre or instrument detail.
  - Production era or style from the sound alone.
  - Whether two clips have the same voice, and emotion.
  - Sung lyrics in dense mixes, and overlapping speech.
  - Holistic questions about recordings longer than a few minutes.

### What I did not test, and confidence

**Not tested:**

- Qwen2.5-Omni-7B, LFM3-Omni, Ultravox, Phi-4-multimodal, MiDashengLM, Audio Flamingo 3, and any 12B or larger model.
- Gemini, as a comparison.
- Windows and macOS runs.
- Real noisy lost-media clips.
- ACRCloud and ShazamKit.

**Limits of the benchmark:**

- The laughter times come from two taggers plus the spectrogram, not from a human label.
- With only 28 questions, each score can move by 1–2 answers.

**Confidence:**

- High: the ranking "pipeline ≥ LFM3 ≈ Qwen-3B > Gemma E4B ≈ Voxtral", and the music-identification facts.
- Medium: the exact percentages.
