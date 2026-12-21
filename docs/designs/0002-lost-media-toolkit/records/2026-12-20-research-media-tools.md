# 2026-12-20: research on the tools for audio and video

A research report for PRD 0002, from an agent that the design session started.
The text is word for word, apart from the format and the name of one network.
A path under `/tmp` names a temporary folder that does not exist now.
PRD 0002 holds the decisions that are in force.

## Media tooling research for lost-media-search, 2026-12-20

I ran all tests on this machine with system ffmpeg hidden from PATH.
I used only `uv` (`uv run --with …`).
Clips: "Duck and Cover" (1951, archive.org, a song followed by narration), a LibriVox Japanese reading (Natsume Sōseki), Glenn Miller's "In the Mood" from a 78 rpm transfer (archive.org), and a 1.7 GB MPEG-2 NTSC sitcom file (Beverly Hillbillies, archive.org) as an interlaced/huge/URL case.

### 1. Results

| Capability | Best option | Level | Size | Speed (CPU, i7-8750H) | Tested result |
|---|---|---|---|---|---|
| ffmpeg CLI | `imageio-ffmpeg` 0.8.2 | 1–2 | ~75–100 MB wheel | n/a | ffmpeg 9.0.2 on Linux. Wheels exist for Linux x64/arm64, macOS Intel and ARM, and Windows x64/arm64. https works. It opened RealMedia, which PyAV failed on. **It has no ffprobe.** The Linux build has `-f chromaprint`; the macOS and Windows builds do not. |
| Probe and frame decode in Python | `av` (PyAV) 19.1 | 1–2 | ~40 MB | 9 min video sheeted in 2–9 s | Good for probing and frames on all platforms. **https fails** ("Peer certificate failed verification") until you pass `ca_file=certifi.where()`. It could not demux a SureStream RealMedia file. |
| ffprobe as a binary | `static-ffmpeg` 3.0 | 3 in practice | 393 MB, fetched at first run from a GitHub repo | n/a | Works (ffmpeg + ffprobe 8.0.1, 5 platforms). Single maintainer. The fetch can be blocked in a sandbox. `ffmpeg-binaries` carries ffprobe 6.0 (2023) and has no ARM Linux build. Not needed: PyAV or `ffmpeg -i` covers probing. |
| Transcription, multilingual | `faster-whisper` 1.2.1 | 1 + HF model | small 0.46 GB / large-v3-turbo 1.6 GB | small: RTF 0.12 (EN), 0.17 (JA). turbo: RTF ~0.6 (other jobs ran at the same time) | Language detection correct (en 0.99, ja 0.99), segment timestamps. turbo got Japanese nearly perfect (夏目漱石); small made name errors. **Breaks with av 19**: pin `av<19`. **With `vad_filter=True` the song lyrics are lost; without VAD, small transcribed the jingle correctly.** |
| Transcription, EU languages, fast | `onnx-asr` + Parakeet TDT 0.6b v3 | 1 + HF model | fp32 2.5 GB (int8 0.65 GB) | fp32 RTF ~0.08–0.15 | fp32 was excellent on English, with good punctuation. **int8 gave garbage** on this AVX2-only CPU (3 onnxruntime versions, 3 onnx-asr versions). Input must be WAV. No Japanese. |
| Audio events | AST AudioSet tagger (`MIT/ast-finetuned-audioset…`) via transformers + CPU torch | 1 + HF model | ~350 MB + torch | RTF 0.19 (5 s windows) | Useful. It found Music for the song at 0–30 s, music+speech for the narration over a music bed, and the music bridge in the sitcom at 90–105 s. Laughter showed only as weak "Snicker/Chuckle". |
| Zero-shot audio | CLAP (`laion/clap-htsat-unfused`) | 1 + HF model | ~600 MB | similar | **Not reliable.** It gave "a laugh track" 0.7–0.95 to almost every dialogue window and to the cartoon song. It did find the music bridge. |
| Audio LLM | Gemma 4 E2B Q4_0 + mmproj via llama.cpp `llama-mtmd-cli` | 3 (release binary) | 2.7 + 0.5 GB, ~4 GB RAM | 50–63 s per 30 s clip (RTF ~2) | **Poor for non-speech.** It works as ASR plus text reasoning: "no music, no laughter" on a clip with a music bridge, and it inferred music only from the lyrics. It needs `--jinja`, and it thinks at length (mtmd-cli has no reasoning-off flag). |
| Music ID | `shazamio` 0.9 (Rust core wheels, all platforms) | 1 | small | ~2 s | It found "In the Mood – Glenn Miller" from 25 s of a 78 rpm transfer. On Duck and Cover it matched a DJ track that samples the film audio (a possible lead). It uses an unofficial, reverse-engineered API. |
| Music ID, open | AcoustID: imageio-ffmpeg `-f chromaprint` (Linux only) | 1 | n/a | instant | The fingerprint worked. The lookup needs an AcoustID client key. No PyPI package carries fpcalc (`pyacoustid` needs fpcalc or libchromaprint). |
| Contact sheets | My prototype `contact_sheet.py` (PyAV + Pillow, PEP 723) | 1 | n/a | 9 min file to 4 sheets in 1.8 s | Timestamped 4×4 sheets. Claude read title cards in them easily. About 100 image tokens per frame. |
| Scene cuts | ffmpeg `scdet` filter, or `scenedetect` 0.7.4 (PyAV backend) | 1 | n/a | scdet 3 s, PySceneDetect 9 s per 9 min | scdet found 99 cuts and missed the quick cuts in the animation. AdaptiveDetector found 144. |
| OCR | `rapidocr` 3.10 + onnxruntime | 1 (models are in the 26 MB wheel) | 26 MB | 0.8 s per frame | Read the title card 100% correctly. Also reads sheet labels. |

