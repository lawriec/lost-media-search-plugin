# 2026-12-21: research on avenues, tools

A research report for the full pass over the skill, from an agent that the build started.
The maintainer decides which candidates go into the skill.

## What I read

- The skill: `SKILL.md`, `techniques/audio-and-video.md`, `techniques/identifying-media.md`, `techniques/media-forensics.md`, `sources/video-sites.md`, `sources/web-archives.md` and `media/games-and-web.md`, with a grep for each tool name over the full folder.
- The design: `docs/toolkit.md`, the PRD 0002, and the options of `lmt` in its source.
- The state of about 65 repositories, from the public GitHub API with no log-in, and about 120 package names, from the JSON API of PyPI.
- The text of the Lost Media Wiki and of the Lostwave wiki on Fandom, through their APIs.
- Eight web searches, before the shared search budget ended.
- Tests on this computer with audio, video and SWF files that I made.
  No media of other people was downloaded.
- All live checks are from 2026-12-21.

Two limits of this report:

- Reddit was not read, because Arctic Shift was down.
  So the evidence for r/DataHoarder and r/lostmedia is missing.
- "Stars" and "last commit" come from the GitHub API, and they show activity and not quality.

## Candidates

"ffmpeg of the skill" is the binary in the PyPI package `imageio-ffmpeg` 0.8.2, which the skill and `lmt` use now.
"uvx tested" means that the package started on Python 3.13 on Linux x86_64.

