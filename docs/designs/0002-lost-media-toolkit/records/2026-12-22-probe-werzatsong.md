# 2026-12-22: probe of WerZatSong

The question: can an agent install and run WerZatSong (`https://github.com/Nel80s/WerZatSong`) on the computer of a user, as a part of an investigation?

The tests ran on 2026-12-22 on Ubuntu 26.04 (x86-64, 12 threads, 31 GB of memory), with version 3.5.0 at commit `245ea12`.
Each command ran without root rights, in a scratch folder, with an environment that held no secret.
I read the parts of the code that start programs, load the fingerprint sets and call the network, and not each line of the program.

## The answer

- **The fingerprint mode: yes, on Linux x86-64, the one system of this test.**
  It asks nothing, and it found the song in a cut of 15 s, also with moderate noise.
- **Its engine also runs alone, with no Node.js.**
  The engine is a Python program in the same repo, and it gave the same hash counts as the full program.
- **The Shazam mode: it works in part, and its status is not reliable.**
  In 8 runs it gave the status `found` 6 times, and 3 of these named a different recording.
  A limit on the skew of each part removed these 3 answers, but it kept one other name that I could not verify.
- **The AudioTag and MusicBrainz modes: they did not run.**
  Each one needs its own free key.

## 1. What it needs

The README asks for Node.js 20, Python 3.13, FFmpeg, Rust and C++ build tools.
Rust and the C++ tools were not necessary here: each Python package except `docopt` comes as a wheel, and `docopt` is plain Python.
Row TL2 of `2026-12-21-research-tools.md` and the facts for MA2 in `2026-12-21-research-music-and-audio.md` say that the install needs these tools.

Node.js, npm and ffmpeg can also come from PyPI: `nodejs-wheel` gives `node` and `npm`, and `imageio-ffmpeg` gives ffmpeg.
WerZatSong starts ffmpeg by the name `ffmpeg`, and the file of `imageio-ffmpeg` has a different name.
Thus a link or a copy with the name `ffmpeg` must be on `PATH`.

| System | Result |
| --- | --- |
| Linux, x86-64 | Installed and used, with the Node.js and ffmpeg of the system, and also with all parts from PyPI |
| Linux on ARM; macOS on ARM and on Intel; Windows on x86-64 | Not run. `uv pip compile` finds a wheel for each package except `docopt`, on Python 3.13 and 3.14 |
| Windows on ARM | Not run. `isal` has no wheel. The README says that the program works without `isal`. `shazamio-core` also has no wheel for this system |

| Step | Time | Disk |
| --- | --- | --- |
| Clone with `--depth 1`, then `npm install` with Node.js from PyPI, from an empty cache | 9 s | About 40 MB, without the cache |
| Python packages in a virtual environment, from an empty cache | 15 s | 190 MB |
| The full program by section 5, from an empty cache: install, set and first search | 29 s | 374 MB for the `uv` cache |
| The engine alone by section 5, from an empty cache: install and first search, without the set | 19 s | 39 MB for the clone, 354 MB for the `uv` cache |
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
- `shazamio` makes a signature of the audio on the computer and sends the signature, and not the audio.
- `shazamio` sends the User-Agent of a random Android phone, and the address of the request names an iPhone.
  A comment in its code says that only the User-Agent of an app gets an answer.

## 3. The fingerprint mode

### The sets

The sets are at `https://wzs.cosine.club`, a plain list of folders and files with no log-in.
The site gives 5,289 files and 893.4 GB.
I read the first page and 16 folder pages.
They list 919 files, from 0.4 MB to 23.5 GB, and the median size is 23 MB.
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
- The time increases with the number of sets, because the program loads each set for each search.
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
A different program that loads a set can be without this protection.

## 4. The Shazam mode

The maintainer decided on 2026-12-22 that the program can use its own client: "Let the maintainers of that handle the integration with Shazam but we can use that as well".
There were 8 runs, one for each sample, with 18 parts of 12 s in total.
The service refused no request, and no run showed a dialog.
The program sends at most 3 parts in 60 s, so most of each long time is a wait after the run before it.
The songs are by Kevin MacLeod (CC BY 4.0), and Apple's catalogue has each one.
A cut of 30 s is from the middle of the song, and a cut of 15 s starts at 60 s.

