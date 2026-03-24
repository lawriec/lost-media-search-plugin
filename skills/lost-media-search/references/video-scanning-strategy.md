# Frame-Based Video Scanning Strategy

Use when you need to visually scan video content for something specific — a scene, logo, title card, person, product, location, or any visual element. Much faster and cheaper than Gemini video analysis.

## Why This Approach

Gemini video analysis is the most expensive tool available. Frame extraction is local (free, fast) and reading images uses standard vision capabilities (far cheaper than Gemini video tokens). For most visual identification tasks, individual frames contain everything you need.

**Use Gemini video instead only when:**
- The question depends on audio (dialogue, music, sound effects)
- You need to correlate audio with video (e.g., "what's being said when this logo appears")
- Motion/temporal relationships matter and single frames genuinely can't answer the question
- Gemini audio (`ask_question_about_audio`) is still cheaper than Gemini video — extract and analyze audio separately when possible

## Core Technique: Subagent + Progressive Refinement

### Why a Subagent

Images fill up context fast. Dispatch a subagent to do the scanning so that dozens of frame images don't pollute the main investigation context. The subagent reads all the frames, analyzes them, and returns only structured findings (timestamps, descriptions of what was found). This cannot easily be done as a tool — it requires chaining extracted images back into the agent for visual analysis.

### Step 1: Coarse Scan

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

**Implementation**: `extract_frames` extracts 1–20 evenly-spaced frames across a time range. For full video coverage, make multiple calls with sequential time ranges. For example, a 30-minute video scanned every 10 seconds = 180 frames = 9 calls of 20 frames each covering consecutive ~3.3 minute windows.

### Step 2: Analyze Hits

When the coarse scan finds something promising, re-scan that region at higher granularity:
- Narrow the time range to the area around the hit (e.g., ±30 seconds)
- Extract frames at 1–2 second intervals
- Confirm whether the hit is real and pinpoint the exact timing

### Step 3: Report Back

The subagent should return:
- Confirmed hits with timestamps and descriptions
- Confidence level for each hit
- Any near-misses worth investigating
- Regions that were scanned and found empty (so you don't re-scan them)

## Subagent Prompt Template

When dispatching the scanning subagent, include:
- The video file path
- What to look for (be as specific as possible — visual description, context clues)
- The scanning interval to use
- The time range to cover (or "full video")
- What to return (timestamps, descriptions, confidence)

Example prompt structure:
> Scan the video at `[path]` for `[visual description of target]`. Extract frames every `[N]` seconds across the full duration using `extract_frames`. Read each batch of frames and look for `[specific visual cues]`. If you find potential matches, re-scan those regions at 1-2 second intervals to confirm. Return: timestamp, description of what you see, and confidence (high/medium/low) for each hit.

## Combining with Other Analysis

This strategy handles the visual side. For complete unknown video analysis:
1. `get_video_info` → technical forensics first (codec, fps, resolution = era/source clues)
2. **Frame-based scanning** (this technique) → visual identification via subagent
3. `extract_audio` → separate audio track
4. `ask_question_about_audio` (Gemini) → audio identification (cheaper than video Gemini)
5. Only use `ask_question_about_video` (Gemini) if audio-visual correlation is needed