| ID | Tool | What it does that the toolkit and the skill do not | Who uses it for this work (evidence URL) | State | Install level | Fits the PRD rules? | Verdict | Skill file |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TL1 (high) | Chromaprint in the ffmpeg of the skill: `-f chromaprint -fp_format raw` | Finds a short fragment in a long recording, with the time. My test found a noisy telephone-band 20 s cut in 10 minutes at the exact time (243.3 s). It also found a clean copy with 4% more speed, with a weaker match. | Searchers match unknown songs with fingerprints: `https://lostwaves-finest.fandom.com/wiki/WerZatSong`. The Chromaprint README warns that it is made for almost identical audio: `https://github.com/acoustid/chromaprint` | Commit 2026-12-16, 1,460 stars, licence mixed | In the ffmpeg of the skill, but only in some builds: see "too thin or wrong" | Yes: local, no key. The PRD lists a fragment match as an idea that needs evidence. | Candidate for lmt | `techniques/audio-and-video.md` |
| TL2 (high) | WerZatSong | Compares an unknown song with a community database of fingerprints (audfprint). Its other modes ask AudioTag, AcoustID and Shazam. | The Lostwave wiki lists about 100 songs that it identified, for example *Esoteron*: `https://lostwaves-finest.fandom.com/wiki/WerZatSong` | Commit 2026-12-21, 26 stars, licence not clear to GitHub | System install: Node.js, Python, Rust and C++ tools. The full database has hundreds of GB. | Partly. The audfprint mode is local. The Shazam mode is an unofficial client, and two modes need a free key. | Name in the skill as a community service: ask its users to run the song. Do not run it. | `techniques/identifying-media.md` |
| TL3 (high) | ffmpeg filters `asetrate`, `atempo`, `rubberband` | Correct the speed or the pitch of a copy. The skill says "correct the speed" and gives no command. | The Wow! signal "recording" showed its true source after a speed change: Lost Media Wiki, "Wow! signal (non-existent audio recording of interstellar radio signal; 1977)" | Part of ffmpeg | In the ffmpeg of the skill. `rubberband` is missing on macOS arm64 and 32-bit Windows, but the other two are always there. | Yes | Name in the skill, with one line | `techniques/media-forensics.md` |
| TL4 (high) | PhotoRec and TestDisk | Recover deleted files from a disk, a card or its image. | Deleted sectors of a studio disk gave files of a cancelled *Dark Knight* game: `https://gamingbolt.com/cancelled-the-dark-knight-game-adaptations-pre-production-files-and-videos-discovered`. A wiped floppy gave the *EarthBound* text: `https://kotaku.com/earthbound-secrets-discovered-on-ancient-floppy-disk-1847037678`. Neither page names the program. | Commit 2026-12-06, 2,742 stars, GPL-2.0 | System install | Yes, but the user has the disk | User runs it. The main advice: make an image first, and write nothing to the disk. | `techniques/preservation-and-copyright.md` and `techniques/contacts.md` |
| TL5 (high) | ProjectorRays | Opens protected Shockwave and Director files (`.dcr`, `.dxr`, `.cct`), and gives the Lingo source and an editable file. | A fan recovered sounds, sprites and scripts of a LEGO game: `https://snathanieladams.com/2024/01/revisiting-lego-drome-racing-challenge.html` | Release 0.2.0 of 2023-10, commit 2026-12-17, 314 stars, MPL-2.0 | Windows program, or a build from source | Yes | User runs it, next to JPEXS | `media/games-and-web.md` |
| TL6 (medium) | DirPlayer | Plays Shockwave files with no plug-in, as Ruffle does for Flash. | Its own page only: `https://github.com/igorlira/dirplayer-rs`. No lost media find was seen. | Release 0.8.1 of 2026-08-18, 429 stars, GPL-3.0 | Browser extension or desktop program | Yes | User runs it | `media/games-and-web.md` |
| TL7 (high) | TVmaze API | The episodes that aired in a country on a date, back to at least 1985, with channel and time. 1995-10-05 in the US gave 15 programmes. Useful to date a recording from its neighbours. | A Lost Media Wiki article compares an episode with its TVmaze list: "Kaput & Zösky "Arid-Zona" (lost episode of French-Canadian animated series; 2002)" | Service, data CC BY-SA 4.0, 20 calls in 10 s: `https://www.tvmaze.com/api` | Web service | Yes: official, no key, no account | Name in the skill, with one line. The old lists are far from complete. | `media/film-and-tv.md` |
| TL8 (medium) | ImageHash (perceptual hash) | Tells if two frames are the same picture after a new encode. In my test the same frame had distance 0, and another scene had 32. | Its own page: `https://github.com/JohannesBuchner/imagehash`. The PRD names "frame hash" as an idea. No lost media use was seen. | 5.0.3 of 2026-12-13, 3,901 stars, BSD-2-Clause | PyPI wheel, uvx tested | Yes | Candidate for lmt, together with TL1 | `techniques/audio-and-video.md` |
| TL9 (medium) | MVSEP, and Demucs for a local run | Separates the voice from the music, so that a person can hear words. | Searchers isolated the voice of an unknown track with MVSEP, and one heard the correct title word "Montecarlo": `https://lostwaves-finest.fandom.com/wiki/Verso_Montecarlo` | MVSEP: service, HTTP 200. Demucs: 4.1.0 of 2026-07-11, MIT; the first repository is archived. | Web service with an upload, or a PyPI wheel with a large model | MVSEP: the user uploads; terms not read. Demucs: no, because the PRD has no local models. | Name MVSEP in the skill, user runs it | `techniques/identifying-media.md` |
| TL10 (medium) | AudioTag (`audiotag.info`) | A second music recogniser, which takes a file of 15 to 45 s or the address of a video. It is a web page, so it needs no phone. | It is a mode of WerZatSong: `https://github.com/Nel80s/WerZatSong` | Service, HTTP 200, about 48 million tracks by its own count | Web service. Its API needs a free key. | The web page: yes, for the user. The API: no, a second key. | User runs it, after Shazam | `techniques/identifying-media.md` |
| TL11 (medium) | bkcrack | Opens an old ZIP file with a lost password, when 12 bytes of one file in it are known. It works only for the old ZipCrypto form. | A prototype of *Tommy Thunder* was in a ZIP with a password until someone cracked it in 2007: Lost Media Wiki, "Tommy Thunder". The article does not name the program. | Release 1.8.2 of 2026-12-20, 2,257 stars, Zlib | Binary from GitHub | Technically yes. There is a legal question about access, so the user decides. | User runs it, for a file that the user can lawfully open | `sources/file-hosts-and-torrents.md` |
| TL12 (medium) | vhs-teletext | Reads the teletext pages in a tape recording. The pages held news, weather and TV listings of that day, so they can also date a tape. | The Digitiser pages came back in this way: `https://www.alphr.com/life-culture/1002880/the-teletext-salvagers-how-vhs-is-bringing-teletext-back-from-the-dead/` | Commit 2026-02-02, 236 stars, GPL-3.0 | System install, and a capture of the raw signal. A normal video file does not have it. | Yes, for a tape owner | Name in the skill as a fact: do not discard a European tape. The site `teletextarchaeologist.org` takes tapes. | `techniques/media-forensics.md` |
| TL13 (medium) | ffmpeg filters `readeia608` and `readvitc` | Read closed captions (line 21) and the studio time code from the top lines of a full-height capture. | The filter documentation: `https://ffmpeg.org/ffmpeg-filters.html`. No lost media use was seen. | Part of ffmpeg | In the ffmpeg of the skill, in all 7 builds | Yes. Not tested with a real tape. A video site or a crop removes the lines. | Name in the skill, one line | `techniques/media-forensics.md` |
| TL14 (medium) | Siegfried (`sf`) | Names the format of a file with a wrong or no extension, from the PRONOM list of the UK National Archives. | Made for archivists: `https://github.com/richardlehane/siegfried` | 1.11.9 of 2026-09-27, 280 stars, Apache-2.0 | Binary from GitHub. PyPI has another project with the same name. | Yes | User runs it. For an agent, TL15 is easier. | `media/games-and-web.md` |
| TL15 (medium) | puremagic | Names a file type from its first bytes, for example a capture with the wrong MIME type. | Its PyPI page: `https://pypi.org/project/puremagic/`. No lost media use was seen. | 2.3.0 of 2026-11-16, MIT | PyPI wheel, pure Python, uvx tested | Yes | Name in the skill, one line | `sources/web-archives.md` |
| TL16 (medium) | Deark | Opens many old picture, archive and disk formats, such as Print Shop, Autodesk Animator, Amiga ANIM, `Thumbs.db` and ARC. | Its format list: `https://github.com/jsummers/deark/blob/master/formats.txt`. No lost media use was seen. | Commit 2026-12-16, 232 stars | Windows binary, or a build from source | Yes | User runs it | `media/games-and-web.md` |
| TL17 (medium) | gallery-dl | Reads picture sites and boards that yt-dlp does not read, with metadata. | Its site list: `https://github.com/mikf/gallery-dl/blob/master/docs/supportedsites.md`. No Reddit evidence was possible today. | 1.32.22 of 2026-12-04, 20,962 stars, GPL-2.0 | PyPI wheel, uvx tested | Partly. Public pages are correct, but some sites need cookies or a log-in, which the PRD forbids. | Name in the skill, for public pages only | `sources/forums-and-old-web.md` |
| TL18 (medium) | waybackpack | Downloads all captures of one address in one call. `lmt wayback --get` gets one capture in each call. | Its own page: `https://github.com/jsvine/waybackpack` | 0.6.4 of 2024-05-15, commit 2025-04-21, 3,253 stars, MIT | PyPI wheel, uvx tested | Yes. But it does not share the wait time of `lmt`. | Candidate for lmt: an option that gets each changed capture | `sources/web-archives.md` |
| TL19 (medium) | ReplayWeb.page | Opens a WARC or WACZ file in the browser, so a user can look through a saved site. | Its own page: `https://replayweb.page/` | Commit 2026-12-20, 1,021 stars, AGPL-3.0 | Web page, HTTP 200 | Yes | User runs it. For an agent, `warcio` starts with uvx, and `lmt` has it as a dependency. | `sources/web-archives.md` |
| TL20 (low) | MediaInfo | Gives the encoder settings and the scan order, which the ffmpeg summary does not always give. | `https://mediaarea.net/MediaInfoOnline` | Commit 2026-12-20, 2,109 stars, BSD-2-Clause | Web page, or PyPI `pymediainfo` 8.0.0, whose wheels are platform builds of 11 MB. Start not tested. | Yes | Name in the skill only if the ffmpeg summary is not sufficient | `techniques/media-forensics.md` |
| TL21 (low) | Maigret, Sherlock | Look for one user name on many sites, to find an uploader. | Their own pages: `https://github.com/soxoj/maigret`. No lost media use was seen. | 0.6.7 and 0.16.2, both active, 42,129 and 123,792 stars, MIT | PyPI wheel, both uvx tested | Install: yes. Conduct: a doubt, because they collect data on a private person and send requests to hundreds of sites. | Leave out as a default. The user can decide for one uploader. | `techniques/contacts.md` |

