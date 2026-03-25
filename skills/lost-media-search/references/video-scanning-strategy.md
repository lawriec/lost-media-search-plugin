# Frame-Based Video Scanning Strategy

Use when you need to visually scan video content for something specific — a scene, logo, title card, person, product, location, or any visual element. Much faster and cheaper than Gemini video analysis.

## Why This Approach

Gemini video analysis is the most expensive tool available. Frame extraction is local (free, fast) and reading images uses standard vision capabilities (far cheaper than Gemini video tokens). For most visual identification tasks, individual frames contain everything you need.

**Before reaching for Gemini, consider transcripts:** If the speech is the important part
(e.g., a discussion video, podcast, or documentary about the lost media), download the
transcript first (`ytdlp_download_transcript`). Transcripts are free, instant, and
searchable — you can extract every name, date, and lead mentioned without spending Gemini
tokens. Most YouTube videos have auto-generated captions. Only escalate to Gemini audio/video
when you need to understand *how* something sounds or looks, not just what was said.

**Use Gemini video instead only when:**
- The question depends on audio quality, music, or sound effects (not just speech content)
- You need to correlate audio with video (e.g., "what's being said when this logo appears")
- Motion/temporal relationships matter and single frames genuinely can't answer the question
- You found a video *about* the lost media and the transcript is unavailable or too garbled to use — ask Gemini to summarize with a research focus, extracting names, dates, websites, and claims about where copies exist
- Gemini audio (`ask_question_about_audio`) is still cheaper than Gemini video — extract and analyze audio separately when possible

## Core Technique: Subagent + Progressive Refinement

### Why a Subagent

Images fill up context fast. Dispatch a subagent to do the visual analysis so that dozens of frame images don't pollute the main investigation context. The subagent reads all the extracted frames, analyzes them, and returns only structured findings (timestamps, descriptions of what was found).

### How It Works

Use `extract_frames` with the `output_dir` parameter to save frames as JPEG files on disk. This returns only text (file paths and timestamps) — no images in the response, no context pollution. Then dispatch a subagent with those file paths to do the visual analysis using the `Read` tool (which can view images).

**Two-phase split** — extraction and analysis happen separately:
1. **Main agent** calls `extract_frames` with `output_dir` → frames saved to disk, text response with paths
2. **Subagent** uses `Read` tool to view each frame image and analyze it — all images stay in the subagent's context

If the subagent identifies regions needing higher granularity, it reports back. The main agent extracts more frames for a follow-up subagent pass.

### Step 1: Coarse Scan — Extract Frames (Main Agent)

Extract frames at wide intervals to get rough coverage of the video.

**Choosing the interval** — depends on two things:
- **Video length**: longer video → wider intervals to keep frame count manageable
- **Target duration**: how long the thing you're looking for would be visible

| Video Length | Target is brief (logo flash, title card) | Target is sustained (scene, segment) |
|---|---|---|
| < 5 min | Every 2–5 seconds | Every 5–10 seconds |
| 5–30 min | Every 5–10 seconds | Every 15–30 seconds |
| 30 min – 2 hr | Every 10–20 seconds | Every 30–60 seconds |
| > 2 hr | Every 20–30 seconds | Every 60 seconds |

**Implementation**: `extract_frames` with `output_dir` extracts 1–20 evenly-spaced frames across a time range, saving them as numbered JPEGs. For full video coverage, make multiple calls with sequential time ranges. For example, a 30-minute video scanned every 10 seconds = 180 frames = 9 calls of 20 frames each covering consecutive ~3.3 minute windows.

### Step 2: Analyze Frames (Subagent)

Dispatch a subagent with the list of frame file paths (from Step 1's text output) and what to look for. The subagent reads each image with the `Read` tool and reports findings.

### Step 3: Refine Hits (Main Agent → Subagent)

When the subagent reports promising hits:
- **Main agent** extracts more frames around the hit region (e.g., ±30 seconds at 1–2 second intervals) using `extract_frames` with `output_dir`
- **New subagent** analyzes the refined frames to confirm and pinpoint exact timing

### Step 4: Report Back

The subagent should return:
- Confirmed hits with timestamps and descriptions
- Confidence level for each hit
- Any near-misses worth investigating
- Regions that were scanned and found empty (so you don't re-scan them)

## Subagent Prompt Template

The subagent receives **only file paths** (no MCP tools needed). Include:
- The list of frame image file paths (with their corresponding timestamps — from `extract_frames` output)
- What to look for (be as specific as possible — visual description, context clues)
- What to return (timestamps, descriptions, confidence)

Example prompt structure:
> Read and analyze the following video frames extracted from `[video name]`. Look for `[visual description of target]`. For each frame, use the Read tool to view the image, then assess whether it matches. Report: frame file path, timestamp, description of what you see, and confidence (high/medium/low). Also note any frames that are close but not quite matching — these regions may need higher-granularity re-scanning. Frames: `[list of file paths with timestamps from extract_frames output]`

## Combining with Other Analysis

This strategy handles the visual side. For complete unknown video analysis:
1. `get_video_info` → technical forensics first (codec, fps, resolution = era/source clues)
2. **Frame-based scanning** (this technique) → visual identification via subagent
3. `extract_audio` → separate audio track
4. `ask_question_about_audio` (Gemini) → audio identification (cheaper than video Gemini)
5. Only use `ask_question_about_video` (Gemini) if audio-visual correlation is needed
