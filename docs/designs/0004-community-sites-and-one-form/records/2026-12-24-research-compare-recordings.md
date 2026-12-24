# 2026-12-24: research for the comparison of recordings

The research for `lmt compare` and issue #195, by the agent that built the command.
[The specification](../spec-media.md) holds the interface, and `docs/media.md` tells how the command works now.

## The answer in short

- The selected technique aligns two rows of features, one of the sound and one of the picture, with a search over the speed.
  It needs only `numpy` and the ffmpeg of the toolkit, which the toolkit has.
- It gave the correct parts on the six cases of the issue, with a simulated camera for case 2.
- No single technique of the list does all six cases without a search over the speed and an alignment around it.
  Only the sound rows and the picture rows below stayed far from chance with a camera.
- Two recordings of 2 hours needed 174 s and 1.3 GB, on a computer that also did other work.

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

Each technique gave one row of features for each step of time, and one program compared windows of 10 s of the first file with each place in the second.
"Correct" is the number of windows whose best place is the true one.
"Good" is the median score at the true place, and "wrong" is the highest score at a wrong place.

### The sound

| Technique | `crop` | `cam` | `cam2` | `pal` with the search over the speed | Wrong |
| --- | --- | --- | --- | --- | --- |
| Marks of `lmt find-clip`, step 32 ms | 36 of 36, 0.79 | 36 of 36, 0.41 | 36 of 36, 0.39 | 0.74 | 0.08 to 0.11 |
| The same marks, window 0.5 s, step 125 ms (selected) | See the results of the command | See the results of the command | 35 of 35, 0.50, and 0.26 for the worst 5% | 0.79 for `slow` | 0.10 to 0.14 |
| Chromaprint | 0.97 | 36 of 36, 0.45, and 0.22 for the worst 5% | 0.44, and 0.22 for the worst 5% | 0.97 | 0.26 to 0.28 |
| Landmarks: pairs of peaks in the spectrum | 35 of 35 for `low` | Not measured | 32 of 35 | 0 of 35 with no search over the speed | At most 3 pairs |

- **Selected: the marks with a longer step.**
  They need a quarter of the work of the marks of `lmt find-clip`, and their distance from chance is the largest with a camera.
- **Chromaprint: not selected.**
  Its worst good score with a camera is below its best wrong score.
  Only the Linux build of the ffmpeg of the toolkit has it, not the ones for macOS and Windows, so it needs a new dependency.
- **Landmarks: not selected.**
  They need the same search over the speed, and they lost windows with a poor camera.

### The picture

Each cell gives the windows whose best place is correct, and the median score at the true place.
"Wrong" is the highest score at a wrong place in all cases.

| Technique | `low` | `crop` | `cam` | `cam2` | `pal` | `parts` | Wrong |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Change of the brightness of 36 cells, without the still edges and the mean change (selected) | All, 0.97 | All, 0.83 | 35 of 35, 0.91 | 35 of 35, 0.78 | All, 0.97 | All | 0.27 |
| Difference hash (`dhash`) | 36 of 36, 0.92 | 36 of 36, 0.57 | 20 of 36, 0.30 | 6 of 36, 0.24 | 36 of 36, 0.94 | 5 of 5, 0.96 | 0.49 |
| Hash of the cosine transform (`phash`) | 36 of 36, 0.91 | 36 of 36, 0.57 | 25 of 36, 0.16 | 1 of 36, 0.00 | 36 of 36, 0.92 | 5 of 5, 0.95 | 0.42 |
| PDQ, the hash in vPDQ and TMK, made with `numpy` | 36 of 36, 0.84 | 36 of 36, 0.22 | 6 of 36, 0.01 | 0 of 36, 0.00 | 36 of 36, 0.87 | 5 of 5, 0.91 | 0.22 |
| Order of the brightness of 16 cells | 36 of 36, 0.99 | 36 of 36, 0.92 | 24 of 36, 0.39 | 4 of 36, 0.21 | 36 of 36, 0.99 | 5 of 5, 0.99 | 0.80 |
| Curve of the mean brightness | 36 of 36, 1.00 | 36 of 36, 0.99 | 9 of 36, 0.37 | 8 of 36, 0.22 | 36 of 36, 0.99 | 3 of 5, 0.77 | 0.97 |
| Times of the cuts | 11 of 35, 1.00 | 12 of 35, 1.00 | 1 of 35, 0.00 | 1 of 35, 0.00 | 8 of 35, 0.82 | 5 of 5, 1.00 | 1.00 |

With the mean change of the cells left in, the selected technique gave only 11 of 35 for `cam`.

- **Selected: the change of the cells.**
  It is the only one that stayed far from chance with the two cameras.
  A film hash of Haitsma, Oostveen and Kalker uses the same idea, with signs of differences between blocks.
- **Hashes of a frame and the order of the cells: not selected.**
  They gave all windows on `low`, `crop`, `pal` and `parts`, but a camera changes the picture too much for them.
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
Chance stayed at or below 0.14 for the sound.
For the picture it stayed below 0.5 in pairs of 29 minutes, and it was 0.60 one time in the pair of 2 hours.
The limits are 0.30 and 0.20 for the sound, and 0.75 and 0.65 for the picture.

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
| 426 and 470 | Only the opening of 21 s and the ending of about 28 s match |
| `N1` | Two `weak` parts by the sound, together 52 s, scores 0.17 and 0.14. They are on one line at speed 1.00, so the two episodes probably have the same music under other voices |
| `N2`, `N3` | No part |
| Apollo 11 | Two matches and one `weak` part by the sound. The picture is upside down in a part of the tape, and the command does not find it |

- The start of `cam` and `cam2` misses 1 s, because the sound of the first second is silent and the noise of the room covers it.
- A pair of 29 minutes needed about 50 s and 1.0 GB.

The pair of 2 hours holds the films and the shows in another order, and each file has material that the other one does not have.

- The result has nine parts, and each one is true: Big Buck Bunny with 723, Sintel, 426, and the opening and the ending that 426 and 470 share.
- `only_in` names 351, Tears of Steel, 470 and Elephants Dream, which only one file has.
- The sound of 426 comes in two parts, with 3 s between them.
- The run needed 174 s and 1.3 GB, on a computer with 12 cores that also ran other tests.
  ffmpeg used 413 s of processor time of them, and 0.6 GB in its own process.

## Requests and money

- About 14 downloads, 22 requests for metadata and 6 searches at archive.org.
- 3 pages of nasa.gov, 1 request at commons.wikimedia.org, about 8 requests for metadata at pypi.org, and 10 web searches.
- No money.
