# Audio and video

This file tells how to ask questions about audio and video, and how to get transcripts, captions and frames.
It has each ffmpeg line for the examination of a file.

- The order of work
- The facts of an upload
- Ask a question
- Get a transcript
- Get frames
- Sample a remote recording
- ffmpeg
- Cut and convert
- See and measure the sound
- Correct the speed
- Examine the picture signal
- Find a short sound in a long recording
- Compare many uploads
- Traps

`lmt ask` and `lmt transcribe` send the media to Gemini, a model service of Google, and need `GEMINI_API_KEY`.
They also need an investigation folder, whose `ledger.jsonl` gets each paid call.
In another folder, name it with `--investigation`.
All other commands here need no key and cost nothing.

## The order of work

1. Read the text that already exists: the captions, the description, the comments, or a transcript on the page.
   It has the words with their times, and you can search it.
   Change a caption file to clean text with times: `lmt captions "files/film.en.vtt"`.
2. Look at frames yourself with `lmt frame`, when a picture answers the question.
   Examples are a title card, a logo and a date.
   For a video item of the Internet Archive, look at the preview frames first: `lmt sheet <identifier>`.
3. When you must hear or watch the media, ask a question with `lmt ask`.
   Do not write a request to the Gemini API yourself.
4. Get a full transcript with `lmt transcribe`, when you must search all of the speech.
5. Check each fact that matters with your own eyes: write the frame at the time that the model gave.
   Trap: the model can give a wrong time or a wrong name with confidence.

## The facts of an upload

Give these facts when the user asks what Google does with a recording:

- A file that `lmt ask` or `lmt transcribe` examines goes to Google, which keeps an uploaded file for 48 hours.
- `lmt ask` sends the full file, also with `--start` and `--end`.
  Only from a file of more than 2 GB, it sends the range alone.
- `lmt transcribe` sends only the sound, but always the sound of the full file, also with `--start` and `--end`.
- The free tier has a low limit of requests for each day.
  It was 20 requests a day for the default model (checked 2026-12).
  The documentation gives no number, and the user can see the limit at `https://aistudio.google.com/rate-limit`.
- On the free tier, people at Google can read the content, and Google can use it to improve its products.
  In the EEA (the EU, Iceland, Liechtenstein and Norway), the UK and Switzerland, Google treats the content of the free tier as it treats paid content (checked 2026-12).

At the alignment, get the estimate of each large job of the plan.
Ten films or some hours of speech are a large job:

```bash
lmt ask "film.mp4" "Which company names are on the screen?" --dry-run
```

With no key, use captions and frames, and tell the user which questions stay open.

## Ask a question

```bash
lmt ask "film.mp4" "Which company names are on the screen or in the speech, and at what time?" --json
```

- Ask one clear thing in each question.
  Ask for the time and for the exact words, so that you can check the answer.
- Do not put your guess into the question, because a guess leads the model.
  Ask "Which year is on the card?" and not "Does the card say 1987?".
- Ask also for the evidence: "What do you see or hear that shows it?"
- To identify a recording, ask about its language, accents, era, kind of programme and music.
  Ask also about each name in the speech.
- For a small detail, such as small text, give a short range and high detail.
  A range of up to 3 minutes makes the answer more exact:

```bash
lmt ask "film.mp4" "What does the title card say, word for word?" --start 0:44 --end 0:52 --high-detail
```

- To compare a few short clips, ask one question about all of them.
  Examples are the same voice in two clips, or the copy that shows more of the picture.
  Ask for the source of each time, and check the times with `lmt frame`:

```bash
lmt ask "Is it the same presenter in each source? Give the source and the time of the evidence." --source "one.mp4@0:10-0:40" --source "two.mp4" --json
```

- Trap: the model can take two ranges of one video as one source.
  Tell it in the question when two sources come from one video.
- Compare many long recordings with `lmt compare`, as the section "Compare many uploads" tells.
- Trap: the service can read only the sound of some old files, such as a DivX file in AVI.
  A warning, or an answer about a black picture, shows this.
  Convert the video with the line for a copy in "Cut and convert", and ask again.

## Get a transcript

```bash
lmt transcribe "film.mp4"
```

- "Speaker 1" can be another person in the next part of a long file.
  Compare what they say before you give them a name.
- A long speech of one person can be one line with one time, such as a reading of three minutes.
  To find the time of a word in it, use a short range, or ask `lmt ask` for the time.
- A name in a transcript is a sound, and not a spelling.
  Search for its other spellings also.
- The model can refuse to write a text that is near to a published text, such as a reading of a novel.
  The error is `recitation`, and it does not mean that the file is bad.
  Do the step that the message gives, and put the files together at the end.
  With `lmt ask`, use a shorter range, or ask for a summary and not for the exact words.

## Get frames

Write a full-size frame at each time that matters:

```bash
lmt frame "film.mp4" --at 0:48,1:01,9:10
```

Look through one part of a video with a frame each 2 seconds:

```bash
lmt frame "film.mp4" --every 2 --start 0:40 --end 1:10 --format jpg
```

- Find the part first with the captions or with `lmt ask`.
  A frame each 2 seconds gives 270 pictures for 9 minutes.
- With no key, look through the full video with `--every 10`, and then look closely at the parts that matter.
  Trap: a title card can be on the screen for only 2 seconds, so a frame each 10 seconds can miss it.
- Use the frame, and not a photo of the screen, for a reverse image search.

**Compare two frames** of two copies, also after a new encode or a change of size:

```bash
uv run --no-project --with imagehash python -c "import sys, imagehash; from PIL import Image; a, b = (imagehash.phash(Image.open(p)) for p in sys.argv[1:]); print(a - b)" "one.png" "two.png"
```

- 0 to 8 is the same picture, and 20 or more is usually a different picture.
  Between them, look at the two pictures.
- Trap: black bars, a crop or a mirrored picture can also give 10 or more, so remove the bars first.
- Trap: two frames with no detail, such as a black one and a white one, also give 0 to 8.

## Sample a remote recording

Each byte that comes from the network for a media file counts in the total of the downloads.
Trap: a sample of 30 seconds of sound also reads the picture between the sound, so many samples can read more than the full file.
In one film of 9 minutes, such a sample read 3 MB, and the full sound was a file of 4 MB (checked 2026-12).

1. Read the captions or a transcript, which are small.
2. Get the file with only the sound, and cut each sample from it on this computer.
   The file about video sites gives the line of yt-dlp for it.
   Some items of the Internet Archive have an `.mp3` file.
3. With no such file, get the smallest copy of the video.
4. Read a sample from the address only when you need few samples of a long recording.

- **The count of a saved file** is its size on the disk.
- **The count of a sample from an address.**
  With `-loglevel verbose`, ffmpeg gives one line `bytes read` for each address that it reads, so add these numbers.
  The section "ffmpeg" sets the variable `FFMPEG`.
  Trap: no such line means that ffmpeg failed, so run it again without `grep`:

```bash
"$FFMPEG" -hide_banner -loglevel verbose -nostdin -n -ss 240 -t 30 -i "https://archive.org/download/DuckandC1951/DuckandC1951.mp3" -vn "files/20261221-duck-240s.flac" 2>&1 | grep "bytes read"
```

- **A tool that gives no count**, such as `lmt frame` with an address: get the smallest copy first, and use the file.

## ffmpeg

ffmpeg comes from a Python package, so it needs no install.
The other lines need the variable `FFMPEG`, which this line sets:

```bash
FFMPEG="$(uvx --from imageio-ffmpeg --with imageio-ffmpeg python -c "import imageio_ffmpeg as f; print(f.get_ffmpeg_exe())")"
```

When ffmpeg is already on the computer, use `FFMPEG=ffmpeg`.

- **The facts about a file**, with its length, codecs, picture size, frame rate and tags:

```bash
"$FFMPEG" -hide_banner -i "film.mp4"
```

It ends with "At least one output file must be specified" and an exit code that is not 0, which is correct here.

- **The same facts as JSON**, with the field order and each tag, need `ffprobe`.
  The package does not have it, but a computer with its own ffmpeg usually does.
  With no `ffprobe`, use the line above.

```bash
ffprobe -v error -print_format json -show_format -show_streams "film.mp4"
```

- **The settings of the encoder**, when these lines do not show them: the user drops the file on `https://mediaarea.net/MediaInfoOnline`.
  It works in the browser and uploads nothing (checked 2026-12).

## Cut and convert

- Put `-ss` before `-i`, because ffmpeg then goes to the time directly and does not read the full file.
- Put `-nostdin -n` in each line that writes a file.
  Without them, ffmpeg reads the keyboard and asks before it replaces a file, so the command can wait for ever.
- Trap: when the file exists, `-n` writes nothing, but the exit code can be 0.
  Read the message "already exists", and use another name.
- Trap: `-n` does not protect numbered pictures, such as `%02d.png`, so use a new name for each set.

A cut of the audio, here 30 seconds from 0:44, with no loss:

```bash
"$FFMPEG" -hide_banner -loglevel error -nostdin -n -ss 44 -t 30 -i "film.mp4" -vn -c:a flac "files/20261221-film-cut.flac"
```

One frame at an exact time, in seconds or as `HH:MM:SS`, when `lmt frame` cannot read the file:

```bash
"$FFMPEG" -hide_banner -loglevel error -nostdin -n -ss 48 -i "film.mp4" -frames:v 1 -update 1 "files/20261221-film-48s.png"
```

A copy of a video that the model service or a player does not accept, for example RealMedia, with each sound stream:

