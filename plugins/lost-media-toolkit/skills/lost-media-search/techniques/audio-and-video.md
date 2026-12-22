# Audio and video

This file tells how to ask questions about audio and video, and how to get transcripts, captions and frames.
It gives the measured costs, and the ffmpeg lines for the usual tasks.

- The order of work
- Before the first upload
- Costs
- Ask a question
- Get a transcript
- Get frames
- Tasks with ffmpeg
- Traps

The commands `lmt ask` and `lmt transcribe` send the media to Gemini, a model service of Google, and need `GEMINI_API_KEY`.
All other commands here work on this computer, with no key and no cost.

## The order of work

1. Read the text that already exists: the captions, the description, the comments, or a transcript on the page.
   This text is free, and you can search it.
   Change a caption file to clean text with times: `lmt captions "files/film.en.vtt"`.
   The command reads `json3`, `vtt` and `srt`.
2. Look at frames yourself with `lmt frame`, when a picture answers the question.
   For example, a title card, a logo or a date on the screen needs no model.
3. Ask a question with `lmt ask`, when you must hear or watch the media.
4. Get a full transcript with `lmt transcribe`, when you must search all of the speech.
5. Check each fact that matters with your own eyes: write the frame at the time that the model gave.
   The model can be wrong about a time or a name, and it can write a wrong answer with confidence.

## Before the first upload

Tell the user these facts one time, before you send the first file or address:

- The file goes to Google, which keeps an uploaded file for 48 hours.
- The free tier has a low limit for each day.
  It was 20 requests a day for the default model (checked 2026-12).
- On the free tier, people at Google can read the content, and Google can use it to improve its products.
  In the EU, the UK and Switzerland, Google treats the content of the free tier as it treats paid content (checked 2026-12).
- For material that the user got in private, such as a home tape, ask before you send it.

When there is no key, the command tells how to get one.
The work continues without it: use captions and frames, and tell the user which questions stay open.

## Costs

These are measured prices of the default model with billing (checked 2026-12).
On the free tier the same requests cost nothing, but they use the daily limit.

| Work | Cost |
| --- | --- |
| A question about 30 to 45 seconds of audio | About half a cent |
| A question about a film of 9 minutes | 2 to 9 cents, usually 4 |
| A question in high detail about 8 seconds of video | About 1 cent |
| A transcript of 9 minutes of speech | About 7 cents |

- An hour of speech costs about 45 cents as a transcript, calculated from the 9 minutes.
- A question about something that is not in the film costs the most, because the model looks through more of it.
- A key with billing is the approval of the user for the calls.
  Before a large job, for example ten films or some hours of speech, give an estimate and ask.
- `--dry-run` sends nothing and gives the most input tokens that a question can use.
  1 million input tokens cost 1.50 USD, and the answer adds up to some cents.
  For a transcript, use the price of an hour, because most of its cost is the output.
  For a YouTube video, add `--end`, because the command does not know the length.

```bash
lmt ask "film.mp4" "Which company names are on the screen?" --dry-run
```

## Ask a question

```bash
lmt ask "film.mp4" "Which company names are on the screen or in the speech, and at what time?" --json
```

- The source is an audio file, a video file, or the address of a public YouTube video.
  Download media from another site first.
- A file has at most 2 GB, and the free tier reads at most 8 hours of YouTube a day (checked 2026-12).
- Ask one clear thing in each question, and ask for the time and for the exact words.
  You can then check the answer.
- Do not put your guess into the question.
  "Which year is on the card?" is better than "Does the card say 1987?", because a guess leads the model.
- Ask also for the evidence: "What do you see or hear that shows it?"
- To identify a recording, ask about its language, its accents, its era, its kind of programme, its music, and each name that somebody says.
- More questions about one file use the same upload, so only the first one waits.

For a small detail, give a short range and high detail:

```bash
lmt ask "film.mp4" "What does the title card say, word for word?" --start 0:44 --end 0:52 --high-detail
```

- A range of up to 3 minutes makes the question cheaper and the answer more exact.
  In a longer range the model loads all pictures, and without a range it selects parts itself.
- `--high-detail` reads small text better, and costs about three times more for each second.
- The times in the answer count from the start of the full file.

## Get a transcript

```bash
lmt transcribe "film.mp4"
```