### 2. Recommended baseline (zero keys, only `uv`)

- **Video:** use `imageio-ffmpeg` (the CLI for cuts, audio extraction, scdet, idet, blackdetect, silencedetect and spectrogram pictures) and `av` + `pillow` + `certifi` (probing and contact sheets).
  Claude reads the sheets itself.
  Add `rapidocr` when the task is to search many frames for text.
- **Speech:** use `faster-whisper` with `av<19`.
  Use `small` by default and `large-v3-turbo` for non-English or hard audio.
  Turn VAD off for sections with music or songs.
- **Music:** use `shazamio`, and give a short warning in the skill that it uses an unofficial API.

Optional upgrades:

1. Parakeet v3 fp32 through `onnx-asr`, for fast English and EU-language transcripts.
   Do not use int8 on older CPUs.
2. The AST tagger (transformers + CPU torch from `https://download.pytorch.org/whl/cpu`) to answer "where is music, laughter or applause" without speech.
   On Linux, the default PyPI torch pulls GBs of CUDA libraries, so the CPU index matters.
3. Gemini behind `GEMINI_API_KEY`.

I do not recommend CLAP or a local audio LLM now.

### 3. Verdict: is Gemini still necessary?

**No for the baseline, yes as an optional upgrade.**
Local tools now cover the main jobs:

- frames, OCR and scene cuts for visual work;
- Whisper for speech in 99 languages, sung lyrics included when VAD is off;
- Shazam for music;
- AST for coarse audio events.

The gap that stays is open-ended questions that link sound and picture or describe sound: "what is said when the logo appears", "what kind of recording is this", "describe the music style or era", "summarize this 40-minute YouTube video".
The tested small local audio LLM failed exactly there.

The Gemini API docs (aistudio.google.com/docs) say these things about today's offer:

- Flash and Flash-Lite models have a free tier.
- YouTube URLs are accepted directly (public videos only, free in preview, 8 h of video per day on the free tier).
- Video costs about 100 tokens/s at low resolution, frames are sampled at 1 fps, and the File API takes up to 2 GB on the free tier.
- Free-tier content is used to improve Google products.

Third-party sites gave conflicting per-day limits; I could not confirm them.
One env var and one small script is a good shape.
A cheaper key-based alternative for speech only is Groq's hosted Whisper; its free-tier limits are not confirmed.

