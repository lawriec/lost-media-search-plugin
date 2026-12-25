# 2026-12-24: research for the comparison of recordings

The research for `lmt compare` and issue #195, by the agent that built the command.
[The specification](../spec-media.md) holds the interface, and `docs/media.md` tells how the command works now.

## The answer in short

- The selected technique aligns two rows of features, one of the sound and one of the picture, with a search over the speed.
  It needs only `numpy` and the ffmpeg of the toolkit, which the toolkit has.
- It gave the correct parts on the six cases of the issue, with a simulated camera for case 2.
- No technique of the list does all six cases without a search over the speed and an alignment around it.
- Of the measured techniques, only the marks of the sound and the change of the picture cells had each window correct with the two cameras.
- Two recordings of 2 hours needed 157 s and 1.3 GB, on a computer that also did other work.

## The material

All films came from the Internet Archive, as direct downloads.

| Material | Item | Licence |
| --- | --- | --- |
| Sintel | `Sintel` | CC BY 3.0 |
| Big Buck Bunny | `BigBuckBunny_124` | CC BY 3.0 |
| Elephants Dream | `ElephantsDream` | CC BY 3.0 |
| Tears of Steel | `Tears-of-Steel` | CC BY 3.0 |
| The Big Picture 426, 351, 723 and 470, a TV show of the US Army | `TheBigPicture426`, `TheBigPicture351`, `TheBigPicture723`, `TheBigPicture470` | Public domain |
| Other uploads of 426, 351 and 723 | `youtube-0m69GrYZ7Qc`, `youtube-L-1-INXtxF0`, `youtube-9zCHBr7tj9w` | Public domain or CC BY 3.0 |
| Apollo 11, a tape from Sydney and a restored clip, of NASA | `ap11_goddard_HSK_1st_5_mins`, `youtube-nKan9ws1hUo` | Public domain |

ffmpeg made the copies of the cases from parts of 6 minutes.

| Case of the issue | Short name | Material |
| --- | --- | --- |
| 1, another quality, size and codec | `low` | Sintel, small and with much compression |
| 1, with a cut picture | `crop` | Sintel with cut edges |
| 2, a camera in front of a television | `cam` | Simulated: perspective, room, shake, lens, noise, exposure, echo and hum |
| 2, a worse camera | `cam2` | The same with a small television and very low quality |
| 3, another speed | `pal`, `slow` | 25/24 and 0.965 |
| 4, only one of the two agrees | `dub`, `mute`, `sound` | Another sound, no sound, no picture |
| 5, shared parts at other places | `parts` | Two mixes that share 40 s and 12 s |
| 6, different recordings | `neg` | Three pairs of different films |
| 6, different episodes | `N1`, `N2`, `N3` | Pairs of different episodes of The Big Picture |
| 6, one opening and one ending | `470` | 426 against 470 |

There is no real pair for case 2.
I looked on the Internet Archive, at NASA and on Wikimedia Commons.
The film of a monitor at Honeysuckle Creek is under copyright.
The item `RCARacingCountry` has a camera copy, but its uploader is not the owner, so its licence is not correct, and I did not download it.

## The techniques

Each technique gave one row of features for each step of time.
One program compared windows of 10 s of the first file, each 5 s, with each place in the second one.
The tables use the correct speed for each technique, so they show the features alone.

- A cell gives the windows whose best place is the true one, then the median score at the true place, and in brackets the score of the worst 5%.
- "Wrong" is the highest score at a wrong place, in all cases and in the three pairs of `neg`.
- "Seconds" is the processor time for the rows of 2.2 hours of media, without the decoder.
- The error of the time of a correct window had a median below 0.1 s for each technique, apart from PDQ with a camera.
- `mute` gives the numbers of `dub`, because it has the same picture.

### The sound

| Technique | `low` | `crop` | `cam` | `cam2` | `pal` | `slow` | `sound` | `parts` | Wrong | Seconds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Marks, window 0.5 s, step 125 ms (selected) | All, 0.76 (0.73) | All, 0.82 (0.79) | All, 0.53 (0.29) | All, 0.49 (0.28) | All, 0.78 (0.74) | All, 0.79 (0.76) | All, 0.85 (0.81) | All, 0.70 (0.68) | 0.15 | 4.5 |
| Marks, window 0.25 s, step 64 ms | All, 0.72 (0.69) | All, 0.79 (0.75) | All, 0.41 (0.22) | All, 0.38 (0.20) | All, 0.74 (0.71) | All, 0.75 (0.71) | All, 0.83 (0.76) | All, 0.62 (0.60) | 0.12 | 4.4 |
| Chromaprint | All, 0.93 (0.87) | All, 0.97 (0.95) | All, 0.46 (0.23) | 70 of 71, 0.45 (0.23) | All, 0.97 (0.95) | All, 0.97 (0.95) | All, 0.98 (0.95) | All, 0.84 (0.80) | 0.31 | - |