```bash
"$FFMPEG" -hide_banner -loglevel error -nostdin -n -i "film.rm" -map 0:V -map "0:a?" -c:v libx264 -crf 18 -c:a aac "files/20261221-film.mp4"
```

- Keep the two `-map` options: without them, ffmpeg keeps only one sound stream, and a second language is lost.
  `0:V` leaves out a cover picture, which can stop the command.
- `-crf 18` keeps more detail than the default of 23.

A copy for viewing of an interlaced capture, with no comb lines and with each sound stream:

```bash
"$FFMPEG" -hide_banner -loglevel error -nostdin -n -i "capture.mkv" -map 0:V -map "0:a?" -vf bwdif -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac "files/20261221-capture-view.mp4"
```

- It makes one frame from each field, so the frame rate doubles and the motion stays smooth.
- Keep the interlaced capture, because this copy has lost the fields.

One channel of a stereo sound, here the right one (`c0=c0` gives the left one):

```bash
"$FFMPEG" -hide_banner -loglevel error -nostdin -n -i "disc.mpg" -vn -af "pan=mono|c0=c1" "files/20261221-disc-right.flac"
```

- Use it for a disc or a tape that has a different language in each channel.

## See and measure the sound

A spectrogram is a picture of the sound, with the time from left to right and the pitch from bottom to top:

```bash
"$FFMPEG" -hide_banner -loglevel error -nostdin -n -i "film.mp4" -lavfi "showspectrumpic=s=1600x800:legend=1" -frames:v 1 -update 1 "files/20261221-film-spectrogram.png"
```

For the mains hum, put `aresample=1000,` before `showspectrumpic`.
The picture then shows only 0 to 500 Hz, and 50 Hz and 52 Hz are two different lines.

**The exact constant tones** of a recording, to half a hertz, with the strongest first:

```bash
"$FFMPEG" -hide_banner -loglevel error -ss 40 -t 60 -i "film.mp4" -ac 1 -ar 48000 -f s16le - | uv run --no-project --with numpy python -c "
import sys, numpy as np
x = np.frombuffer(sys.stdin.buffer.read(), '<i2')
x = x[:len(x) // 96000 * 96000].reshape(-1, 96000) * np.hanning(96000)
level = 20 * np.log10(np.median([abs(np.fft.rfft(row)) for row in x], axis=0) + 1)
near = np.lib.stride_tricks.sliding_window_view(np.pad(level, 50, 'edge'), 101)
height = np.where(level == near[:, 48:53].max(axis=1), level - np.median(near, axis=1), 0)
print(*(f'{i / 2} Hz: {height[i]:.0f} dB' for i in np.argsort(-height)[:20]), sep='\n')
"
```

- The level is the height of the tone above the sound near it, and a tone of 10 dB or more is clear.
- Use 20 seconds to 10 minutes of the recording: `-ss` is the start and `-t` is the length, in seconds.
  In a shorter part, noise also gives tones of 10 dB or more, and a full film can need some GB of memory.
- Trap: the notes of music are in the list too.
  Use a part with speech or silence.
  If there is none, keep only the tones that a different part of the recording also has.

## Correct the speed

Change the speed and the pitch together, as a tape player does.
Here the copy plays 4% fast, so the factor is `1/1.04`:

```bash
"$FFMPEG" -hide_banner -loglevel error -nostdin -n -i "copy.wav" -af "aresample=48000,asetrate=48000/1.04,aresample=48000" "files/20261221-copy-speed.flac"
```

- A factor below 1 makes the copy slower and lower.
- Trap: the number in `asetrate` must be the sample rate of the sound that goes into it.
  The first `aresample=48000` makes this true for each file.
  Without it, a wrong number changes the speed much more, with no error message.
- To change the tempo and keep the pitch, use `-af "atempo=0.96"`.

**Copies at several speeds**, for a new music recognition:

```bash
for speed in 0.90 0.92 0.94 0.96 0.98 1.02 1.04 1.06 1.08 1.10; do
  "$FFMPEG" -hide_banner -loglevel error -nostdin -n -i "cut.flac" -af "aresample=48000,asetrate=48000*$speed,aresample=48000" "files/20261221-cut-$speed.flac"
done
```

- When you know the error from the hum or from a run time, make only copies near that speed.
  Use steps of 0.01.
- Try the recording with no noise removal first.

## Examine the picture signal

Do these on the first file or on a raw capture.
A new size, a crop or a deinterlaced copy removes what they look for.

**Repeated fields**, which show film on NTSC video:

```bash
"$FFMPEG" -hide_banner -nostats -i "film.mpg" -vf idet -an -f null - 2>&1 | grep Repeated | tail -n 1
```

- Add the numbers after "Top" and "Bottom" for the count of the repeated fields.
  The file about media forensics tells what the count means.
