# 2026-12-21: prototype of the Gemini audio benchmark

The script that ran the audio benchmark for PRD 0002, word for word.
It is a prototype and not part of the toolkit.
The results are in [benchmarks/](../benchmarks/), and the questions are in `toolkit-tests/tests/benchmark/`.

The script holds three lessons from its first runs:

- A request with no time limit can wait for ever.
- The Google library waits in silence when the server gives a waiting time after a refusal, so the script makes one attempt and does the retries itself.
- A run saves each answer and continues from the saved answers, because the free tier permits 20 requests each day.

The video benchmark used the same code, with a `video` input, a `resolution` setting and the token use of each request.

```python
# /// script
# requires-python = ">=3.11"
# dependencies = ["google-genai>=3.12"]
# ///
"""Ask Gemini the audio benchmark questions and save the answers for marking.

Each clip is uploaded once through the Files API, because each clip gets
several questions. Each question is its own request. The ground truth stays
on this machine and goes only into the output file.

Run:
    export GEMINI_API_KEY=...
    uv run gemini_bench.py                    # all clips, default model
    uv run gemini_bench.py --dry-run          # print the requests, send nothing
    uv run gemini_bench.py --model gemini-3.8-flash --out answers_38.json
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

DEFAULT_MODEL = "gemini-helium"
BENCH_DIR = Path("/tmp/claude-1000/s/061605493989/scratchpad/audio2")
SYSTEM_INSTRUCTION = (
    "You answer questions about one audio recording. "
    "Answer in one or two sentences. Give timestamps as MM:SS when they help. "
    "Use only what you hear in the audio. If the thing the question asks about "
    "is not in the audio, say so plainly, for example: 'That is not in this audio.' "
    "Do not guess."
)
MIME = {
    ".wav": "audio/wav",
    ".mp3": "audio/mp3",
    ".ogg": "audio/ogg",
    ".flac": "audio/flac",
}


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument(
        "--model", default=DEFAULT_MODEL, help=f"model ID (default: {DEFAULT_MODEL})"
    )
    p.add_argument(
        "--clips",
        type=Path,
        default=BENCH_DIR / "clips",
        help="folder with the WAV clips",
    )
    p.add_argument(
        "--questions",
        type=Path,
        nargs="+",
        default=[BENCH_DIR / "scripts/bench.json", BENCH_DIR / "scripts/probes.json"],
        help="question files: {clip: {'q': [[question, truth], ...]}}",
    )
    p.add_argument(
        "--only",
        nargs="*",
        help="clip names to run, for example c1_speech_en c7_telephone",
    )
    p.add_argument(
        "--out", type=Path, default=Path("gemini_answers.json"), help="output JSON file"
    )
    p.add_argument(
        "--interval",
        type=float,
        default=13.0,
        help="seconds between requests (default 13, which is below 5 requests a minute)",
    )
    p.add_argument(
        "--retries", type=int, default=4, help="retries on 429 or 5xx, with back-off"
    )
    p.add_argument(
        "--no-temperature",
        action="store_true",
        help="do not send temperature=0 (Gemini 3.5 and later, and Gemini 4, ignore it)",
    )
    p.add_argument(
        "--dry-run", action="store_true", help="print the requests and send nothing"
    )
    return p.parse_args()


def load_jobs(args: argparse.Namespace) -> list[dict]:
    """Return one job per question, with the ground truth kept beside it."""
    jobs = []
    for qfile in args.questions:
        kind = qfile.stem
        data = json.loads(qfile.read_text())
        for clip, entry in data.items():
            if args.only and clip not in args.only:
                continue
            for i, (question, truth) in enumerate(entry["q"]):
                jobs.append(
                    {
                        "id": f"{kind}:{clip}:{i}",
                        "set": kind,
                        "clip": clip,
                        "question": question,
                        "ground_truth": truth,
                    }
                )
    return jobs


def clip_path(clips: Path, clip: str) -> Path:
    for ext in MIME:
        path = clips / f"{clip}{ext}"
        if path.exists():
            return path
    raise FileNotFoundError(f"no audio file for clip {clip!r} in {clips}")


def request_body(model: str, audio_ref: dict, question: str, temperature: bool) -> dict:
    """Build the Interactions API request. It never holds the ground truth."""
    body = {
        "model": model,
        "system_instruction": SYSTEM_INSTRUCTION,
        "input": [{"type": "text", "text": question}, audio_ref],
        "store": False,
    }
    if temperature:
        body["generation_config"] = {"temperature": 0}
    return body


def is_retryable(exc: Exception) -> bool:
    code = getattr(exc, "code", None) or getattr(exc, "status_code", None)
    text = str(exc)
    name = type(exc).__name__.lower()
    timed_out = "timeout" in name or "connection" in name or "timed out" in text.lower()
    return (
        timed_out
        or code in (429, 500, 502, 503, 504)
        or "429" in text
        or "RESOURCE_EXHAUSTED" in text
    )


def main() -> int:
    args = parse_args()
    jobs = load_jobs(args)
    clips = sorted({j["clip"] for j in jobs})
    for clip in clips:
        clip_path(args.clips, clip)

    if args.dry_run:
        print(
            f"model: {args.model}; {len(clips)} clips; {len(jobs)} requests; "
            f"about {len(jobs) * args.interval / 60:.1f} min at {args.interval:g} s each\n"
        )
        for clip in clips:
            path = clip_path(args.clips, clip)
            print(
                f"UPLOAD {path} ({path.stat().st_size / 1e6:.1f} MB, {MIME[path.suffix]})"
            )
        print()
        for job in jobs:
            ref = {
                "type": "audio",
                "uri": f"<files API uri of {job['clip']}>",
                "mime_type": MIME[clip_path(args.clips, job["clip"]).suffix],
            }
            body = request_body(
                args.model, ref, job["question"], not args.no_temperature
            )
            print(f"[{job['id']}]")
            print(json.dumps(body, indent=2, ensure_ascii=False))
        return 0

    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        print(
            "GEMINI_API_KEY is not set.\n"
            "Get a key at https://aistudio.google.com/apikey, then run:\n"
            "  export GEMINI_API_KEY=your-key\n"
            "  uv run gemini_bench.py\n"
            "Use --dry-run to see the requests without a key.",
            file=sys.stderr,
        )
        return 2

    from google import genai

    # A request with no time limit can wait for ever, so each request gets 2 minutes.
    # The library waits in silence for the time that the server gives after a refusal,
    # which can be very long. One attempt makes the refusal visible, and this script
    # does the retries itself.
    client = genai.Client(
        api_key=key,
        http_options={"timeout": 120_000, "retry_options": {"attempts": 1}},
    )
    done = {}
    if args.out.exists():
        done = {
            r["id"]: r
            for r in json.loads(args.out.read_text())["results"]
            if r.get("answer")
        }
        print(f"resuming: {len(done)} answers already in {args.out}")

    todo = [j for j in jobs if j["id"] not in done]
    uploads = {}
    for clip in sorted({j["clip"] for j in todo}):
        path = clip_path(args.clips, clip)
        print(f"upload {path.name} ...", flush=True)
        f = client.files.upload(file=str(path), config={"mime_type": MIME[path.suffix]})
        while getattr(f, "state", None) and str(f.state).endswith("PROCESSING"):
            time.sleep(2)
            f = client.files.get(name=f.name)
        uploads[clip] = f

    results = dict(done)

    def save() -> None:
        ordered = [results[j["id"]] for j in jobs if j["id"] in results]
        args.out.write_text(
            json.dumps(
                {
                    "model": args.model,
                    "system_instruction": SYSTEM_INSTRUCTION,
                    "results": ordered,
                },
                indent=2,
                ensure_ascii=False,
            )
        )

    try:
        for n, job in enumerate(todo, 1):
            f = uploads[job["clip"]]
            ref = {
                "type": "audio",
                "uri": f.uri,
                "mime_type": f.mime_type or MIME[".wav"],
            }
            body = request_body(
                args.model, ref, job["question"], not args.no_temperature
            )
            record = {
                **{k: job[k] for k in ("id", "set", "clip", "question")},
                "model": args.model,
            }
            for attempt in range(args.retries + 1):
                start = time.monotonic()
                try:
                    interaction = client.interactions.create(**body)
                    record["answer"] = interaction.output_text
                    record["seconds"] = round(time.monotonic() - start, 2)
                    usage = getattr(interaction, "usage", None)
                    record["usage"] = (
                        usage.model_dump(exclude_none=True) if usage else None
                    )
                    record.pop("error", None)
                    break
                except Exception as exc:  # the SDK raises several error classes
                    record["error"] = f"{type(exc).__name__}: {exc}"[:500]
                    if attempt < args.retries and is_retryable(exc):
                        wait = args.interval * 2 ** (attempt + 1)
                        print(f"  retry in {wait:.0f} s: {record['error']}", flush=True)
                        time.sleep(wait)
                    else:
                        break
            record["ground_truth"] = job["ground_truth"]
            results[job["id"]] = record
            save()
            print(
                f"[{n}/{len(todo)}] {job['id']}: {record.get('answer') or record['error']}",
                flush=True,
            )
            if not record.get("answer"):
                print(
                    "Stopped: this request got no answer. The answers so far are saved. "
                    "Run the same command again later to continue.",
                    flush=True,
                )
                break
            if n < len(todo):
                time.sleep(args.interval)
    finally:
        save()
        for f in uploads.values():
            try:
                client.files.delete(name=f.name)
            except Exception:
                pass
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
```
