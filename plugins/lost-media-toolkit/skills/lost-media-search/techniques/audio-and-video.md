# Audio and video

This file tells how to ask questions about audio and video, and how to get transcripts, captions and frames.
It gives the costs, and it has each ffmpeg line for the examination of a file.

- The order of work
- Before the first upload
- Costs
- Ask a question
- Get a transcript
- Get frames
- ffmpeg
- Cut and convert
- See and measure the sound
- Correct the speed
- Examine the picture signal
- Find a short sound in a long recording
- Traps

`lmt ask` and `lmt transcribe` send the media to Gemini, a model service of Google, and need `GEMINI_API_KEY`.
All other commands here work on this computer, with no key and no cost.

## The order of work

1. Read the text that already exists: the captions, the description, the comments, or a transcript on the page.
   This text is free, and you can search it.
   Change a caption file to clean text with times: `lmt captions "files/film.en.vtt"`.
2. Look at frames yourself with `lmt frame`, when a picture answers the question.
   Examples are a title card, a logo and a date.
3. When you must hear or watch the media, first write the message of "Before the first upload" to the user.
   Then ask a question with `lmt ask`.
4. Get a full transcript with `lmt transcribe`, when you must search all of the speech.
5. Check each fact that matters with your own eyes: write the frame at the time that the model gave.
   Trap: the model can give a wrong time or a wrong name with confidence.

## Before the first upload

Write a message with these facts to the user before you send the first file or address.
Do this one time, also for a public film, and also when the user asked you to listen to it:

- The file goes to Google, which keeps an uploaded file for 48 hours.
- The free tier has a low limit for each day.
  It was 20 requests a day for the default model (checked 2026-12).
  The documentation gives no number, and the user can see the limit at `https://aistudio.google.com/rate-limit`.
- On the free tier, people at Google can read the content, and Google can use it to improve its products.
  In the EEA (the EU, Iceland, Liechtenstein and Norway), the UK and Switzerland, Google treats the content of the free tier as it treats paid content (checked 2026-12).
- For material that the user got in private, such as a home tape, ask before you send it.

Give also the expected cost.
Then go on, but wait for the answer before a large job, or when the cost can go above a limit of the user.

With no key, use captions and frames, and tell the user which questions stay open.

## Costs

These are measured prices of the default model with billing (checked 2026-12).
On the free tier the same requests cost nothing, but they use the daily limit.

| Work | Cost |
| --- | --- |
| A question about 30 to 45 seconds of audio | About half a cent, and up to 3 cents for a question with many parts |
| A question about a film of 9 minutes | 2 to 9 cents, usually 4 |
| A question in high detail about 8 seconds of video | About 1 cent |
| A transcript of 9 minutes of speech | About 7 cents |
| A transcript of an hour of speech | About 45 cents, calculated from the 9 minutes |

- A question about something that is not in the film costs the most, because the model looks through more of it.
- Make an estimate before a large job, such as ten films or some hours of speech.
  Get the input tokens with `--dry-run`:

```bash
lmt ask "film.mp4" "Which company names are on the screen?" --dry-run
```

- 1 million input tokens cost 1.50 USD, and 1 million output tokens cost 7.50 USD.
  The thinking of the model is output, and it can cost more than the media.
- For a transcript, use the price of an hour, because most of its cost is the output.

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
  A range of up to 3 minutes makes the question cheaper and the answer more exact.
  Trap: a long range can cost more than no range, because the model then reads all of it:

```bash
lmt ask "film.mp4" "What does the title card say, word for word?" --start 0:44 --end 0:52 --high-detail
```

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

- Find the part first with the captions or with `lmt ask`, because each picture uses much of your context.
- With no key, look through the full video with `--every 10`, and then look closely at the parts that matter.
  Trap: a title card can be on the screen for only 2 seconds, so a frame each 10 seconds can miss it.
- Use the frame, and not a photo of the screen, for a reverse image search.
- If the harness can start parallel workers, give each worker one range of a long video.
  Tell each worker what to look for, and ask for the times.

**Compare two frames** of two copies, also after a new encode or a change of size:

```bash
uv run --no-project --with imagehash python -c "import sys, imagehash; from PIL import Image; a, b = (imagehash.phash(Image.open(p)) for p in sys.argv[1:]); print(a - b)" "one.png" "two.png"
```

- 0 to 8 is the same picture, and 20 or more is usually a different picture.
  Between them, look at the two pictures.
- Trap: black bars, a crop or a mirrored picture can also give 10 or more, so remove the bars first.
- Trap: two frames with no detail, such as a black one and a white one, also give 0 to 8.

## ffmpeg