## Jobs that no tool does

Each job is work that searchers do by hand, and a small command could do it.

| ID | Job | Evidence that searchers do it | How a command could do it | What I tested |
| --- | --- | --- | --- | --- |
| TL-J1 (high) | Find a fragment in long recordings: a full tape, a radio show, a film | WerZatSong exists for this job, with about 100 results. | Fingerprint each file once, slide the fragment along it, and give the best times with the error. | About 10 lines with numpy found the time. The wrong sound had 0.51 bit errors, and the correct one 0.22. |
| TL-J2 (high) | Read the addresses and file names inside a `.swf` file | *Spore 2D* does not start, because one XML file is missing. A searcher found its address with a decompiler: Lost Media Wiki, "Spore 2D (partially found promotional Flash game...)". The skill tells the agent to do it, but it gives no command. | Decompress the file, list the text, make full addresses, and look for each one in the archives. | 3 lines of Python read the names from a `CWS` file that I made. An LZMA file (`ZWS`) and a `.dcr` file need more work. |
| TL-J3 (medium) | Get each changed version of a page, and show what changed | The skill gives this as a manual step ("get each of them and compare them"). `waybackpack` exists for the first half. | `--get all` with `--collapse digest`, then a text difference with dates. | Not tested. |
| TL-J4 (medium) | Collect all media addresses from all captures of a site | Steps 2 to 5 of "Media inside an archived site" are manual. The tool ShiDang lists the archived files of a site by extension: `https://github.com/Babala745/shidang-lost-media` (4 stars, Windows). | One host list, a filter on extension and MIME type, then the player addresses in the HTML. | Not tested. |
| TL-J5 (medium) | Compare the tones of a recording with other recordings of the same station | A 10 kHz line in the spectrogram showed that "Subways of Your Mind" came from NDR: `https://lostwaves-finest.fandom.com/wiki/Subways_Of_Your_Mind` | List the narrow constant lines in a recording, with exact Hz and level, for two or more files. | Not tested. The skill can start with prose and `showspectrumpic`. |