Landmarks, which are pairs of peaks in the spectrum, give a count of equal pairs and no score.
A window is correct with five pairs or more at the true place.

| Technique | `low` | `crop` | `cam` | `cam2` | `pal` | `slow` | `sound` | `parts` | Wrong |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Landmarks, at the correct speed | 35 of 35 | 35 of 35 | 33 of 35 | 32 of 35 | 35 of 35 | 35 of 35 | 35 of 35 | 3 of 3 | 3 pairs |
| Landmarks, with no search over the speed | 35 of 35 | 35 of 35 | 33 of 35 | 32 of 35 | 0 of 35 | 0 of 35 | 35 of 35 | 3 of 3 | 3 pairs |

- **Selected: the marks with a longer step.**
  Each window of each case is correct, and the worst score with a camera is two times the best wrong score.
  They need a quarter of the rows of the marks of `lmt find-clip`, which has a step of 32 ms.
- **Marks with a step of 64 ms: not selected.**
  Their results are as good, but the search has two times the rows.
- **Chromaprint: not selected.**
  With a camera, its worst scores (0.23) are below its best wrong score (0.31), so no limit divides them.
  Only the Linux build of the ffmpeg of the toolkit has it, not the ones for macOS and Windows, so it also needs a new dependency.
- **Landmarks: not selected.**
  They have almost no wrong place, but they lost windows with the two cameras.
  They also need the search over the speed, with new peaks for each speed.

### The picture

| Technique | `low` | `crop` | `cam` | `cam2` | `pal` | `slow` | `dub` | `parts` | Wrong | Seconds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Change of 36 cells (selected) | All, 0.97 (0.93) | All, 0.83 (0.74) | All, 0.91 (0.76) | All, 0.81 (0.63) | All, 0.97 (0.91) | All, 0.98 (0.92) | All, 1.00 (1.00) | All, 0.97 (0.94) | 0.44 | 5.0 |
| Difference hash (`dhash`) | All, 0.92 (0.82) | All, 0.57 (0.46) | 43 of 71, 0.27 (0.00) | 13 of 71, 0.18 (0.00) | All, 0.94 (0.81) | All, 0.94 (0.83) | All, 0.99 (0.97) | All, 0.95 (0.93) | 0.60 | 2.0 |
| Hash of the cosine transform (`phash`) | All, 0.91 (0.83) | All, 0.57 (0.48) | 45 of 71, 0.16 (0.00) | 3 of 71, 0.00 (0.00) | All, 0.92 (0.76) | All, 0.93 (0.79) | All, 0.99 (0.96) | All, 0.94 (0.92) | 0.42 | 4.8 |
| PDQ, the hash in vPDQ and TMK | All, 0.83 (0.69) | All, 0.21 (0.13) | 14 of 71, 0.00 (0.00) | 1 of 71, 0.00 (0.00) | All, 0.87 (0.59) | All, 0.88 (0.64) | All, 0.98 (0.94) | All, 0.91 (0.88) | 0.24 | 2.7 |
| Order of the brightness of 16 cells | All, 0.99 (0.95) | All, 0.92 (0.84) | 48 of 71, 0.40 (0.02) | 10 of 71, 0.21 (0.00) | All, 0.99 (0.94) | All, 0.99 (0.96) | All, 1.00 (0.99) | All, 0.99 (0.99) | 0.88 | 1.3 |
| Curve of the mean brightness | All, 1.00 (0.95) | All, 0.99 (0.93) | 20 of 71, 0.38 (0.08) | 15 of 71, 0.24 (0.00) | All, 0.99 (0.95) | All, 0.99 (0.95) | All, 1.00 (1.00) | 6 of 8, 0.99 (0.00) | 0.97 | 0.5 |
| Times of the cuts | 25 of 70, 1.00 (0.00) | 28 of 70, 1.00 (0.00) | 1 of 70, 0.00 (0.00) | 1 of 70, 0.00 (0.00) | 19 of 70, 0.82 (0.00) | 20 of 70, 0.79 (0.00) | 33 of 70, 1.00 (0.00) | All, 1.00 (0.91) | 1.00 | 2.8 |

With the mean change of the cells left in, an earlier form of the selected technique gave only 11 of 35 for `cam`.