ffmpeg comes from a Python package, so it needs no install.
Set its path again in each shell command, because a variable does not stay for the next command:

```bash
FFMPEG="$(uvx --from imageio-ffmpeg --with imageio-ffmpeg python -c "import imageio_ffmpeg as f; print(f.get_ffmpeg_exe())")"
```

When ffmpeg is already on the computer, use `FFMPEG=ffmpeg`.

- **Each option of ffmpeg**: `"$FFMPEG" -hide_banner -h full` gives all options, so search in its output.
  `"$FFMPEG" -hide_banner -filters` lists the filters, and `"$FFMPEG" -hide_banner -h filter=idet` gives the options of one filter.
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
It prints the three best places, so it also finds a commercial that a tape has more than one time.
Save this as `find_clip.py` in the investigation folder:

```python
import subprocess, sys
import numpy as np
from imageio_ffmpeg import get_ffmpeg_exe
def read(path):
    line = [get_ffmpeg_exe(), "-v", "error", "-i", path, "-ac", "1", "-ar", "8000", "-f", "s16le", "-"]
    return np.frombuffer(subprocess.run(line, stdout=subprocess.PIPE, check=True).stdout, "<i2").astype("f4")
def marks(sound):
    frames = np.lib.stride_tricks.sliding_window_view(sound, 2048)[::256]
    edges = (np.geomspace(300, 3000, 34) * 2048 / 8000).astype(int)
    power = [np.add.reduceat(abs(np.fft.rfft(block * np.hanning(2048))) ** 2, edges, axis=1)[:, :-1] for block in np.array_split(frames, len(frames) // 4096 + 1)]
    return np.sign(np.diff(np.diff(np.log(np.concatenate(power) + 1), axis=1), axis=0)).astype("f4")
clip = read(sys.argv[1])
for path in sys.argv[2:]:
    long = marks(read(path))
    size, score, speeds = 2 * 2 ** len(long).bit_length(), np.zeros(len(long)), np.ones(len(long))
    spectrum = np.fft.rfft(long, size, axis=0)
    for speed in np.arange(0.90, 1.105, 0.01):
        part = marks(np.interp(np.arange(0, len(clip), 1 / speed), np.arange(len(clip)), clip))
        match = np.fft.irfft((spectrum * np.fft.rfft(part, size, axis=0).conj()).sum(axis=1))[:len(long)] / part.size
        better = match > score
        score[better], speeds[better] = match[better], speed
    for best in (score.argmax() for _ in range(3)):
        print(f"{path}: score {score[best]:.2f} at {best * 0.032:.1f} s, clip speed {speeds[best]:.2f}")
        score[max(0, best - 60):best + 60] = 0
```

Give a clip of 10 to 30 seconds first, and then one or more recordings that hold all of it:

```bash
uv run --no-project --with numpy --with imageio-ffmpeg python find_clip.py "clip.wav" "tape.mp4" "show.mp3"
```

| Best score, for a clip of 10 to 30 seconds | Meaning |
| --- | --- |
| 0.25 or more | The clip, or a part of the same song, is in the recording. Listen to both. A good copy usually gives 0.5 or more. |
| 0.12 to 0.25 | Weak: a noisy copy, a different part of the same song, or music with the same beat. Listen to both. |
| Below 0.12, with three scores that are almost equal | The clip is not in the recording, or its noise is as loud as its sound. |

- It tries each speed from 0.90 to 1.10, so it also finds a copy that plays too fast or too slow.
  `clip speed 1.04` means that the clip plays 4% faster than the recording.
  When it gives 0.90 or 1.10, the error can be larger, so change the two numbers in `np.arange`.
- Some equal high scores at different times show that the recording has the clip more than one time, or music that repeats.
- A recording of 3 hours takes about 30 seconds and 1 GB of memory.
- Trap: a clip of 3 to 5 seconds gives up to 0.30 with no match.
- Trap: a clip of a minute or more can give less than 0.12 for a correct match, when its speed is between two steps.
  So cut 10 to 30 seconds from it.
- Trap: a file with no sound stream stops the script, and the recordings after it get no score.
- Trap: it finds the same recording, and not another performance of the same song, so compare another performance by ear.

## Traps

- The model answers only about the media, and it does not search the web.
  Take the names and words from its answer, and search for them yourself.
- Google does not claim that the model can name a piece of music (checked 2026-12).
  Accept a title only with a second source.
- An era from the sound or the picture is an estimate.
  A copyright line, a phone number or a product on the screen is better evidence.
- When the daily limit stops a command, a second try on the same day does not help.
  Continue with captions, frames and searches, and write the open questions into the search log.