- TL-J1 is the only job here with strong evidence and a proven method.
- TL-J2 can start as a code block in `media/games-and-web.md`, as the rule "start with prose" asks.

## What the skill has too thin or wrong

- **The search of the Lost Media Wiki reads only titles by default** (`sources/wikis.md`, "Search").
  The search `Chesluk` gave 0 results, and the same search with `srwhat=text` gave the correct article.
  The words are in the text of "Creep - The Last Tube".
  The skill gives no line with `srwhat=text`, so an agent can record a false dead end.
- **The ffmpeg builds are not the same on each platform.**
  I read the build options in the seven wheels of `imageio-ffmpeg` 0.8.2.
  Chromaprint is only in Linux x86_64, Linux arm64 and Windows arm64.
  It is not in Windows x86_64, in 32-bit Windows, or in the two macOS builds.
  So a command for TL1 needs its own fingerprint code, or it does not work for most users.
- **`techniques/audio-and-video.md` tells the agent to use only its own ffmpeg lines to examine a file.**
  This stops the use of good filters in the same binary, such as those of TL3 and TL13.
- **`techniques/media-forensics.md` gives no command for a speed correction.**
  For a 22.05 kHz file, `-af "asetrate=22050*1.04,aresample=22050"` made a copy that plays 4% faster in my test.
  A factor below 1 makes the copy slower.
  The trap: the number must be the sample rate of the file.
  With 44100 on a 22.05 kHz file, a 20 s cut became 10.4 s, with no error message.
- **The tone table does not tell the agent to compare stations.**
  A tone can identify one broadcaster, as TL-J5 shows.
- **`techniques/identifying-media.md` names only phone apps for a recording.**
  It has no web recogniser, no fingerprint community and no voice separation (TL2, TL9 and TL10).
- **`media/games-and-web.md` names Shockwave, but it gives no Shockwave tool.**
  JPEXS and Ruffle are for Flash only (TL5 and TL6).