### 4. Script or prose

**Script (needed): `contact_sheet.py`**, which I built and tested (it needs hardening).
Edge cases I found:

- **https:** PyAV fails on https without `ca_file=certifi.where()`.
- **URLs:** a 1.7 GB MPEG-2 file on archive.org worked, but took 215 s for 16 seeks.
  Download first for anything beyond a quick look.
- **Frame rate:** archive.org mp4s report avg 23.56 fps against base 29.97 fps.
  Use pts for every timestamp, never frame counts.
- **Aspect ratio:** non-square pixels (NTSC SAR 40/33) distort tiles unless the script corrects for them.
  Fixed.
- **Interlacing:** telecined, interlaced NTSC (idet: TFF) is flagged per frame.
  The script applies yadif.
- **Seeking:** in MPEG-PS files cut with stream copy, seeks hit EOF errors.
  The script falls back to decoding forward.
- **RealMedia:** a multi-stream SureStream file opened in PyAV but would not demux.
  Fall back to the ffmpeg CLI, which worked.
- **Multiple video streams:** pick the largest one.
- **Dedupe:** a whole-frame dHash drops near-static frames (20 of 32 at 1 s intervals).
  Turn it off when the target is a small station bug or watermark.
- **Keyframe-only mode:** fast on huge files (180 keyframes from 9 min in 1.4 s).
- **Layout:** trim the empty rows on the last sheet.

**Script (small):** `transcribe.py`, a wrapper around faster-whisper that pins av, toggles VAD, writes SRT/JSON with timestamps and does language detection.
Converting to WAV is necessary only for onnx-asr.

**Prose only:** ffmpeg commands through `uvx --from imageio-ffmpeg` or a one-line Python resolver for:

- cut, split, extract audio;
- idet, scdet, blackdetect, silencedetect;
- `showspectrumpic` for the spectral forensics in the old audio-techniques reference;
- chromaprint (Linux).

Also prose: how to use shazamio, and when to escalate to Gemini.
Almost all of the 25 tools in mcp-video-reader (convert, crop, rotate, overlay, burn subtitles, and so on) are single ffmpeg commands.
Prose replaces that MCP server.

### Sandbox (Cowork VM)

The VM has no GPU.
Per the Cowork network docs, "Package managers only" allows the package registries and github.com, but huggingface.co is not listed.

- **Works there:** imageio-ffmpeg, av, pillow, rapidocr (models are in the wheel) and contact sheets. shazamio needs the Shazam host, so it is blocked unless "Any website" is on.
- **Blocked unless allowed:** everything that downloads from Hugging Face (Whisper, Parakeet, AST, CLAP, GGUFs), and static-ffmpeg's GitHub-raw fetch.
  CPU-only speeds above apply there.

### 5. Not tested, and confidence

- **Not tested:**
  - macOS and Windows runs.
    I only inspected their wheels.
  - GPU runs.
  - pywhispercpp, Moonshine, Qwen2.5-Omni-3B, Voxtral and LFM audio models.
  - An AcoustID lookup.
  - The Gemini API itself (no key).
  - A real run inside the Cowork VM.
  - Confirmation by ear of where the laughter is in the sitcom clip.
- **Confidence:**
  - High for the ffmpeg packaging, Whisper and contact-sheet findings.
  - Medium for tagger quality: one sitcom, one cartoon, one song.
  - Medium-low for Gemini quotas and model names: the docs pages were summarized by a fetch tool, and third-party sites disagree.

Files are all in /tmp/claude-1000/s/061605493989/scratchpad/media/:

- `scripts/contact_sheet.py`
- `scripts/fw_test.py`
- `scripts/onnxasr_test.py`
- `scripts/audio_tag.py`
- sample sheets in `out/duck/` and `out/bh/`
- the Gemma answers in `out/llm_*.txt`

I deleted the large models and binaries afterwards. uv's own cache in ~/.cache/uv still holds the package archives, which include static-ffmpeg's 393 MB download.
