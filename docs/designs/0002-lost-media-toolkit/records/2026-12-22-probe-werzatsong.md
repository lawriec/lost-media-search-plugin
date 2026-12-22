# 2026-12-22: probe of WerZatSong

The question: can an agent install and run WerZatSong (`https://github.com/Nel80s/WerZatSong`) on the computer of a user, as a part of an investigation?

The tests ran on 2026-12-22 on Ubuntu 26.04 (x86-64, 12 threads, 31 GB of memory), with version 3.5.0 at commit `245ea12`.
Each command ran without root rights, in a scratch folder, with an environment that held no secret.
I read the parts of the code that start programs, load the fingerprint sets and call the network, and not each line of the program.

## The answer

- **The fingerprint mode: yes.**
  From an empty folder to the first match took 29 s, with a set of 62 MB.
  It asks nothing, and it found the song in a cut of 15 s, also with moderate noise.
- **The Shazam mode: it runs, but its one answer was wrong.**
  It named a different song and gave the status `found`.
  A correct answer from this mode is not shown yet.
- **The AudioTag and MusicBrainz modes: they did not run.**
  Each one needs its own free key.

## 1. What it needs

The README asks for Node.js 20, Python 3.13, FFmpeg, Rust and C++ build tools.
Rust and the C++ tools were not necessary here: each Python package comes as a wheel, and `docopt` is plain Python.
This corrects the rows TL2 and MA2 of the records of 2026-12-21, which say that the install needs these tools.

Node.js, npm and ffmpeg can also come from PyPI: `nodejs-wheel` gives `node` and `npm`, and `imageio-ffmpeg` gives ffmpeg.
WerZatSong starts ffmpeg by the name `ffmpeg`, and the file of `imageio-ffmpeg` has a different name.
Thus a link or a copy with the name `ffmpeg` must be on `PATH`.

| System | Result |
| --- | --- |
| Linux, x86-64 | Installed and used, with the Node.js and ffmpeg of the system, and also with all parts from PyPI |
| Linux on ARM; macOS on ARM and on Intel; Windows on x86-64 | Not run. `uv pip compile` finds a wheel for each package, on Python 3.13 and 3.14 |
| Windows on ARM | Not run. `isal` has no wheel. The README says that the program works without `isal`. `shazamio-core` also has no wheel for this system |

| Step | Time | Disk |
| --- | --- | --- |
| Clone with `--depth 1`, then `npm install` with Node.js from PyPI, from an empty cache | 9 s | About 40 MB, without the cache |
| Python packages in a virtual environment, from an empty cache | 15 s | 190 MB |
| The commands of section 5 with an empty cache: install, set and first search | 29 s | 374 MB for the `uv` cache |
| ffmpeg from `imageio-ffmpeg` | Not measured alone | 165 MB |

No npm package has an install script, so `npm install --ignore-scripts` is sufficient.

## 2. The modes

| Mode | What it calls | Key |
| --- | --- | --- |
| `--audfprint` | A changed copy of `audfprint` in the repo, on the computer, with the sets in `database/`. No network | No |
| `--shazam` | `amp.shazam.com`, through the PyPI package `shazamio` 0.9.0 | No |
| `--audiotag` | `audiotag.info/api` | Yes, free account |
| `--musicbrainz` | `api.acoustid.org`, with the program `fpcalc` from the repo | Yes, free account |

- With no key, `--no-prompt` leaves the mode out with a warning.
  When no other mode is left, the exit code is 1.
- `shazamio` makes a signature of the audio on the computer and sends the signature, and not the audio.
- `shazamio` sends the User-Agent of a random Android phone, and the address of the request names an iPhone.
  A comment in its code says that only the User-Agent of an app gets an answer.
- The results can go to a Discord channel.
  `--no-discord` stops this.

## 3. The fingerprint mode

### The sets

The sets are at `https://wzs.cosine.club`, a plain list of folders and files with no log-in.
The site gives 5,289 files and 893.4 GB.
I read 17 of its folder pages, which list 896 files, from 0.4 MB to 23.5 GB, and the middle size is 23 MB.
Some are single sets (`.pklz`), and some are archives with many sets.

| Folder or file | Content | Size |
| --- | --- | --- |
| `librarymusic/`, `musrc/` | Stock music, one or more sets for each library | 0.4 to 342 MB each |
| `soundclick/` | SoundClick, 15 archives | 2.6 to 2.8 GB each |
| `reverbnation/` | ReverbNation, 124 archives and 5 folders | 1.8 to 3.2 GB for each archive |
| `weezy/` | One archive for each genre | 1.1 to 13 GB each |
| `ia-gracenote/` | 19 archives, and the name does not tell the source of the sound | 3.6 to 14.9 GB each |
| `nel/`, `Cr1TiKa7_s PKLZs/`, `acaruso/` | For the most part YouTube channels, one or more sets for each | 0.4 to 138 MB each |
| `WFMU_FINGERPRINTS.zip` | The radio station WFMU | 10.2 GB |
| `watzatsong.zip` | Posts of WatZatSong | 1.3 GB |

