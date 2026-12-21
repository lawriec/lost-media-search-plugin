# 2026-12-21: the speech model against the general model for `lmt transcribe`

The question: must `lmt transcribe` use the speech model `gemini-transcribe-1` in place of the general model `gemini-helium`?
All requests ran on 2026-12-21 with a paid key.
They cost 2.14 USD, and the limit was 3 USD.

## The recommendation

Keep `gemini-helium` as the default of `lmt transcribe`.
The speech model is faster, costs about a third, and gives better times.
But each of its modes changed or lost speech with no sign of it, and in lost media work a false or missing sentence costs more than some cents.

- With word times, it added sentences to a recording from 1898 that the reader does not say.
  They are from the published text, and they have plausible times.
- With no word times, it left out each line of one speaker in a play, 264 of 1,425 words.
- With word times and speaker labels, it left out the first 12 seconds of the song at the start of a film.
- With word times and no speaker labels, it wrote parts of two German sentences in English, in a file with both languages.

As an option, the speech model has a use: a cheap first look at many hours of speech, and a second way when the general model refuses a text.
An option needs new code, so it is a decision for the maintainer.
The section "What an option needs" gives the parts.

## What the speech model accepts and gives

The docs are the pages `models/gemini-transcribe-1`, `transcription`, `pricing` and `rate-limits` of the Gemini API.
"Tested" means that a request on 2026-12-21 showed it.

| Point | Speech model | General model, as `lmt transcribe` uses it |
| --- | --- | --- |
| API version | Only `v1beta`. `v1` gives 404 (tested) | `v1` |
| File of the Files API | Yes, FLAC works (tested) | Yes |
| Offsets | `start_offset` and `end_offset` work, but the times count from the start of the range (tested). The docs of the model do not name offsets | The times count from the start of the file |
| YouTube URL | No. The answer has the status `completed`, no text and no error (tested) | Yes |
| System instruction | No: 400, "Developer instruction is not enabled for this model" (tested) | Yes |
| Times | Start and end of each word, when the request asks for them | The start of each line, in full seconds |
| Speakers | Labels such as `spk:0`, up to 8 speakers | Names, when the media gives them, and `Singer` |
| Lines | None: one text and a list of words | One line for each utterance |
| Length | 8 hours, or 15 minutes with speaker labels. A file of 905 s with labels worked (tested) | Parts of 10 minutes |
| Price for 1 million tokens | Input 1.25 USD, output 7.50 USD | Input 1.50 USD, output 7.50 USD |
| Audio tokens for one second | 25 (tested) | 32 with this instruction (tested) |
| Free tier | Yes, 300 requests a day | Yes, 20 requests a day (record `prototype-gemini-benchmark`) |
| Status | Stable, since 2026-12-10 | Stable |

## The method

Each clip went to the service one time as FLAC with one channel and 24 kHz, and all requests for it used the same upload.
Up to 20 requests ran at the same time.

- **General model**: the exact request of `lmt transcribe`, with `INSTRUCTION` and `REQUEST` from `services/transcription.py`, to `v1/interactions`.
- **Speech model**: `v1beta/interactions` with only the audio part, and this setting:

```json
{"generation_config": {"transcription_config": {"mode": {"type": "verbatim", "diarization_mode": "speaker", "timestamp_granularities": ["word"]}}}}
```

"Words and speakers" is this full setting, "words" has no `diarization_mode`, and "plain" has no `generation_config`.
The general model and "words and speakers" ran three times for each clip, and the other two modes one to three times.
The film ran one time with the general model, two times with words and speakers, and one time with words.
For a clip with speech, the speech model gave the same word error rate in each run of a mode.

The word error rate is the number of changed, missing and added words, divided by the words of the published text.
The English normaliser of `whisper-normalizer` made the case, the numbers and the spelling equal, after a change of each bracket to a comma, because it deletes text in brackets.
`jiwer` counted the words.
In the two song clips of the film, sung sounds such as "dum" do not count, because the published text does not have them.
For Japanese, the number is the character error rate of the reading, from `fugashi` with `unidic-lite`, because two correct texts can use different characters.

The clips, with the seconds of the source:

| Clip | Source | Text |
| --- | --- | --- |
| Clear speech | LibriVox, `japanese_prints_1607_librivox`, preface, 41 to 231.6 | Project Gutenberg 27199 |
| Bad copy | The same clip at -20 LUFS with pink noise at -23.5 dB, then only 300 to 3,000 Hz | The same |
| Radio, 1941 | Fireside chat of 1941-12-09, `FiresideChatWithFranklinDRoosevelt19411209FiresideChat`, 0 to 300 | The American Presidency Project |
| Play, 5 voices | LibriVox, `trifles_1101_librivox`, 37 to 479.9 | Project Gutenberg 10623, where a narrator reads the directions |
| Film, 1951 | "Duck and Cover", `DuckandC1951`, full (555 s) | Wikisource, with no text that is only on the screen |
| Song, 1908 | "Take me out to the ball game", `loc-jukebox-730655-take-me-out-to-the-ball-game`, full (156 s) | The published words |
| Song of the film | "Duck and Cover", 0 to 38.5 | Wikisource |
| German | LibriVox, `verwandlung_mw_0811_librivox`, part 1, 26.5 to 203.3 | Project Gutenberg 22367 |
| Japanese | LibriVox, `garasudonouchi_1208_librivox`, chapter 1, 19.4 to 238.8 | Aozora Bunko 760 |
| Cylinder, 1898 | Gettysburg Address, W. F. Hooley, item `1360121`, full (118 s) | See "Added text" |
| No speech | 60 s of silence, 60 s of pink noise, and 60 s and 327 s of the piano clip of the benchmark | None |

## The words

The word error rate in percent, as the mean of the runs:

| Clip | General model | Words and speakers | Words | Plain |
| --- | --- | --- | --- | --- |
| Clear speech | 1.5 | 2.1 | 3.0 | 2.3 |
| Bad copy | 2.7 | 3.0 | 3.2 | 3.2 |
| Radio, 1941 | 0.7 | 0.8 | 0.8 | 0.8 |
| Play, 5 voices | 3.0 | 3.6 | 3.5 | 21.1 |
| Film, 1951 | 0.9 | 3.2 | 1.2 | Not tested |
| Song, 1908 | 1.8 | 2.4 | 2.4 | 2.4 |
| Song of the film (57 words) | 6.4 | 5.3 | 7.0 | 5.3 |
| German | 1.5, and 4 of 5 requests refused | 0.7 | 1.2 | 0.7 |
| Japanese, character error rate | 1.8 | 3.6 | 3.4 | 4.1 |

Some errors come from the reader and not from the model, because a reader changes a word of the text.
They are the same for each model, so only the difference between two columns tells something.
On speech that a model writes in full, the two models are almost equal.

### Lost text

- Plain mode left out the narrator of the play in each of three runs.
  Speaker labels with no word times gave the same loss (one run).
- Words and speakers left out "There was a turtle by the name of Bert" to "He knew just what to do" at the start of the film, in each of two runs.
  The same mode wrote these words for the clip of 38.5 s, and the mode with only words wrote them for the full film.
- The general model lost no line in any run: its longest loss was four words, in a list of numbers.

### Added text

The reader of the 1898 cylinder does not read the published text exactly, so an error rate against that text has no meaning.
The two modes with word times wrote phrases that no other answer has: "who fought here have thus far", "for which they here gave the last full measure of devotion" and "poor".
These phrases are in the published text.

The recording does not have them:

- The general model (three runs) and the plain mode (three runs) wrote the full recording without them.
- Two short cuts of the same place, at 70 to 92 s and at 88 to 112 s, have them in no answer: not from the general model, not from the plain mode, and not from words and speakers.
- In the short cuts, the words fill the time evenly.
  In the full clip, the speech model put the true words up to 4 s too early, to make room for the added ones.

So this model can complete a known text from memory, and its word times do not show it.
One recording showed this, and the test does not tell how often it occurs.

### Speech that is not there

| Clip | General model | Words and speakers | Words | Plain |
| --- | --- | --- | --- | --- |
| Silence, 60 s | Nothing | "I'm going to" (3 of 3) | Nothing | Nothing |
| Pink noise, 60 s | Nothing | "Sí." (3 of 3) | Nothing | Nothing |
| Piano, 60 s | Nothing | "哎" (2 of 3) | "音乐" | Nothing |
| Piano, 327 s | Nothing | Nothing | Not tested | Not tested |

In the time file below, neither the general model nor words and speakers wrote words in the gaps between the speech.

### Refused text