| Sample | Status | Answer | Correct | Skew of each part | Time |
| --- | --- | --- | --- | --- | --- |
| "Monkeys Spinning Monkeys", 30 s | `found` | The song, by Kevin MacLeod & Kevin | Yes | 0.0002, 0.0000 | 4.5 s |
| "Sneaky Snitch", 30 s | `found` | "Happy Snitch" by Ponkiland | The recording, but not the name | 0.0000, 0.0000 | 52 s |
| "Fluffing a Duck", 30 s | `found` | "Maliya Mile Aao Na Re" by Nitesh Kumar | No | 0.0080, -0.0035, and 0.0000 for a third song | 54 s |
| "Carefree", 30 s | `found_once` | The song, by Kevin MacLeod | Yes | 0.0000, and 0.0487 and -0.0078 for two other songs | 54 s |
| "Carefree", 30 s, noise at 10 dB | `found` | The song, by Kevin MacLeod | Yes | -0.0001, -0.0003, and -0.0073 for a different song | 54 s |
| "Carefree", 15 s | `found` | "人心伤了只有疼 (伴奏版)" by Yanyan Qiao | No | -0.0154 | 2 s |
| "Carefree", 15 s, noise at 10 dB (the first run) | `found` | The same wrong song | No | -0.0118 | 2 s |
| Pink noise, 30 s | `not_found` | None | Yes | None | 54 s |

To judge the answers, I compared Apple's previews of the named songs with the four songs, in the engine of section 3.
The previews of the wrong songs gave no match, but a preview is only 90 s of a song.
"Happy Snitch" is the recording of "Sneaky Snitch": Shazam gave the positions 53.3 s and 62.3 s, which are those of the parts in the original.

- **The four clean samples of 30 s.**
  Two got the correct title and artist, and only one of the two had the status `found`.
  One got the correct recording under a different name, and one got a wrong song.
- **Two parts that agree do not separate the answers.**
  The program asks for this from 24 s, and "Fluffing a Duck" passed it with a wrong song.
- **A limit on the skew helps, but it is not a proof.**
  With a limit of 0.001 to each side for each part, 8 of the 15 parts with an answer stay.
  Seven of them are the correct recording, and the 7 parts above the limit are all wrong.
  The other one is a piece of 651 s by The Pocket Gods for "Fluffing a Duck", and I could not verify it.
  The program gives only the mean, which hides this: 0.0023 for "Fluffing a Duck".
- **The limit has a cost.**
  A comment in the code of `shazamio` says that a limit of 0.001 refused 23 of 28 wrong answers and 15 of 611 correct ones.
  That test used the larger of the time skew and the frequency skew, and `windows` gives only the time skew.
  The limit also refuses a correct answer for a tape that runs fast or slow.
- **The length and the noise.**
  The clean cut of 15 s got the same wrong song as the first run, so the noise was not the cause.
  Below 24 s one part is sufficient for `found`, so a short sample has no check.

## 5. The shortest commands

The commands are for a POSIX shell, and I did not write a form for Windows.
None of them shows a dialog.

First, get one set in the two routes.
`curl` needs `-L`, because the site answers with a redirect, and without it the file is empty.

```bash
mkdir -p sets
curl -L -o sets/part-01.pklz "https://wzs.cosine.club/librarymusic/YouTube%20Audio%20Library%20(Part%2001).pklz"
```

### The engine alone

This route needs `uv` and `git`.
It gets one fixed commit, and it gives ffmpeg from PyPI the name `ffmpeg`.

```bash
git init -q WerZatSong
git -C WerZatSong fetch -q --depth 1 https://github.com/Nel80s/WerZatSong.git 245ea120a119868967aab8f03ee8452093755608
git -C WerZatSong checkout -q FETCH_HEAD
mkdir -p bin
ln -sf "$(uv run -q --no-project --python 3.13 --with imageio-ffmpeg python -c 'import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())')" bin/ffmpeg
```

Then search one set for one or more audio files:

```bash
PATH="$PWD/bin:$PATH" uv run -q --no-project --python 3.13 --with docopt --with joblib --with numpy --with psutil --with scipy -- python WerZatSong/libs/audfprint/audfprint.py match --dbase sets/part-01.pklz --min-count 5 --max-matches 75 --search-depth 10000 --shifts 4 song.wav
```

- The output has one JSON line for each position of a match, or a line `NOMATCH`, so one song can have many lines.
  `common_hashes` is the number of aligned hashes, `total_hashes` is the raw number, and `match_time` is the position.
- Judge a match by the two numbers, because aligned hashes alone mislead.
  The telephone sample had 19 of 104 and was correct, and a different recording had 19 of 801 for a wrong song.
  By the README, 13 aligned hashes with a share of 10%, or 25 with 5%, are PROBABLE, and 45 with 2% are STRONG.
- On the six samples of section 3 it gave the same numbers as the full program.
  It gives no label, and it does not name the person who made the set.
- It reads one set in each run, so more sets need a loop.

### The full program

This route needs `uv`, `git` and an `ffmpeg` on `PATH`.

```bash
git clone --depth 1 https://github.com/Nel80s/WerZatSong.git
cd WerZatSong
uv run --no-project --python 3.13 --with nodejs-wheel -- npm install --ignore-scripts
mkdir -p input database/librarymusic
```

Put the audio file in `input/` and the set in `database/librarymusic/`, then search:

```bash
uv run --no-project --python 3.13 --with nodejs-wheel --with-requirements requirements.txt -- node werzatsong.js --audfprint --folder librarymusic --no-discord --no-prompt
```

- With neither `--no-discord` nor `--no-prompt`, the program waits for a Discord address.
  With a closed input, it stops with exit code 1.
- `--check` in place of the mode examines the install and changes nothing.
  It gives exit code 0 when all is ready, and 1 when a part is missing.

## 6. What a live test can check

A test in `uv run task live` can have these steps, with the route that the skill gives.

1. Install the fixed commit.
2. Get the 62 MB set.
   Status 200 and a file that is not empty show that the site works.
3. Search a clean cut of "Carefree".
   The answer must name "Carefree - Kevin MacLeod.mp3" at 60 s.
   A second sample that the set does not hold must give no match.
   The test must read the output, because the exit code is 0 in the two cases.
4. For the Shazam mode, if it is selected: send the clean 30 s of "Monkeys Spinning Monkeys", and read `_shazam_activity.jsonl`.
   The title must be correct, and each part in `windows` must have a skew below 0.001 to each side.
   `rate_limited`, `no_answer` and `error` show a problem of the service.

A live test runs only when a person starts it, so it does not tell us on the day when the program stops.
The packages from PyPI have no fixed versions in these commands, so a new version can also be the cause of a failure.

## 7. The project

| Fact | Value |
| --- | --- |
| Licence | MIT, on `main` since 2026-12-03. `audfprint` is MIT, and `fpcalc` is LGPL 2.1. GitHub shows "Other" because the file has an added paragraph |
| Age | First commit 2025-03-26 |
| Stars and forks | 26 and 4 |
| People | GitHub counts 4 contributors: 28, 16, 8 and 1 commits. 87 of the 140 commits are from a bot that updates the credits |
| Activity | Work in March, June and July 2025, one commit to the README in March 2026, then 31 commits in November and December 2026. Version 3.5.0 is of 2026-12-21 |
| Defects | 0 open. 1 issue and 9 pull requests in total, all closed |
| Tests, releases, tags | None. The one workflow updates the credits |
| Versions of its packages | `requirements.txt` gives a limit only for `shazamio`, and git ignores `package-lock.json` |
| `audfprint` of Dan Ellis, the source of the engine | 630 stars, last commit in September 2019 |
| `shazamio` | 1,062 stars, MIT, last change 2026-12-21, no open issue and 1 open pull request |

WerZatSong is not "a large project that people maintain well", as `AGENTS.md` asks.
The point for it is its use: of the 546 pages of songs that were solved in 2026, 146 name it (row MA2).

## Recommendation

1. **Give the fingerprint search in the skill, with the engine alone.**
   It is an optional step for an unidentified song, after the usual searches.
   It needs the maintainer's exception to the rule on large projects.
   Use one fixed commit that passed the live test, because the project has no releases and no tests.
2. **Give the Shazam mode only as a source of leads, if the maintainer accepts the exception in the PRD.**
   The agent uses a clean sample of 30 s or more, and it ignores the status.
   It reads the skew of each part, and it keeps a part below 0.001 to each side, which loses a tape at the wrong speed.
   It compares the named song with the sample, and the name can be that of a copy.
   The test is small: four songs of one composer.
   `scripts/shazam.py` is Python and prints each part, so this mode can possibly run without Node.js, but I did not test that.
3. **Leave out the AudioTag and MusicBrainz modes**, because each one needs a second key.
4. **Add the live test of section 6 in the same change.**
   Remove the text of the skill when the test fails and the project does not correct the cause.

The skill must also tell the agent three things:

- Select one set that fits the song, and tell the user its size before the download.
- Load a set only with the engine of WerZatSong, because of the pickle.
- Listen to the match before it is a find, because a low number of aligned hashes can be chance.

## What this means for the PRD

- **"Each unofficial interface of a service"**, in the list "What goes".
  The fingerprint search agrees with this line: it calls no service, and the sets are files on a public site.
  The Shazam mode is such an interface.
  If the skill gives it, the line needs an exception that names it, because the PRD does not hold the decision of 2026-12-22.
- **"Each tool comes from install level 1 or 2 of PRD 0001."**
  The engine is a Python tool from a git address with packages from PyPI, which is near to level 1.
  The full program needs npm packages, which is level 4, and PRD 0001 asks for evidence that no easier tool does the same work.
  The engine alone is easier for the fingerprint search, but the one tested Shazam route needs an exception for level 4.
- **"The one key is `GEMINI_API_KEY`"** excludes the AudioTag and MusicBrainz modes.
- **"A match of a fragment against a known file, by audio fingerprint"** is in "Not part of this PRD".
  The engine does almost the same work, so the PRD must name it as an exception.
