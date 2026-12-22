# 2026-12-21: the speech model against the general model for `lmt transcribe`

The question: must `lmt transcribe` use the speech model `gemini-transcribe-1` in place of the general model `gemini-helium`?
All requests ran on 2026-12-21 with a paid key.
The comparison cost at most 2.14 USD, and the limit was 3 USD.
PRD 0002 holds the decisions that are in force.

## The recommendation

The maintainer decided on 2026-12-22: the speech model is not an option of `lmt transcribe` in version 2.0.

Keep `gemini-helium` as the default of `lmt transcribe`.
The speech model is faster, costs about a third, and gives better times.
But each of its modes changed or lost speech with no warning.
In lost media work, a false or missing sentence costs more than some cents.

- With word times, it added phrases to a recording from 1898 that the reader does not say.
  They are from the published text.
- With no word times, it left out 17 of the 18 pieces that the narrator of a play reads.
- With word times and speaker labels, it left out the first 32 words of the song at the start of a film.
- With word times and no speaker labels, it wrote parts of two German sentences in English, in a file with both languages.
- With word times, it wrote one to three words for a minute of silence, noise or piano.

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
| Audio tokens for one second | 25 (tested) | 30, and about 2 text tokens (tested) |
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

The record gives each mode of the speech model a name:

- `words and speakers`: this full setting.
- `words`: the setting with no `diarization_mode`.
- `speakers`: the setting with no `timestamp_granularities`.
- `plain`: no `generation_config`.

The general model and `words and speakers` ran three times for each clip, with these exceptions:

- The general model gave only one answer for the German clip, because it refused the other requests.
- The film ran one time with the general model, two times with `words and speakers`, and one time with `words`.
- The piano clip of 327 s ran one time with each of the two.

`words` ran one time for each other clip.
`plain` ran three times for the play, the cylinder and the song of 1908, and one time for the other clips, but not for the film.
`speakers` ran one time, for the play.

The word error rate is the number of changed, missing and added words, divided by the words of the published text.
The English normaliser of `whisper-normalizer` made the case, the numbers and the spelling equal.
Before this, each bracket became a comma, because the normaliser deletes text in brackets.
For German, the basic normaliser of the same package did this work.
`jiwer` counted the words.
In the film and in its song, the sung sounds "dum", "deedle", "diddle", "doo" and "doodle" do not count, because the published text does not have them.
For Japanese, the number is the character error rate of the reading, from `fugashi` with `unidic-lite`, because two correct texts can use different characters.

The clips, with the seconds of the source:

| Clip | Source | Text |
| --- | --- | --- |
| Clear speech | LibriVox, `japanese_prints_1607_librivox`, preface, 41 to 231.6 | Project Gutenberg 27199 |
| Bad copy | The same clip at -20 LUFS with pink noise at -23.5 dB (`anoisesrc`, `a=0.35`, seed 3), then only 300 to 3,000 Hz | The same |
| Radio, 1941 | Fireside chat of 1941-12-09, `FiresideChatWithFranklinDRoosevelt19411209FiresideChat`, 0 to 300 | The American Presidency Project |
| Play, 5 voices | LibriVox, `trifles_1101_librivox`, 37 to 479.9 | Project Gutenberg 10623, where a narrator reads the directions |
| Film, 1951 | "Duck and Cover", `DuckandC1951`, full (555 s) | Wikisource, with no text that is only on the screen |
| Song, 1908 | "Take me out to the ball game", `loc-jukebox-730655-take-me-out-to-the-ball-game`, full (156 s) | The published words |
| Song of the film | "Duck and Cover", 0 to 38.5 | Wikisource |
| German | LibriVox, `verwandlung_mw_0811_librivox`, part 1, 26.5 to 203.3 | Project Gutenberg 22367 |
| Japanese | LibriVox, `garasudonouchi_1208_librivox`, chapter 1, 19.4 to 238.8 | Aozora Bunko 760 |
| Cylinder, 1898 | Gettysburg Address, W. F. Hooley, item `1360121`, full (118 s) | See "Added text" |
| No speech | 60 s of silence, 60 s of pink noise (`a=0.05`, seed 7), and the first 60 s and all 327 s of the piano recording of the benchmark | None |