- **Selected: the change of the cells.**
  The command removes the still edges, subtracts the mean change and compares the changes of 36 cells.
  It is the only one that has each window of each case.
  A film hash of Haitsma, Oostveen and Kalker uses the same idea, with signs of differences between blocks.
- **Hashes of a frame, and the order and the curve of the brightness: not selected.**
  They have all windows of `low`, `crop`, `pal` and `slow`, but a camera changes the picture too much for them.
- **Times of the cuts: not selected.**
  Many windows of 10 s have only a few cuts, so a wrong place can have the score 1.00.
- **vPDQ: not selected.**
  Its hash failed with the two cameras.
  Version 0.2.5 has only its source on PyPI, its build stopped here with an error, and its page says that Windows does not work.
- **TMK: not selected.**
  It gives one value for a full file and no place of a shared part, so it cannot do case 5.
  I measured the first level of it with `numpy`: 0.99 for `low`, `pal` and `slow`, 0.78 for `crop`, 0.42 for `cam` and 0.33 for `parts`, but also 0.30 for two different films.
  Version 0.1.1 of `tmkpy` did not build here.
- **Phase correlation: not selected.**
  It finds the shift between two frames that are known to be a pair, so it can only prove a place that another technique found.
  Its peak at the true time was 0.62 for `low`, but 0.11 for `cam`, below the 0.14 of 5% of the wrong pairs.
- **The `signature` filter of ffmpeg: not selected.**
  Each build of the toolkit has it, so it needs no dependency.
  But two films of 6 minutes, at 320 x 240 and 25 frames a second, needed 31 to 58 s and 0.75 to 1.5 GB.
  Its memory grows with the length, so 2 hours need about 15 to 30 GB.
  With its own limits, at 160 x 120 and 12.5 frames a second, it reported a match of 18 s in 3 minutes of `pal`, and none for `low`, `crop`, `cam` and `parts`.

### Techniques that the list does not have

| Technique | Reason |
| --- | --- |
| Panako, a sound fingerprint that also finds other speeds | It needs Java, and its licence is the AGPL |
| audfprint and audalign | They are landmarks, which have a row above, in small projects |
| Networks for copies of a video, such as the ones of the VSC 2023 contest | They need a model, and the command uses none |
| Votes for a time shift, and paths through a matrix of scores | They are the step after the features. The selected search uses the same idea: windows on one line |
| Dynamic time warping | It lets each moment have its own speed, so different recordings also get a path. A copy has one speed |
| Repeated clips in a TV stream, with patches of colour | A camera and an old tape change the colours |
| Intro Skipper of Jellyfin | It uses Chromaprint |
| Matching of points with OpenCV | It needs a large library, and it compares pairs of frames, so 2 hours are too much work |
| Mains hum and timecode | They date a recording, and a copy often has lost them |
| `videohash` and `ImageHash` | They hold the hashes that have a row above |

## The criteria in their order

| Technique | 1: correct on the six cases | 2: dependency | 3: time and memory for 2 hours | Removed by |
| --- | --- | --- | --- | --- |
| Marks of the sound and change of the picture | Yes, together | None | 157 s and 1.3 GB, measured | Selected |
| Chromaprint | No: `cam`, and `dub` has no equal sound | A program or a library | Not measured. The rows are smaller | 1 |
| Landmarks | No: some windows of `cam`, and `dub` | None | Not measured. New peaks for each speed | 1 |
| Hashes of a frame, order, curve, cuts | No: `cam`, and `sound` has no picture | None | Not measured. The same decoder, and the rows need seconds | 1 |
| vPDQ | No: `cam` | A package that does not build here | Not measured | 1 |
| TMK | No: `cam` and `parts` | A package that does not build here | Not measured | 1 |
| Phase correlation | No: `cam` | None | Too much work for each pair of frames | 1 |
| `signature` | No: `low`, `crop`, `cam`, `parts` | None | About 15 to 30 GB, estimated from 6 minutes | 1 |

I did not run the other techniques on 2 hours, because criterion 1 had removed them.
The decoder needs most of the time, and it is the same for each technique that reads both streams.

## The search over the speed

- Without it, `pal` and `slow` failed with each technique of the sound.
- Sound: steps of 0.01 from 0.90 to 1.10.
  With an error of half a step, `slow` still gave 35 of 35.
- Picture: steps of 0.02.
  With an error of 0.02, the worst 5% of the scores was still 0.85.

## The limits of the score

