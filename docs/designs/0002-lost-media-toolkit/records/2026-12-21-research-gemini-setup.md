# 2026-12-21: research on the set-up of Gemini

A research report for PRD 0002, from an agent that the design session started.
The text is word for word, apart from the format and the name of one network.
A path under `/tmp` names a temporary folder that does not exist now.
PRD 0002 holds the decisions that are in force.

Gemini research report (all pages read on 2026-12-21.
The Gemini docs moved: ai.google.dev/gemini-api/docs/* now redirects to aistudio.google.com/docs/*.
No page showed a "last updated" date unless I give one.)

PART A: FACTS

1. Getting a key (<https://aistudio.google.com/docs/api-key>).
   Open aistudio.google.com/apikey, sign in with a normal Google account, accept the Terms of Service, and copy the key.
   For a new user, AI Studio makes the Google Cloud project and the key automatically.
   The user does not need the Cloud console, a billing account or a card for the free tier.
   Each key still belongs to a Cloud project, but this is hidden from the user.
   There are two exceptions.
   A user with an existing Cloud account must import a project first (Dashboard > Projects > Import).
   Extra projects, or projects made outside AI Studio, need "device verification": the user scans a QR code with a phone, and gives no phone number (<https://aistudio.google.com/docs/verification>).
   The SDK reads GEMINI_API_KEY.
   If GOOGLE_API_KEY is also set, GOOGLE_API_KEY wins.
   My estimate is 4 steps and about 2 to 3 minutes.

2. Regions and age (<https://aistudio.google.com/docs/terms>, effective 2026-03-23; <https://aistudio.google.com/docs/available-regions>).
   The API is available in more than 200 countries, and this includes all of the EEA, the UK and Switzerland.
   Users must be 18 or older.
   In the EEA, CH and the UK the free tier is available, but Google treats free-tier data as it treats paid data, so it does not use that data for training.
   The terms also say "You may use only Paid Services when making API Clients available to users in the EEA, Switzerland, or the UK."
   The terms do not make clear whether this covers a user who brings his own key to a toolkit.
   Google gives no official answer, and forum threads still ask about it.
   Countries not on the list (for example China and Russia) are blocked.

3. Free tier (<https://aistudio.google.com/docs/pricing>, /rate-limits, /audio, /video-understanding).
   - These models have a free tier: gemini-helium (Gemini 4 family, stable, GA 2026-12-18, used in all the docs examples), gemini-4-hydrogen, gemini-3.8-flash, gemini-3.6-flash, gemini-3.5-flash-lite, gemini-3.1-flash-lite and gemini-2.5-flash-lite.
     Carbon, Neon, 3.1 Pro and Omni have no free tier.
   - Google no longer publishes the free-tier RPM or RPD for these models.
     The docs say the limits "can be viewed in Google AI Studio" and are "not guaranteed".
     Limits apply per project, not per key.
   - Free-tier input includes audio and video.
     The Files API is free, keeps files for 48 hours, and allows 2 GB per file and 20 GB per project.
     YouTube URLs are in preview: free, public videos only, up to 8 hours a day on the free tier.
   - Audio: up to 9.5 hours per prompt, at 32 tokens/s (1,920 tokens a minute).
   - Video: about 100 tokens/s at the default low resolution, or 300 tokens/s at high resolution.
     A 1M-token context holds up to 3 hours of video at low resolution.
     Frames are sampled at 1 fps.
     There is also an "agentic" video mode (the default on Helium) that uses up to 88% fewer tokens on long videos.
   - Inline requests: the audio page gives a 20 MB limit.
     The files and video pages give 100 MB.
     The docs disagree.

4. Data use (terms).
   On the free tier, "human reviewers may read, annotate, and process your API input and output", and Google uses it to improve its products.
   On the paid tier, Google does not use prompts or responses to improve products.
   It keeps logs for a limited time, only to detect abuse.
   The EEA, CH and the UK get the paid-tier data terms on the free tier too.

5. Paid price, my calculation from the pricing page. gemini-helium costs $1.50 per 1M input tokens and $7.50 per 1M output tokens.
   - 10 minutes of audio: 19,200 tokens, about $0.03, plus about $0.01 of output.
   - 10 minutes of video at low resolution: about 60,000 tokens, about $0.09 to $0.10.
   - gemini-3.8-flash costs $0.75 per 1M input until 2026-12-31 and $1.50 from 2027-01-01.
   - gemini-3.5-flash-lite costs $0.30 per 1M input, so 10 minutes of audio is about $0.006.
   - Paid tier 1 needs billing and a prepay of usually $5. The $300 Cloud trial credit no longer covers the Gemini API for accounts made after 2026-03-02 (<https://aistudio.google.com/docs/billing>).

6. Best model.
   The docs recommend no single model for audio or video.
   All audio and video examples use gemini-helium.
   The audio page says Gemini can describe and answer questions about audio, can recognise non-speech sounds ("birdsong and sirens"), can detect emotion in speech and music, and can label speakers.
   A prompt can refer to MM:SS timestamps, and a request can clip a start and end offset so that only that part is billed.
   The docs make no claim about naming music pieces.
   Note: Helium, all Gemini 4 models and Gemini 3.5 Flash and later ignore temperature, top_p and top_k (<https://aistudio.google.com/docs/text-generation>).

7. Stability.
   The changelog (<https://aistudio.google.com/docs/changelog>) lists about 87 model, alias or billing events in 2026.
   Examples: the "latest" aliases changed on Jan 21; 3.5 and 3.7 Flash were deprecated and rerouted on Oct 8; 2.5 Flash and Pro were rerouted on Dec 1; Argon was rerouted on Dec 15; and billing was redesigned in March.
   Google rerouted deprecated stable IDs to newer models, so most old IDs did not break.
   Aliases exist ("gemini-flash-latest" and others).
   The docs promise a 2-week email notice before an alias changes.
   OpenRouter prices ~google/gemini-flash-latest the same as helium, which suggests that the alias now points to helium, but I did not confirm this with Google.
   The docs now use a new Interactions API (client.interactions.create) and do not mention generate_content.
   The SDK (google-genai 3.12.0) still has both.
   This is one more source of churn.

PART B: ALTERNATIVES

| Service | Account / card | Free allowance | Audio or video input |
|---|---|---|---|
| OpenAI API (gpt-audio, gpt-audio-mini) | Account; prepaid credits needed (no free tier found) | None found | Audio. gpt-audio: $32/M audio tokens. Mini: $0.60/M |
| OpenRouter | One account, one key; credits for paid models | :free models: 20 RPM, 50/day (1,000/day after $10 bought) | 60 audio models, 121 video models, including gemini-helium, 3.5-flash-lite, gpt-audio and a free nvidia nemotron-3-nano-omni |
| Groq | Account; third parties say no card (I could not read the official page, it gave HTTP 403) | Third parties: about 8 h of audio a day, 2,000 req/day | Whisper transcription only, not audio understanding |
| Mistral Voxtral | Account; free-plan terms not stated in the docs | Not stated | The docs list transcription models; "audio in chat" is unclear. Voxtral Small is on OpenRouter |
| Hugging Face Inference Providers | Account | $0.10 a month free | Few audio-understanding models; not practical |
| Together / Fireworks | Not checked in depth | Not found | No audio-understanding model found |
| Host products | Gemini app: audio and video upload (from my knowledge, not checked today). ChatGPT: audio uploads up to 512 MB; help pages say video analysis works on some plans, and the free plan "may" work. Claude (claude.ai, Claude Code, API): no audio or video input (Claude docs have no audio block; open feature requests) | | |

PART C: SCRIPT

Path: /tmp/claude-1000/s/061605493989/scratchpad/gemini/gemini_bench.py

Run: cd /tmp/claude-1000/s/061605493989/scratchpad/gemini export GEMINI_API_KEY=... uv run gemini_bench.py # 7 clips, 34 requests, about 7.5 minutes uv run gemini_bench.py --model gemini-3.8-flash --out answers_38.json uv run gemini_bench.py --dry-run # needs no key

What the script does:

- It uploads each clip once through the Files API (the docs recommend this when a file is used again) and deletes the files at the end.
- It sends each question as its own request through the Interactions API, with store=False.
- It sends a system instruction: answer in one or two sentences, and say plainly when a thing is not in the audio.
- It sends temperature=0.
  The Helium model ignores it.
  Use --no-temperature to leave it out.
- It waits 13 s between requests (--interval), so it stays below 5 per minute, and backs off on 429 errors.
- It never sends the ground truth.
- It writes gemini_answers.json with the question, the answer, the seconds, the token usage and the ground truth for each request.
- It resumes from an existing output file, so the run can be split across days if the daily quota is small.
- The default model is gemini-helium.
  It is the newest free model, the docs use it for audio and video, and its price equals the "Flash" tier.
  Use --model gemini-3.8-flash for the model with "Flash" in its name.

Checks done:

- --help works.
- With no key, the script prints how to get a key and exits with code 2.
- --dry-run prints 7 uploads and 34 requests.
  No request holds a ground truth.
- The request body passes the SDK's own CreateModelInteraction validation.
- I did not call the API.

VERDICT ON FRICTION

4 steps, about 2 to 3 minutes, card: no, Google account: yes, age 18+.
Blocked regions: countries outside Google's list (for example China and Russia).
EEA, UK and CH: allowed, but the terms seem to require paid services for apps that serve users there.
A careful toolkit would tell users there to enable billing (prepay of usually $5).

The old "go into Google Cloud" route is no longer necessary for a new user.

The weak points are these:

- The free limits are not published, can change, and are per project.
- Free-tier content is read by humans and used for training (outside the EEA, CH and UK).
- Model names change often.
  Use the "gemini-flash-latest" alias, or make the model a setting.

COULD NOT VERIFY

- The actual free-tier RPM and RPD for Helium.
- The target of gemini-flash-latest at Google.
- Whether the EEA "Paid Services" rule covers a bring-your-own-key user.
- Groq's official free limits (the page gave HTTP 403).
- Mistral's free plan.
- Gemini app audio and video upload today.
- Whether ChatGPT video analysis works on the free plan.
- The 20 MB or 100 MB inline limit (the docs disagree; the script uses the Files API, so the limit does not matter for it).
- Whether Gemini answers the benchmark better than the local audio report.
  This needs the maintainer's key.