## The words

The word error rate in percent, as the mean of the runs:

| Clip | General model | `words and speakers` | `words` | `plain` |
| --- | --- | --- | --- | --- |
| Clear speech | 1.5 | 2.1 | 3.0 | 2.3 |
| Bad copy | 2.7 | 3.0 | 3.2 | 3.2 |
| Radio, 1941 | 0.7 | 0.8 | 0.8 | 0.8 |
| Play, 5 voices | 3.0 | 3.6 | 3.5 | 21.1 |
| Film, 1951 | 0.9 | 3.2 | 1.2 | Not tested |
| Song, 1908 | 1.8 | 2.4 | 2.4 | 2.4 |
| Song of the film (57 words) | 0.0 | 1.8 | 3.5 | 1.8 |
| German | 1.5 (one answer) | 0.7 | 1.2 | 0.7 |
| Japanese, character error rate | 1.8 | 3.6 | 3.4 | 4.1 |

Some errors come from the reader and not from the model, because a reader changes a word of the text.
They are the same for each model, so only the difference between two columns tells something.
Where the speech model writes all of the speech, the two models are almost equal in English.
In German, the speech model has fewer errors.
In Japanese, the general model has half of the errors.

### Lost text

- In the play, `plain` left out 17 of the 18 pieces of the narrator, with 255 of their 287 words, in each of three runs.
- In the play, `speakers` left out the first 5 pieces of the narrator, with about 185 words, and wrote the other 13.
- In the film, `words and speakers` left out the first 32 words, up to 21 s, in each of two runs.
  They are the lines from "There was a turtle by the name of Bert" to "He knew just what to do".
  The same mode wrote these words for the clip of 38.5 s, and `words` wrote them for the full film.
- The general model lost no line in any run: its longest loss was four words, in a list of numbers.

### Added text

The reader of the 1898 cylinder does not read the published text exactly, so an error rate against that text has no meaning.
The two modes with word times wrote phrases that no other answer has.
Both wrote "who fought here have thus far", and "for which they (here) gave the last full measure of devotion".
`words` also changed other places into the published text, for example "can long endure".

The recording does not have these phrases:

- The general model (three runs) and `plain` (three runs) wrote the full recording without them.
- Two short cuts of the same place, at 70 to 92 s and at 88 to 112 s, do not have them in any answer.
  The general model, `plain` and `words and speakers` each wrote the two cuts.
- In the short cuts, the words fill the time evenly.
- `words` gave the ten words "cause for which they gave the last full measure of" times from 95.9 to 96.0 s, which no person can say.
- `words and speakers` put the true words before this place up to 4 s too early, to make room for the added ones.
  So its times look plausible, and a reader cannot see the problem.

So this model can complete a known text from memory.
One recording showed this, and the test does not tell how often it occurs.

### Speech that is not there

| Clip | General model | `words and speakers` | `words` | `plain` |
| --- | --- | --- | --- | --- |
| Silence, 60 s | Nothing | "I'm going to" (3 of 3) | Nothing | Nothing |
| Pink noise, 60 s | Nothing | "Sí." (3 of 3) | Nothing | Nothing |
| Piano, 60 s | Nothing | "哎" (2 of 3) | "音乐" | Nothing |
| Piano, 327 s | Nothing | Nothing | Not tested | Not tested |

In the time file below, the general model and `words and speakers` wrote no words in the gaps between the speech.

### Refused text

The general model refused the German clip in 4 of 5 requests: 400, `recitation`, "Request blocked due to copyright/recitation content".
The text is in the public domain.
The general model wrote seven shorter German pieces of the same recording, in the time file below, in each of three runs.
The speech model refused nothing.