- Each line has the form `[HH:MM:SS] Speaker: text`, in the language of the speaker.
- For a YouTube video, give its length with `--end`, because the command does not know it.
- A long file goes out in parts of 10 minutes.
  When the daily limit stops the command, the finished parts are in the file.
  Run the same line the next day, and it continues with the next part.
- "Speaker 1" can be another person in the next part, so compare what they say before you give them a name.
- When the answer for a part is not complete, make the parts shorter with `--part-minutes 5`.
  The command then starts again from the first part, and you pay again.
- The model can refuse to write a text that is near to a published text, such as a reading of a novel.
  The error is `recitation`, and it does not mean that the file is bad.
  Run the command again with the options from the message, because short parts often pass.
  The new lines go to another file, so put the files together at the end.
  With `lmt ask`, use a shorter range, or ask for a summary and not for the exact words.
- A name in a transcript is a sound, and not a spelling.
  Search for its other spellings also.

## Get frames

Write a full-size frame at each time that matters:

```bash
lmt frame "film.mp4" --at 0:48,1:01,9:10
```

Look through one part of a video with a frame each 2 seconds:

```bash
lmt frame "film.mp4" --every 2 --start 0:40 --end 1:10 --format jpg
```

- Find the part first with the captions or with `lmt ask`, because each picture uses much of your context.
- With no key, look through the full video with `--every 10`, and then look closely at the parts that matter.
  A title card can be on the screen for only 2 seconds, so a frame each 10 seconds can miss it.
- The command stops at 200 frames, and a warning gives the first time that is left out.
  Continue from there with `--start`.
- Use the frame, and not a photo of the screen, for a reverse image search.
- If the harness can start parallel workers, give each worker one range of a long video.
  Tell each worker what to look for, and ask for the times.

## Tasks with ffmpeg

ffmpeg comes from a Python package, so it needs no install.
Set its path again in each shell command, because a variable does not stay for the next command:

```bash
FFMPEG="$(uvx --from imageio-ffmpeg --with imageio-ffmpeg python -c "import imageio_ffmpeg as f; print(f.get_ffmpeg_exe())")"
```

When ffmpeg is already on the computer, use `FFMPEG=ffmpeg`.
The package has no other program of ffmpeg, so use only the lines below to examine a file.
Put the date and the source at the start of each new name in `files/`.

The stream summary of a file, with its length, codecs, picture size, frame rate and tags:

```bash
"$FFMPEG" -hide_banner -i "film.mp4"
```

It ends with "At least one output file must be specified" and an exit code that is not 0, which is correct here.

A spectrogram, which is a picture of the sound with the time from left to right and the pitch from bottom to top:

```bash
"$FFMPEG" -hide_banner -loglevel error -i "film.mp4" -lavfi "showspectrumpic=s=1600x800:legend=1" -frames:v 1 -update 1 "files/20261221-film-spectrogram.png"
```

One frame at an exact time, in seconds or as `HH:MM:SS`, when `lmt frame` cannot read the file:

```bash
"$FFMPEG" -hide_banner -loglevel error -ss 48 -i "film.mp4" -frames:v 1 -update 1 "files/20261221-film-48s.png"
```

A cut of the audio, here 30 seconds from 0:44, with no loss:

```bash
"$FFMPEG" -hide_banner -loglevel error -ss 44 -t 30 -i "film.mp4" -vn -c:a flac "files/20261221-film-cut.flac"
```

A copy of a video that the model service or a player does not accept, for example RealMedia:

```bash
"$FFMPEG" -hide_banner -loglevel error -i "film.rm" -c:v libx264 -c:a aac "files/20261221-film.mp4"
```

- Keep the original file, and work on a copy.
  A new encoding removes traces of the source.
- Put `-ss` before `-i`, because ffmpeg then goes to the time directly and does not read the full file.

## Traps

- The model answers only about the media, and it does not search the web.
  Take the names and words from its answer, and search for them yourself.
- Google does not claim that the model can name a piece of music (checked 2026-12).
  Accept a title only with a second source.
- An era from the sound or the picture is an estimate.
  A copyright line, a phone number or a product on the screen is better evidence.
- When the daily limit stops a command, a second try on the same day does not help.
  Continue with captions, frames and searches, and write the open questions into the search log.