To select a set for a source:

- The file name or the folder name usually gives the source, for example `yt-<channel>.pklz`.
- `resources/credits/pklz-credits.tsv` in the repo has 23,632 rows of sources, with the YouTube channel ID, the address and the name of the set.
  A text search in this file finds the set of a channel with no network.
  18,931 of the rows have the mark `<UPLOADED>`.
- This file also names sets that I did not find on the pages that I read, for example those of the Free Music Archive and of ccMixter.
  The site has no search, and I did not open the archives.
- `--folder <name>` limits a search to one folder of `database/`.

### The test

The two sets were `librarymusic/YouTube Audio Library (Part 01).pklz` (62 MB, 4,998 tracks) and `(Part 02).pklz` (15 MB, 1,026 tracks).
The downloads took 12 s and 8 s.
The song was "Carefree" by Kevin MacLeod, from `incompetech.com`, with the licence CC BY 4.0.
Each sample is a cut of 15 s that starts at 60 s.

| Sample | Label | Aligned hashes | Position |
| --- | --- | --- | --- |
| The clean cut | VERY STRONG | 148 | 60.00 s, correct |
| White noise, 10 dB below the music | PROBABLE | 24 | 60.02 s, correct |
| The same, with only the telephone band (300 to 3,400 Hz) | PROBABLE | 19 | 60.02 s, correct |
| White noise as loud as the music | NO MATCH, but the correct song is in the file of the sample | 9 | 60 s, correct |
| Noise at 10 dB, and 3% faster | No candidate | None | None |
| A different song, which the sets do not hold | No candidate, correct | None | None |

- The run with 6 samples and 2 sets took 7 s.
  A run with one sample and one set took 3.5 s after the first run.
- The time grows with the number of sets, because the program loads each set for each search.
  One set needs about 1 s and about 470 MB of memory for each thread.
- A tape that runs at the wrong speed can hide a match.
  One test with one song does not give the limit.
- The exit code is 0 with a match and with no match.
  The console names a match only when it is STRONG or VERY STRONG, and gives a PROBABLE match as a count.
  Thus the agent reads `logs/<time>/!summary_high_matches_<time>.txt`, and then the file of the sample.

### The safety of a set

A `.pklz` file is a Python pickle, and a plain load of a pickle can run code.
The loader of WerZatSong accepts only its table class and 8 names of numpy.
I gave it a file that calls a different function, and it refused the file.
A different program that loads a set does not have this protection.

## 4. The Shazam mode

The maintainer asked for one run, so there was one run.
The sample was the 15 s cut of "Carefree" with noise at 10 dB.

| Fact | Value |
| --- | --- |
| Time | 2 s, one request, no dialog |
| Answer | "人心伤了只有疼 (伴奏版)" by Yanyan Qiao, a Mandopop song of 2020 |
| Status in `_shazam_activity.jsonl` | `found` |

The answer is almost certainly wrong.
I got the 90 s preview of the named song, whose length is 177 s, from the address in the answer, and compared it with the two sets in the fingerprint mode.
It gave no match with "Carefree", also after a correction of the speed.
The full song "Carefree" in the same run gave VERY STRONG with 3,083 aligned hashes.

Two facts explain the answer.

- A song of 24 s or more needs two parts that agree.
  A shorter one counts as found after one part, and the README says that one part can give a confident match for the wrong song.
- The answer had a skew of -0.0118, which is a difference in speed of about 1%, but the sample had the correct speed.
  A comment in the code of `shazamio` says that wrong answers often have a larger skew: a limit of 0.001 refused 23 of 28 wrong answers and 15 of 611 correct ones.
  WerZatSong writes the skew to its log, and it does not use it.

My sample was a weak test: it was short, it had noise, and I did not check first that Shazam knows the song.
Thus the run shows that the service answers, and it does not show how often the mode is correct.
A fair test needs a clean sample of 24 s or more.

## 5. The shortest commands

These commands need `uv`, `git` and an `ffmpeg` on `PATH`.
I ran them as they are here, in an empty folder and with no Node.js on `PATH`.
They showed no dialog.