- **No file covers deleted data on old disks** (TL4).
  A contact who says "I wiped it" can still have the media.
- I found no defect of `lmt` in the parts that I read.
  I did not run `lmt`.

## Checked and not proposed

- **Do not fit the rules.**
  - DiscordChatExporter (12,586 stars): its README says that automation of a user account is against the terms of Discord and can cause a ban.
  - ShazamIO (1,062 stars): its PyPI text calls it a "reverse engineered" API.
  - Deezer API: it answered with no key, but its terms speak of approved developers with credentials, and forbid local copies.
  - AcoustID: it needs an application key, and each lookup needs a user key from 2027-01-01.
    It takes the fingerprint and length of a whole file.
  - OpenSubtitles API: HTTP 403 with no key.
  - Whoxy domain history: the demo hides personal data, and full records need an account.
  - Telethon and other Telegram clients: the library needs an account, from general knowledge and not checked.
- **Local models, which the PRD excludes.**
  RapidOCR, PaddleOCR, EasyOCR and Tesseract read text in frames, but Gemini and the agent do this now.
- **A server or a program that must stay on.**
  changedetection.io (36,572 stars), RSS-Bridge (9,418 stars) and ArchiveBox (29,244 stars) are good, but an agent session ends.
  `sources/marketplaces.md` has the alerts of the sites, which need no server.
- **`lmt` or yt-dlp does it already.**
  waybackurls, gau, cdx-toolkit, waybackpy and pywb list captures.
  The Ruby wayback-machine-downloader copies a full site: the first one had its last commit in 2024-02, and the fork `StrawberryMaster/wayback-machine-downloader` is active.
- **Old or weak.**
  audfprint has had no commit since 2019-09, and videohash has had no release since 2022-05.
  The PyPI packages `chromaprint`, `siegfried`, `ccextractor` and `binwalk` are other or old projects, so do not install them by name.
- **The ffmpeg filter `signature`** (video fingerprint) is in all builds.
  It gave no match in my two tests with made video, so I do not propose it.
- **PySceneDetect** starts with uvx, but it found only 1 cut in my made video of 30 scenes.
  This is not a fair test of real video, and `lmt frame --every` covers the need.
- **Special hardware.**
  vhs-decode and ld-decode are in the skill already.
  vhs-decode is also on PyPI and starts with uvx.
- **Low value.**
  Panako, SoundFingerprinting, czkawka, magika, librosa, Essentia, ExifTool, QCTools, CCExtractor, Comskip, unar and 7-Zip work, but I saw no lost media find that needed one of them.
  iTunes Search, Radio Browser, RDAP and the text search of Open Library answered with no key, but they add little to the databases that the skill names.
- **Phrase search.**
  YouGlish and PlayPhrase opened (HTTP 200), but I did not test a search.
  Filmot is in the skill, and nine articles of the Lost Media Wiki name it, so its place there is correct.

## Not found, and refusals

- Arctic Shift: "Technical difficulties" for each request.
- GDELT: HTTP 429 for the first request, and again some minutes later.
  I stopped.
- MusicBrainz: HTTP 503 "busy" for two ISRC searches.
- `whatsmyname.app` and `yarn.co`: HTTP 403.
  `watzatsong.com`: HTTP 403.
  The Medium article on a recovered Shockwave game: HTTP 403.
- `crt.sh`: HTTP 502.
- The GitHub repository of WhatsMyName is archived.
- The wiki text search gave 0 results for "spectrogram", "reverse image search", "brute force", "closed captions", "deleted files" and "WHOIS".
  Articles seldom name the tool of a find, so this is weak evidence that nobody uses such tools.
- The permission system refused one combined command, and I did not try it in another form.
  It was a start test of `tesseract-bin`, `rapidocr`, `opf-fido`, `pymediainfo`, `ffmpeg-binaries` and `librosa`, together with `lmt --help`.
  So these packages are not tested.
  `tesseract-bin` and `ffmpeg-binaries` are not well-known projects, so they were outside the limits of the task.
  It was an error to put them in the command.
- The shared web search budget ended, so the communities of digital preservation were not searched.