The general model refused the German clip in 4 of 5 requests: 400, `recitation`, "Request blocked due to copyright/recitation content".
The text is in the public domain.
The speech model refused nothing.
`lmt transcribe` gives `request_refused` for this, and its next step talks about a public video and a correct range, which does not help.

## The times

The time file has 537 s: 26 pieces of speech from the clear speech, the play and the German text, each between two pauses of the source.
Before each piece is a gap of 3 to 28 s of silence, quiet pink noise or piano, so the start of each piece is known.
`silencedetect` of ffmpeg (-35 dB, 0.45 s) found the pauses.

| | General model | Words and speakers |
| --- | --- | --- |
| Pieces with a time of their own | 25 of 26 | 26 of 26 |
| Median error | 0.3 to 0.5 s | 0.08 s |
| Largest error | 1.0 s | 0.3 s |
| Direction | Early by 0.3 to 0.5 s, because it gives full seconds | None |

The mode with only words had a largest error of 0.5 s, and it wrote parts of two of the German pieces in English.

The pieces, with P for the clear speech, T for the play and V for the German text, the seconds of the source file, and the gap before each piece:

```text
T 158.13-162.55 (27.2 silence); P 109.35-114.08 (25.3 noise); P 80.50-87.10 (10.5 piano); T 310.75-315.81 (12.0 silence);
T 163.09-173.49 (7.1 noise); T 74.35-77.38 (6.6 piano); T 117.70-123.90 (4.6 silence); P 104.63-107.64 (10.5 noise);
V 132.43-138.56 (18.1 piano); P 117.66-130.03 (3.1 silence); P 135.94-140.91 (19.9 noise); V 75.37-81.22 (11.4 piano);
V 139.19-150.86 (10.7 silence); P 162.82-165.96 (23.5 noise); T 418.52-430.04 (15.0 piano); P 54.14-58.17 (10.9 silence);
T 382.41-387.72 (15.0 noise); P 226.12-229.30 (20.6 piano); V 94.06-105.04 (4.4 silence); P 141.58-148.03 (27.4 noise);
V 67.70-74.60 (3.6 piano); V 37.65-48.15 (21.7 silence); T 341.01-345.14 (24.1 noise); T 228.39-232.77 (3.5 piano);
V 55.59-62.57 (22.7 silence); T 59.74-63.35 (12.2 noise)
```

## The speakers

In the play, each word that agrees with the text got the correct speaker from both models, in each run, for all five voices.
The general model also gave the names: County Attorney, Hale, Mrs. Peters, Sheriff and Narrator.
The speech model gave `spk:0` to `spk:4`.
In the introduction of the play, where each reader says one name, the speech model gave one label to several readers.

## The time and the cost

| | General model | Words and speakers |
| --- | --- | --- |
| Clear speech (191 s) | 4 to 9 s, 0.019 USD | 3 to 4 s, 0.010 USD |
| Play (443 s) | 20 to 26 s, 0.067 USD | 8 to 9 s, 0.027 USD |
| Film (555 s) | 19 s, 0.072 USD | 8 s, 0.030 USD |
| Japanese (219 s) | 16 to 27 s, 0.049 USD | 5 s, 0.012 USD |
| One hour of the clips with speech | 0.52 USD | 0.19 USD |

The cost of the general model for the same clip changes by up to two times between runs, because its thought tokens change.

## What an option needs

`lmt transcribe --model gemini-transcribe-1` now stops with `unknown_model`, because the toolkit sends each request to `v1`.
For an option, the toolkit needs:

- Requests to `v1beta`, with `generation_config` and with no system instruction.
- Lines from the list of words: a new line at a new speaker or a pause.
- The start of the part, added to each time.
- A stop for a YouTube URL before the request, because the service gives no error.
- Parts of at most 15 minutes, which the default of 10 minutes already gives.
- A text in the result and in the skill that tells the three risks: lost text, added text, and words in a part with no speech.

Words and speakers is the mode for it, because the other modes have no speakers or no times.

## The limits of this test

- There is one recording for most conditions, and most texts are well known, so a model can know them.
  This helps both models, and the cylinder shows it for the speech model.
- No person listened to the clips.
  The statement about the cylinder comes from the agreement of 12 answers and from the word times.
- The bad copy is made from a clean recording, and a real home tape can be worse.
- The published words do not show each change that a reader or a singer made.