```bash
git clone --depth 1 https://github.com/Nel80s/WerZatSong.git
cd WerZatSong
uv run --no-project --python 3.13 --with nodejs-wheel -- npm install --ignore-scripts
mkdir -p input database/librarymusic
curl -L -o "database/librarymusic/part-01.pklz" "https://wzs.cosine.club/librarymusic/YouTube%20Audio%20Library%20(Part%2001).pklz"
```

Put the audio file in `input/`, then search:

```bash
uv run --no-project --python 3.13 --with nodejs-wheel --with-requirements requirements.txt -- node werzatsong.js --audfprint --folder librarymusic --no-discord --no-prompt
```

- With neither `--no-discord` nor `--no-prompt`, the program waits for a Discord address.
  With a closed input, it stops with exit code 1.
- `--check` in place of the mode examines the install and changes nothing.
  It gives exit code 0 when all is ready, and 1 when a part is missing.
- `curl` needs `-L`, because the site answers with a redirect.
  Without it, the file is empty.
- `uv` puts its `python` first on `PATH`, so the program needs no setting for Python.

## 6. What a live test can check

A test in `uv run task live` can have these steps.
The first three took about 30 s in total here, from an empty cache.

1. Clone, install, and run `--check`.
   Exit code 0 shows that the install works.
2. Get the 62 MB set.
   Status 200 and a file that is not empty show that the site works.
3. Search a clean cut of "Carefree".
   `!summary_high_matches` must hold "Carefree - Kevin MacLeod.mp3".
   A second sample that the set does not hold must give no match.
   The test must read the file, because the exit code is 0 in the two cases.
4. For the Shazam mode, if it is selected: send one clean sample of 24 s or more, and read `resultStatus` and `song` in `_shazam_activity.jsonl`.
   `rate_limited`, `no_answer` and `error` show a problem of the service.
   A person must first find a song that gets the correct answer.

A live test runs only when a person starts it, so it does not tell us on the day when the program stops.

## 7. The project

| Fact | Value |
| --- | --- |
| Licence | MIT, since 2026-11-26. `audfprint` is MIT, and `fpcalc` is LGPL 2.1. GitHub shows "Other" because the file has an added paragraph |
| Age | First commit 2025-03-26 |
| Stars and forks | 26 and 4 |
| People | GitHub counts 4 contributors: 28, 16, 8 and 1 commits. 87 of the 140 commits are from a bot that updates the credits |
| Activity | Work in March, June and July 2025, one commit to the README in March 2026, then 31 commits in November and December 2026 |
| Last change to the code | 2026-12-21, version 3.5.0 |
| Defects | 0 open. 1 issue and 9 pull requests in total, all closed |
| Tests, releases, tags | None. The one workflow updates the credits |
| Versions of its packages | `requirements.txt` gives a limit only for `shazamio`, and git ignores `package-lock.json` |
| `audfprint` of Dan Ellis, the source of the engine | 630 stars, last change 2019-09-24 |
| `shazamio` | 1,062 stars, MIT, last change 2026-12-21, 1 open issue |

WerZatSong is not "a large project that people maintain well", as `AGENTS.md` asks.
The points for it are the results of the community (146 of the 546 songs that were solved in 2026 name it), and the sets, which the community makes for this program.

## Recommendation

1. **Give the fingerprint mode in the skill**, as an optional step for an unidentified song, after the usual searches.
   It needs the maintainer's exception to the rule on large projects.
   Use one fixed commit that passed the live test, because the project has no releases and no tests.
2. **Do not give the Shazam mode now.**
   Its one answer was wrong and had the status `found`.
   Decide again after a test with several clean samples of 24 s or more.
   If the skill gives it later, the skill must tell the agent to use 24 s or more, to distrust an answer with a skew above 0.001, and to compare the named song with the sample.
3. **Leave out the AudioTag and MusicBrainz modes**, because each one needs a second key.
4. **Add the live test of section 6 in the same change**, and remove the text when the test fails and the project does not correct it.

The skill must also tell the agent to select one set that fits the song, to tell the user its size before the download, and to load a set only with this program.

## What this means for the PRD

- "Each unofficial interface of a service" is in the list "What goes".
  The fingerprint mode does not touch this line: it calls no service, and the sets are files on a public site.
  The Shazam mode is such an interface, so the line needs an exception that names it.
  The decision of 2026-12-22 permits the use, but the PRD does not say it.
- "Each tool comes from install level 1 or 2 of PRD 0001".
  WerZatSong is a clone of a repo plus npm packages, which is level 4.
  Node.js from PyPI removes the extra install for the user, but the line still needs an exception.
- "The one key is `GEMINI_API_KEY`" excludes the AudioTag and MusicBrainz modes.
- "A match of a fragment against a known file, by audio fingerprint" is in "Not part of this PRD".
  WerZatSong is near to this idea, so the PRD must say that this one tool is in.