Chance gives a high score for one window, and a lower one for a longer part.
In pairs of 29 minutes, the mean score of the best wrong part fell from 0.42 for one window of the picture to 0.23 for seven.
For the sound it fell from 0.13 for one window to 0.10 for three.
So the limits are for the score multiplied by the square root of the length in units of 10 s.
Chance stayed at or below 0.15 for the sound.
For the picture it stayed below 0.5 in pairs of 29 minutes, and it was 0.60 one time in the pair of 2 hours.
The limits are 0.30 and 0.20 for the sound, and 0.75 and 0.65 for the picture.
A `match` also needs a score of 0.25 for the sound and 0.40 for the picture.
Without this, a very long part with a score near chance gets a `match`: 0.14 for the sound reaches the strength 0.30 after 46 s.
The good windows of the two cameras had a worst 5% of 0.28 for the sound and 0.63 for the picture, above these scores.

Two rules came from tests with made material, after a review of the first version:

- Two different sounds with a beep each second got a `match` with 0.30, and two different films of one light got 0.70 and 0.80.
  So a part is `weak` when its score is below 0.90, and when each of five tested minutes keeps 0.70 of its score after a shift of 1 s to 30 s.
- A scene that is black in one copy must be in `only_in`.
  But a dark scene of `cam2` has only the noise of the camera in the copy, for 5 s.
  So content in only one of the two files divides a part after 10 s, and different content in the two files after 3 s.

## A short clip in a long recording

`lmt find-clip` and `lmt compare` searched 54 clips of 10, 15 and 30 s in the 6 minutes of Sintel, from the sound of `low`, `pal` and `cam2`.
The two commands found each clip at the correct place.
`lmt find-clip` gave one of them the verdict `weak`, and all other verdicts of the two commands were `match`.
I did not test clips shorter than 10 s, which `lmt compare` refuses, or recordings of some hours.

## The results of the command

| Case | Result | Error of the times |
| --- | --- | --- |
| `low`, `crop` | One match for the full length, by the two, 0.96 and 0.83 | 0.1 s |
| `cam`, `cam2` | One match, by the two, 0.89 and 0.80 | 1.0 s at the start |
| `pal`, `slow` | One match, by the two, 0.96, speeds 1.042 and 0.965 | 0.2 s |
| `dub`, `mute` | One match by the picture, 0.99 | 0.1 s |
| `sound` | One match by the sound, 0.85 | 0.2 s |
| `parts` | The two parts of 40 s and 12 s, 0.97 and 0.91 | 0.2 s |
| `neg` | No part | |

| Real pair | Result |
| --- | --- |
| Two uploads of 351 | One match of the full 1,641 s by the two, 0.89 |
| Two uploads of 723 | One match of the full 1,731 s by the two, 0.99 |
| Two uploads of 426 | The sound matches for the full 1,731 s, 0.60. The picture matches in two parts, 0.88 and 0.86, because it differs for 7 s in the middle |
| 426 and 470 | Only the opening of 21 s matches by the picture, and two parts of the ending, 7.5 s and 17 s, by the sound. The picture of the ending is `weak`, just below the limit |
| `N1` | Two `weak` parts by the sound, together 52 s, scores 0.17 and 0.14. They are on one line at speed 1.00, so the two episodes probably have the same music under other voices |
| `N2`, `N3` | No part |
| Apollo 11 | Two matches and one `weak` part by the sound. The picture is upside down in a part of the tape, and the command does not find it |

- The start of `cam` and `cam2` misses 1 s, because the sound of the first second is silent and the noise of the room covers it.
- `only_in` of `cam` and `cam2` also has the first 7 s, and for `cam` 13 s near the end, although the copy is complete.
  Only one of the two streams agrees there, so a person must look at the part.
- A pair of 29 minutes needed about 50 s and 1.0 GB.

The pair of 2 hours holds the films and the shows in another order, and each file has material that the other one does not have.

- The result has nine parts, eight `match` and one `weak`, and each one is true: Big Buck Bunny with 723, Sintel, 426, and the opening and the ending that 426 and 470 share.
- `only_in` names 351, Tears of Steel, 470 and Elephants Dream, which only one file has.
  It also names the 7 s where the pictures of the two copies of 426 differ.
- The sound of 426 comes in two parts, with 3 s between them.
- The run needed 157 s and 1.3 GB, on a computer with 12 cores that also ran other work.
  Together with the full test suite of the repo, it needed 249 s.
  ffmpeg used 393 s of processor time of them, and 0.6 GB in its own process.

## Requests and money

- About 14 downloads, 22 requests for metadata and 6 searches at archive.org.
- 3 pages of nasa.gov, 1 request at commons.wikimedia.org, about 8 requests for metadata at pypi.org, and 10 web searches.
- No money.