More requests to `v1/interactions` with the general model show what has an effect.
Each audio request used a range of the German clip:

| Request | Answered |
| --- | --- |
| Transcript of the full 176 s | 0 of 4, and 1 of 9 with the requests before |
| Transcript of 88 s | 5 of 6 |
| Transcript of 44 s | 8 of 8 |
| "Write the exact words of the speaker", 176 s | 0 of 1 |
| A summary in English, 176 s | 1 of 1 |
| An English translation of all the words, 176 s | 1 of 1 |
| The first paragraphs of the same novel, with no media | 0 of 2 |

A refused answer has the status 400 and the body `{"error": {"message": ..., "code": "recitation"}}`, with no count of tokens.
Thus the test does not tell if the service bills a refused request.
These requests cost 0.49 USD, without the refused ones.

## The times

The time file has 537 s: 26 pieces of speech from the clear speech, the play and the German text, each between two pauses of the source.
Before each piece is a gap of 3 to 28 s of silence, quiet pink noise or piano, so the start of each piece is known.
`silencedetect` of ffmpeg (-35 dB, 0.45 s) found the pauses.
The words of each piece come from an answer of the speech model for the full source, and only the first words of a piece have an effect on the result.

| | General model | `words and speakers` |
| --- | --- | --- |
| Pieces with a time of their own | 25 of 26 | 26 of 26 |
| Median error | 0.3 to 0.5 s | 0.08 s |
| Largest error | 1.0 s | 0.3 s |
| Direction | Early by 0.3 to 0.5 s, because it gives full seconds | Late by 0.08 s |

`words` had a largest error of 0.5 s, and it wrote parts of two of the German pieces in English.

P is the clear speech, T is the play, and V is the German text.
Each entry gives the seconds of the source file, then the length and the kind of the gap before the piece.
The noise is `anoisesrc` with `a=0.02` and seed 1.
The piano of entry number k, counted from 0, starts at 60 + 3k seconds of the recording.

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

| | General model | `words and speakers` |
| --- | --- | --- |
| Clear speech (191 s) | 4 to 9 s, 0.019 USD | 3 to 4 s, 0.010 USD |
| Play (443 s) | 20 to 26 s, 0.067 USD | 8 to 9 s, 0.027 USD |
| Film (555 s) | 19 s, 0.072 USD | 8 s, 0.030 USD |
| Japanese (219 s) | 16 to 27 s, 0.049 USD | 5 s, 0.012 USD |
| One hour of the clips with speech | About 0.5 USD | 0.19 USD |

The cost of the general model for the same clip changes by up to two times between runs, because its thought tokens change.
The numbers count each input token at the full price.
Some repeated requests of the general model used cached tokens, so their true cost was a little lower.

## What an option needs

`lmt transcribe --model gemini-transcribe-1` now stops with `unknown_model`, because the toolkit sends each request to `v1`.
For an option, the toolkit needs:

- Requests to `v1beta`, with `generation_config` and with no system instruction.
- Lines from the list of words: a new line at a new speaker or a pause.
- The start of the part, added to each time.
- A stop for a YouTube URL before the request, because the service gives no error.
- Parts of at most 15 minutes, which the default of 10 minutes already gives.
- A text in the result and in the skill that tells the three risks: lost text, added text, and words in a part with no speech.

The mode for it is `words and speakers`, because each other mode has no speakers or no times.

## The limits of this test

- There is one recording for most conditions, and most texts are well known, so a model can know them.
  This helps both models, and the cylinder shows it for the speech model.
- The speech model gave the same text in almost all repeated runs, so three runs of it are one piece of evidence and not three.
- No person listened to the clips.
  The statement about the cylinder comes from the answers for the full clip and the cuts, and from the word times.
- The bad copy is made from a clean recording, and a real home tape can be worse.
- The published words do not show each change that a reader or a singer made.
