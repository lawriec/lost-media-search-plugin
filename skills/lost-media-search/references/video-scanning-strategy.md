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

## Start with a Thumbnail Grid

Before full frame-by-frame extraction, use `generate_thumbnail_grid` first. It produces a single contact sheet image showing thumbnails from across the entire video — extremely useful for getting an instant visual overview. Sometimes this alone is enough to identify content, spot title cards or logos, or confirm a video isn't relevant. But frame extraction via subagent is still cheap and fast — if the thumbnail grid shows anything promising or even loosely connected to the investigation, go ahead and dig in with the full scanning workflow below.

## Core Technique: Subagent + Progressive Refinement

### Why a Subagent

Images fill up context fast. Dispatch a subagent to handle the entire video scanning workflow — frame extraction, viewing, and analysis — so that none of it pollutes the main investigation context. The subagent returns only structured findings (timestamps, descriptions of what was found).

Subagents inherit MCP tool access from the parent, so they can call `extract_frames` directly.

### How It Works

The subagent handles everything end-to-end:
1. **Extract frames** using `extract_frames` with `output_dir` → frames saved as numbered JPEGs on disk
2. **Read each frame** using the `Read` tool (which can view images)
3. **Analyze and report back** with structured findings

If the subagent identifies regions needing higher granularity, it can extract more frames at tighter intervals around the hit and re-scan — all within the same subagent. For very long videos, dispatch multiple subagents covering different time ranges in parallel.

### Step 1: Dispatch Subagent

Give the subagent the video file path, an output directory for frames, what to look for, and the scanning parameters.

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

### Step 2: Subagent Scans and Refines

The subagent:
1. Extracts frames at coarse intervals across the video
2. Reads each frame with the `Read` tool and assesses whether it matches
3. When it finds promising hits, extracts more frames around the hit region (e.g., ±30 seconds at 1–2 second intervals) to pinpoint exact timing

### Step 3: Report Back

The subagent should return:
- Confirmed hits with timestamps and descriptions
- Confidence level for each hit
- Any near-misses worth investigating
- Regions that were scanned and found empty (so you don't re-scan them)

## Subagent Prompt Template

Include in the subagent prompt:
- The video file path and an output directory for extracted frames
- What to look for (be as specific as possible — visual description, context clues)
- The scanning interval to use (from the table above)
- What to return (timestamps, descriptions, confidence)

Example prompt structure:
> Scan the video at `[video path]` for `[visual description of target]`. Extract frames to `[output_dir]` using `extract_frames` with `output_dir`, starting with frames every `[interval]` seconds. Read each extracted frame with the Read tool and assess whether it matches. If you find promising hits, extract more frames around those timestamps at tighter intervals to pinpoint exact timing. Report: timestamp, description of what you see, and confidence (high/medium/low). Also note any near-misses worth investigating and which regions you scanned.

## Combining with Other Analysis

This strategy handles the visual side. For complete unknown video analysis:
1. `get_video_info` → technical forensics first (codec, fps, resolution = era/source clues)
2. **Frame-based scanning** (this technique) → visual identification via subagent
3. `extract_audio` → separate audio track
4. `ask_question_about_audio` (Gemini) → audio identification (cheaper than video Gemini)
5. Only use `ask_question_about_video` (Gemini) if audio-visual correlation is needed