- Trap: the count of progressive frames of this filter can be wrong, so do not use it.

**Frames with the comb lines of an interlaced video**, here 10 in sequence.
`lmt frame` removes these lines, so use ffmpeg:

```bash
"$FFMPEG" -hide_banner -loglevel error -nostdin -n -ss 48 -i "film.mpg" -frames:v 10 "files/20261221-film-comb-%02d.png"
```

**Closed captions in line 21** of a US tape capture, as text:

```bash
"$FFMPEG" -hide_banner -loglevel error -i "tape.mkv" -vf "readeia608,metadata=print:file=-" -an -f null - | uv run --no-project python -c "import sys, re; pairs = ([int(h, 16) & 127 for h in m.groups()] for m in re.finditer(r'\.0\.cc=0x(..)(..)', sys.stdin.read())); print(re.sub(r'\n+', '\n', ''.join('\n' if a & 112 == 16 and (b > 63 or a & 6 == 4) else ' ' if a & 119 == 17 and b < 48 else (chr(a) + chr(b)) * (a > 31) for a, b in pairs).replace('\0', '')).strip())"
```

- Trap: the line leaves out or changes a special character, such as a music note or an accented letter.
- For a caption file with times, use `sccyou` (`https://github.com/amiaopensource/sccyou`), which reads the same filter.

**The studio timecode (VITC)** in the top lines of a tape capture:

```bash
"$FFMPEG" -hide_banner -loglevel error -i "tape.mkv" -vf "readvitc,metadata=print:file=-" -an -f null - | grep tc_str | head
```

- Trap: no result proves nothing, because a normal file has usually lost these lines.
  The file about media forensics gives the capture that the holder must make.

## Find a short sound in a long recording

Use it to find a clip, a jingle or a part of a song in a longer recording.
The recording can be a full tape, a radio show or a film.
It also finds a commercial that a tape has more than one time.
Give a clip of 10 to 30 seconds first, and then one or more recordings that hold all of it:

```bash
lmt find-clip "clip.wav" "tape.mp4" "show.mp3"
```

| Verdict | Meaning |
| --- | --- |
| `match` | The clip, or a part of the same song, is in the recording. Listen to both. A good copy usually gives a score of 0.5 or more. |
| `weak` | A noisy copy, a different part of the same song, or music with the same beat. Listen to both. |
| `none`, with scores that are almost equal | The clip is not in the recording, or its noise is as loud as its sound. |

- It also finds a copy that plays up to 10% too fast or too slow.
  For a larger error, give a wider range, such as `--speeds 0.80-1.20`.
- Some equal high scores at different times show that the recording has the clip more than one time, or music that repeats.
- Trap: a clip of 3 to 5 seconds gives up to 0.30 with no match.
- Trap: a clip of a minute or more can give the verdict `none` for a correct match, when its speed is between two steps.
  So cut 10 to 30 seconds from it.
- Trap: it finds the same recording, and not another performance of the same song, so compare another performance by ear.

## Compare many uploads

Many uploads with similar titles can be one recording, two different copies or two different episodes.
Compare them before you watch more, and before you download more of them.
Give two or more files on your computer:

```bash
lmt compare "upload1.mp4" "upload2.webm" "tape.mkv"
```

- Examine the parts in `only_in` first.
  Such a part can be a scene, a commercial break or an ending that the other copies do not have.
  With `by` `sound`, it can be another dub, and with `by` `picture`, a changed scene.
- To save data, download a small version of each upload for the comparison.
  Then download a good version of the upload that you keep.

| Result | Meaning |
| --- | --- |
| `match` for almost the full length | The files are copies of one recording. Compare their quality to select one. |
| `match` for the start or the end only | Different episodes can share an opening or an ending. |
| `match` in different rows for `sound` and `picture`, at the same times | One recording. A hole between two rows is a change in one copy, such as a new scene or new music. |
| `match` by `picture` only | One file has another sound, such as a dub, or no sound. |
| `match` by `sound` only | One file has no picture, or its picture is another one, such as a still. Shows can also share music. |
| `weak` | Watch or listen to the two places. Shared music under different voices also gives this verdict. |
| No shared part | The files are different, or a limit in the help applies. |

- Trap: no test had a real recording with a camera in front of a television.
  So watch such a copy also when the result has no shared part.
- Trap: a match does not prove a claim about the source of a copy.

## Traps

- The model answers only about the media, and it does not search the web.
  Take the names and words from its answer, and search for them yourself.
- Google does not claim that the model can name a piece of music (checked 2026-12).
  Accept a title only with a second source.
- An era from the sound or the picture is an estimate.
  A copyright line, a phone number or a product on the screen is better evidence.
- When the daily limit stops a command, a second try on the same day does not help.
  Continue with captions, frames and searches, and write the open questions into `INVESTIGATION.md`.
