# 2026-12-22: the review of the full skill

A record of the one review of the skill `lost-media-search` after the full pass over its four folders.
The four sessions of that pass each wrote one folder, so nobody had read the skill as one thing.
Six agents each did a part of the checks and changed nothing, and then one agent for each folder made the corrections.
The text before the review is at commit `ff94cbd`.
The number in the column "Check" is the number of the list below.

## The checks and their results

| Check | Result |
| --- | --- |
| 1. One home for each fact | An agent read all 38 files. 43 findings, corrected |
| 2. The routing table | Each file has one row. Nine rows did not tell all that the file has, or told a thing that it did not have. Corrected |
| 3. The reference rule | Each file was read one time by the agent of its folder. The entries with no next step got one |
| 4. Version 1.2.1 | 1,472 bullets, steps and rows compared. 17 items had gone out with no good reason, and 15 came back |
| 5. The research candidates | 585 IDs: 455 candidates, 10 errors and 120 dropped sites. None is missing as a whole, and more than 200 were read in the skill. Five parts came back |
| 6. The product rules | No line broke a rule on blocks, cookies, VPN products, `robots.txt`, money or keys. The text now tells that the user sends each request form |
| 7. The commands | 154 `lmt` commands, 119 `curl` lines, 38 `ia` lines, 5 `yt-dlp` lines and each ffmpeg line. All options exist. Four lines or statements were wrong |
| 8. The words | The status words were correct. "Rare", "interface", "login" and "off-air recording" went out for one name for one thing |
| 9. The addresses | See "The addresses" |
| 10. The regions | The two region files said it already |
| 11. The scripts | See "The scripts in the skill" |
| 12. The length of a sentence | See "The long sentences" |
| 13. The leads of the four sessions | See "The leads" |
| 14. The dead addresses | See "The addresses" |
| 15. Personal data | Two routes still gave the e-mail address of an uploader. See `SKILL.md`, the toolkit and `sources/` |
| 16. Pointers by subject | `docs/skill.md` permits them, and each pointer has one form: "The file about ...", "The file for ..." or "The directories" |

## The findings

### `SKILL.md`, the toolkit and the docs

| Check | File | Finding | Correction |
| --- | --- | --- | --- |
| 1 | `SKILL.md` | "The help of the program gives each option" was in 23 places of the reference files | One line here, and the copies are removed |
| 2 | `SKILL.md` | The row of the Internet Archive did not name the files inside disc images, and two pointers go there | Named |
| 2 | `SKILL.md` | The row about identifying media promised communities, which its file does not have | It names the song fingerprints |
| 2 | `SKILL.md` | The rows of the directories, file hosts, video sites, copyright, intake, foreign languages and print did not tell all | Corrected |
| 6 | `SKILL.md` | The rule on messages did not name a request form | The user sends a request form too |
| 8 | `SKILL.md` | "The official interface of the site" | "The official API of the site" |
| 15 | `toolkit/yt-dlp.conf` | For an item of the Internet Archive, yt-dlp wrote the e-mail address of the uploader into the data file | The options remove such an address from the uploader of a video and of its playlist, with two tests |
| 7 | `commands/wayback.py` | The help of `lmt wayback` did not name `playback_url`, which the skill uses | The help names it, with a test |
| 16 | `docs/skill.md` | No sentence on a pointer to a subject | One sentence |

### `sources/`

| Check | File | Finding | Correction |
| --- | --- | --- | --- |
| 15 | `internet-archive.md` | `ia metadata` printed the e-mail address of the uploader | The line has the `jq` filter `del(...)`, with the trap, and a rule for a computer with no `jq` |
| 15 | `internet-archive.md` | "Read the field `collection`" led to the open line | The line that prints only the collections |
| 7 | `web-archives.md` | A small `warc/revisit` capture was called no file | "Usually not the file", with the trap |
| 7 | `web-search.md` | The list of region engines looked complete, and the trap was not complete | "For example", and the trap names 360 Search and Quark |
| 7 | `web-search.md` | "With a region it gives nothing" was wrong for `bing` | The command refuses it with a region |
| 7 | `web-search.md` | Three texts repeated the help of `lmt search` | Cut |
| 7 | `file-hosts-and-torrents.md`, `web-archives.md` | Four placeholders had no quotation marks | Quotation marks |
| 7 | `file-hosts-and-torrents.md` | `\|` in a basic `grep` pattern | `grep -oE` |
| 6 | `libraries-and-records.md` | The actor of the form at `ask.loc.gov` was not clear | The user asks |
| 6 | `libraries-and-records.md`, `marketplaces.md` | Five more lines told the agent to ask a library, the owner of the rights or a seller | The user asks |
| 1 | `web-archives.md`, `file-hosts-and-torrents.md` (two), `lost-media-community.md`, `libraries-and-records.md` | Copies of "the help gives each option" | Removed |
| 1 | `web-search.md` | "`lmt search --help` gives each option" repeats `SKILL.md` | Removed |
| 1 | `wikis.md` | A second home of VIAF | Section and list line removed. The new lines are in `techniques/foreign-language.md` |
| 1 | `lost-media-community.md` | A second home of Academic Torrents | Pointer |
| 1 | `file-hosts-and-torrents.md` | The approval before a torrent repeated `SKILL.md` | Only the size, the folder and the fact about the provider |
| 1 | `marketplaces.md` | Kijiji and Gumtree have homes in the region files | Only Craigslist stays. The region files have the two others |
| 1 | `video-sites.md` | Three rows repeated region files | Pointer to the file for the region |
| 1 | `web-search.md`, `file-hosts-and-torrents.md` | "index of" was in the wrong file | Moved to "Open web folders" |
| 16 | `video-sites.md` | The text promised a line for Niconico | Only Dailymotion |
| 16 | `video-sites.md`, `forums-and-old-web.md`, `lost-media-community.md`, `marketplaces.md` | Pointers did not use the words of the routing table | "The directories", "The file for the region" |
| 8 | `web-search.md`, `file-hosts-and-torrents.md`, `directories.md` | "interface", "rare", "archive of Reddit" | "API", "obscure", "Reddit archive" |
| 3 | `libraries-and-records.md` | Indent error in HathiTrust | 4 spaces |
| 13 | `video-sites.md` | The Wayback Machine excludes V Live | Moved from the table to the entry of Justin.tv |
| 9 | `web-archives.md` | The step did not tell the HTTP 522 of Ghostarchive | Told |
| 9 | `web-archives.md` | The address of the archive of Norway moved | New address |
| 9 | `libraries-and-records.md` | `branddb.wipo.int` gives a script a challenge | Told, with the route |
| 9 | `directories.md` | The state of Reddit was absent | Told |
| 3 | `forums-and-old-web.md` | The Usenet copies had no way to get and search a file | Two lines, tested on one file |
| 3 | `forums-and-old-web.md` | The raw captures of Yahoo Groups had no next step | Use the archived web pages first, because an item title is only a date |
| 3 | `web-archives.md` | "Save the pages" did not tell how | Pointer to the file about preservation and copyright |
| 3 | `web-search.md`, `lost-media-community.md` | Two texts told the story of a test | Shorter, with the same fact |

### `techniques/`

| Check | File | Finding | Correction |
| --- | --- | --- | --- |
| 1 | `foreign-language.md` | VIAF had two homes, and the lines here lost capitals and accents | The command lines of the wiki file are here now, with the original scripts |
| 1 | `hoaxes.md` | A payment to a private seller was a copy | Removed. `sources/marketplaces.md:111-117` has it |
| 1 | `hoaxes.md`, `intake-and-records.md` | The steps for a witness were in two files | Pointer in the first file, full rule in the second one |
| 1 | `intake-and-records.md` | The brief gave five classes | It gives the four classes of `SKILL.md` |
| 1 | `intake-and-records.md` | Rules of the records were copies | Two short lines |
| 1 | `identifying-media.md` | "Search the old posts" was a copy | Removed. `sources/lost-media-community.md`, "Where to check first", has it, also for r/tipofmytongue |
| 1 | `contacts.md` | The archive of public broadcasting was a copy | Pointer to the file about film and TV |
| 1 | `contacts.md` | AV Geeks and Historic Films were in a file about people | Pointer. The two addresses are now in `media/small-media.md:63` and `media/film-and-tv.md:130` |
| 1 | `contacts.md` | Recordings by a university were only in the file for Canada | New line |
| 1 | `preservation-and-copyright.md` | Facts of Russia and North Korea | Rows removed. The two region files have the facts now |
| 1 | `audio-and-video.md` | The line for one channel was not in the home of ffmpeg | New line, with its use |
| 16 | `identifying-media.md`, `media-forensics.md` | Two pointers had no row | New words |
| 8 | `contacts.md`, `identifying-media.md`, `public-posts.md`, `media-forensics.md` | login, sample, off-air tape | log-in, snippet, a tape that a person recorded from the air |
| 1 | `hoaxes.md`, `preservation-and-copyright.md` | Two small copies | Removed |
| 6 | `identifying-media.md` | An upload to an image search with no question | "Ask the user first when the image is private" |
| 6 | `contacts.md`, two places | The browser with the sign-in of the user | "Ask the user first", with the reason |
| 7 | `audio-and-video.md` | The line for repeated fields printed all progress messages | `-nostats` |
| 7 | `contacts.md`, `foreign-language.md`, `identifying-media.md` | Placeholders with no quotation marks | Quotation marks |
| 7 | `records-requests.md` | `\|` in a basic `grep` pattern. The finding did not name this file | `grep -iE` |
| 7 | `intake-and-records.md` | The names of files had more than one form | New line about yt-dlp and ffmpeg |
| 3 | `contacts.md` | "Fans of the media" had no step | Ask the editors of the fan wiki and the owners of the fan sites |
| 3 | `media-forensics.md` | The copyright year and the background had no use or trap | Roman numerals, the trap of a later version, and the earliest year from the newest item |
| 3 | `public-posts.md` | A comma too many in the row of r/Lostwave | Removed |

### `media/`

| Check | File | Finding | Correction |
| --- | --- | --- | --- |
| 1 | all, except `print.md` | Six lines on the help of other programs | Removed. This includes `film-and-tv.md:162` |
| 1 | `film-and-tv.md` | The Library of Congress row repeated the file about libraries | The cell points to that file |
| 1 | `music-and-audio.md` | Step 3 did not name four techniques for a recording | It names them, and it points to the file about identifying media |
| 1 | `music-and-audio.md` | The step on the community post repeated the file about public posts | A pointer |
| 1 | `commercials-and-bumpers.md` | The search for a show reel had two homes | A pointer to the file about contacts. The trap stays |
| 1 | `small-media.md`, `film-and-tv.md` | Two sources from the file about contacts | AV Geeks and Historic Films are in |
| 1 | `film-and-tv.md` | "also for African films" was a copy | Removed |
| 1 | `film-and-tv.md`, `small-media.md` | Two copies of the rule on obscure media | Removed |
| 16 | `film-and-tv.md` | A pointer named no file | "The file about records requests tells how" |
| 16 | `games-and-web.md` | No pointer to the recordings of trade shows | A new item |
| - | `small-media.md` | An indent error | Corrected |
| 6 | `film-and-tv.md` | "Send the broadcaster" had no actor | The user sends the request |
| 6 | `film-and-tv.md` | The UCLA row and "A record that is not online" had the same problem | The user sends the message |
| 6 | `film-and-tv.md`, `small-media.md` | "write to" the Pathé foundation and the San Francisco museum | "ask" |
| 7 | `games-and-web.md` | The CDX line does not share the wait time of `lmt wayback` | A trap |
| 9, 14 | `print.md` | `independentvoices.org` is dead, and it was not the first site | The line for the archived first site |
| 9, 14 | `commercials-and-bumpers.md` | `nationalarchives.gov.uk/films/` is gone | The line for the archived list of films |
| 9 | `games-and-web.md` | The search of Unseen64 refuses a script | The fact and the next step |
| 9 | `film-and-tv.md` | The Classic TV Archive can give HTTP 429 | The fact and the next step |
| 9 | `music-and-audio.md` | The address of GEMA moved | The new address, which gave 200 |
| 13 | `games-and-web.md` | The archived Phoneky page has the description | The line for it |
| 3 | `commercials-and-bumpers.md` | "Posts on X" and "The trade press" did not tell how to search | A pointer for each one |
| 3 | `commercials-and-bumpers.md` | "Broadcasts that an archive recorded" did not tell which archive | A pointer to the file for the region |
| 3 | `commercials-and-bumpers.md` | The complaint reports had no source after 2003 | The archived rulings of the Advertising Standards Authority. The line ran with one advertiser |
| 3 | `commercials-and-bumpers.md` | The Ad-ID entry did not give the form of the code | 11 or 12 characters. The source is Wikipedia only |
| 3 | `music-and-audio.md` | Universal Production Music and The Pirate Archive had a refusal and no next step | Give the link to the user. The first one answered today, so its text says "can refuse" |

### `regions/`

| Check | File | Finding | Correction |
| --- | --- | --- | --- |
| 1 | `japan.md`, `russia-and-cis.md`, `europe.md`, `latin-america.md`, `canada-australia-new-zealand.md` (2), `south-and-southeast-asia.md` (2), `uk-and-ireland.md` | The help of other programs is repeated | Each copy is removed |
| 1 | `middle-east-and-africa.md`, `dubbing.md` | The search line for a Fandom wiki is in two region files | A pointer to the file about wikis, and the addresses stay |
| 1, 7 | `dubbing.md` | The line for one sound channel, with a plain `ffmpeg` | A pointer to the file about audio and video |
| 1, 10 | `china-and-korea.md` | The trap on the errors of the engines is repeated | The trap is a pointer. The names of the engines stay: Baidu, Sogou, Quark and 360search for `cn`, `hk` and `tw`, and Naver for `kr` |
| 1 | `russia-and-cis.md` | Soyuzmultfilm is in the file about copyright | A new entry in "Films and animation" |
| 1 | `china-and-korea.md` | North Korea is in the file about copyright | A new entry in "Korean archives, newspapers and video" |
| 1 | `south-and-southeast-asia.md` | The Pathé foundation has no address there | A pointer to the file about film and TV |
| 1 | `canada-australia-new-zealand.md` | Two general facts on copies and universities are repeated | Removed; the file about contacts is the home |
| 1 | `canada-australia-new-zealand.md` | The shops of Canada have no row | Kijiji is the first item of "Shops" |
| 1 | `middle-east-and-africa.md` | The search for copies of YouTube videos is general | A pointer to the file about video sites |
| 1 | `middle-east-and-africa.md` | The film archive in Pune has no address there | A pointer to the file for South Asia |
| 1 | `europe.md`, `uk-and-ireland.md`, `japan.md`, `middle-east-and-africa.md` | Small copies: `sort=old`, eBay UK, the Japanese networks, the captcha of Google Books | Removed or made shorter |
| 16 | `europe.md`, `south-and-southeast-asia.md` (3), `middle-east-and-africa.md`, `latin-america.md`, `canada-australia-new-zealand.md`, `dubbing.md`, `china-and-korea.md` | Nine pointers say "the guide on ..." | Each one has the form "The file about ..." or "The file for ..." |
| 8 | `canada-australia-new-zealand.md` (5), `europe.md`, `middle-east-and-africa.md`, `china-and-korea.md`, `russia-and-cis.md` (2), `japan.md`, `dubbing.md` (3) | "interface", "login", "off-air recording", "rare", "unknown dubs" | "API", "log-in", "recording from the air", "obscure", "lost dubs" |
| 6 | `canada-australia-new-zealand.md`, `uk-and-ireland.md` (2), `russia-and-cis.md` (2) | The text does not say who sends a form or a letter | The user sends it |
| 7 | `dubbing.md` | A placeholder with no quotation marks | Quotation marks |
| 7 | `canada-australia-new-zealand.md` | `\|` in a basic `grep` pattern | `grep -iE` |
| 7 | `russia-and-cis.md` | No output of the Yandex Video line can be a captcha | A trap with the link for the user |
| 7 | `russia-and-cis.md` | The Yandex Video line lost VK videos: on one live page, 4 of 8 were only in player addresses (`video_ext.php`) | A `sed` step makes a video address from the player address. Tested on that page: all 8 videos, and no `video_ext` |
| 9 | `russia-and-cis.md` | The site of Гостелерадиофонд often gives no answer | A trap |
| 9 | `europe.md` | ZEFYS answers a script | Moved from the table of refusals to the section on Germany, with the list of titles for the other papers |
| 9 | `canada-australia-new-zealand.md` | The catalogue of the Cinémathèque québécoise answers again | The HTTP 502 is removed |
| 9 | `canada-australia-new-zealand.md` | The entry on Tuvalu has no next step | The link for the user, and the archive to ask |
| 9 | `dubbing.md` | Dubbningshemsidan gives HTTP 403 | The state is corrected |
| 9 | `europe.md` | The guide of kb.dk answers again | "can give a script HTTP 503" |
| 9 | `russia-and-cis.md` | prlib.ru answers at times | "often gives" |
| 3 | `middle-east-and-africa.md` | Maspero Zaman: "search in the same way" pointed to another section | The full search address |
| 3 | `china-and-korea.md` | Weibo has no search route | `site:weibo.com` in a web search |
| 3 | `latin-america.md` | Estadão has an address only | What its search form does |
| 3 | `canada-australia-new-zealand.md` | CBC has a trap with no result for the search | An empty result does not prove that a programme is lost |
| 3 | `uk-and-ireland.md` | "Ask in Belfast" does not name the archive | "Ask PRONI" |
| 3 | `japan.md` | The part numbers of the Media Arts Database are in one long sentence | A list by kind: anime, games, manga |

## What came back into the skill

| Source | File | Entry |
| --- | --- | --- |
| Version 1.2.1 | `techniques/preservation-and-copyright.md` | How to copy a tape, a film, a disc and print safely |
| Version 1.2.1 | `techniques/audio-and-video.md` | A copy for viewing with no interlacing |
| Version 1.2.1 | `techniques/media-forensics.md` | DivX and Xvid, a pitch that rises and falls, reception with an aerial, the EXIF thumbnail, the data of PDF and Office files |
| Version 1.2.1 | `techniques/contacts.md`, `techniques/public-posts.md` | Venues, and a source behind a log-in or a payment |
| Version 1.2.1 | `media/film-and-tv.md`, `media/commercials-and-bumpers.md`, `media/games-and-web.md` | The Disney Channel schedule wiki, the Advertising Council Archives, and r/tipofmyjoystick |
| Version 1.2.1 | `media/music-and-audio.md` | The National Jukebox, and the ARChive of Contemporary Music |
| Version 1.2.1 | `media/print.md` | The publisher, a bookseller of the genre, and the paid archive of a magazine |
| Version 1.2.1 | `sources/libraries-and-records.md` | The copyright renewals of 1950 to 1977 as plain text |
| Version 1.2.1 | `sources/web-search.md`, `sources/video-sites.md` | Marginalia, and `site:tiktok.com` |
| Version 1.2.1 | `regions/dubbing.md` | Columbia TriStar often points to Madrid |
| Closed pull request 44 | `media/music-and-audio.md` | Beat Saber maps |
| Candidate GW20, a part | `media/games-and-web.md` | Kahvibreak, with its list of lost phone games. The record of `media/` says that it stayed out |
| The record of `regions/`, "TLS error" and "dead" | `regions/middle-east-and-africa.md`, `regions/south-and-southeast-asia.md` | İzlesene, and FINAS, whose server answers with an incomplete certificate |
| Candidates with "not checked", or with no good reason | `techniques/identifying-media.md` | AHA Music and Musipedia |

Two items of version 1.2.1 stay out, because Google refused the test: the operators `intext:`, `*` and `#..#`, and `site:x.com` with dates near a broadcast.
The API of Deezer stays out: its terms permit only approved developers, and MusicBrainz finds the same ISRC.
WerZatSong is in the skill by a later decision of the maintainer, so the records that say "stays out" are out of date.

Some new text is in no candidate and in no old version.
It is the archived rulings of the Advertising Standards Authority, the form of an Ad-ID code and two lines for a Usenet file.
It is also `site:weibo.com`, the search form of Estadão and the Roman numerals of a copyright year.
`spec-skill.md` lost two lines that are still true, for its length: the MIT licence, and the home of the start form.

## The addresses

The check of the full skill ran before the corrections, at 17:51 UTC.

| State | Count | Judgement |
| --- | --- | --- |
| gone | 2 | The text named both because they are dead |
| error | 48 | 8 temporary, 39 told in the entry, 1 with no word in its entry |
| refused | 159 | 2 had no word in their entry |
| not checked | 293 | None was written incorrectly |
| answers | 681 | 2 had moved, and 3 entries said that the site did not answer |

- The check finds an address with a scheme, and a code span that is only a host name, with or without a path.
- The two dead addresses were `independentvoices.org` and `nationalarchives.gov.uk/films/`.
  Each entry now gives a line of `lmt wayback` that reads the archived copy, which the check does not request.
  The gate did not change.
- `independentvoices.org` was also wrong: its archived pages show a name for sale.
  The first site of the collection was `voices.revealdigital.org`.

The check ran again on the corrected skill, at 19:10 UTC: gone 0, error 51, refused 166, not checked 299, answers 679.
Of the five new errors, two are İzlesene and FINAS, whose entries tell it.
Three are time-outs of `staroetv.su`, `tvp.netcollect.ru` and `multiki.arjlover.net`.
Of the 11 new refusals, five are addresses that came into the skill, and six are HTTP 429 of Wikipedia and Wikidata.

## The scripts in the skill

An agent took 31 scripts and lines out of the Markdown, with no change, and ran them on samples.
It ran `find_clip.py` 3,440 times, with made and real sound and ten seeds.

| Place | Finding | Correction |
| --- | --- | --- |
| `find_clip.py`, the code | Correct: 160 of 160 copies and 720 of 720 clips at another speed were at the correct place. The largest error was 0.56 s | None |
| Its table, "at least two times the next one" | 440 of 1,980 correct finds did not obey it, all of them music | The score of 0.25 alone is the limit. 600 clips of 10 s or more with no match gave 0.20 at most |
| Its table, "a different part of the same song" for 0.12 to 0.25 | A different part gave 0.25 or more in 53 of 80 clips | The row for 0.25 names it too |
| Its clip length, "10 seconds or more" | 38 of 40 clips of 120 s with a speed error of 0.5% gave less than 0.12. A clip of 3 s with no match gave up to 0.30, and not 0.20 | 10 to 30 seconds, with two traps |
| Its result for a file with no sound stream | The script stops, and the later recordings get no score | A trap |
| The line for closed captions | It joined the rows and printed NUL characters | A new line gives each row on its own line, and it keeps a row with italic text or an accent together |
| Constant tones, "10 dB or more is clear" | Noise alone gives 12 to 17 dB in 2 s | Use 20 seconds to 10 minutes |
| The comparison of two frames | Black bars gave 8 to 30, and the text said 20 or more | New limits, with a trap for frames with no detail |
| The names in a game file | On Windows, a complete file with LZMA gave no names. A name with a space loses its first part | The block gives the decoder no size, and it limits the output. A trap |
| The codes of the CRTC logs | `NRN` is "No recognized nationality" | Corrected |

A gate can run these scripts, and it is small, so it is in the change: `tests/toolkit/commands/test_skill_scripts.py`.
Its 13 tests take about 4 seconds, use no network and need `numpy` as a development package.
On the text before the correction, the test of the captions line failed.
With five errors that the agent put into a copy, seven tests failed.
It does not run the lines for frames, EXIF data and PDF files, because their packages are not in the test environment.

## The long sentences

The limit is 20 words for an instruction and 25 words for a description.
A script counted a code span and a text in parentheses as one word each.

| Part | Instructions before | Descriptions before | After |
| --- | --- | --- | --- |
| `SKILL.md` | 12 | 3 | Only the `description` field, which is not text of the method |
| `sources/` | 82 | 20 | 0 |
| `techniques/` | 27 | 12 | 0 |
| `media/` | 33 | 1 | 0 |
| `regions/` | 22 | 14 | 0 |

The script does not see an instruction inside a sentence, so the agents divided about 70 more when they read.

## The leads

| Lead | Result |
| --- | --- |
| The Soyuzmultfilm fact | Moved to `regions/russia-and-cis.md`. The fact on North Korea moved to `regions/china-and-korea.md` |
| The order of work for an unidentified song | The pointer finds its text in `media/music-and-audio.md` |
| Fondation Jérôme Seydoux-Pathé | The home is `media/film-and-tv.md`, and the region file points to it |
| The archive in Pune | Three uses, with the address only in the file for South Asia |
| The trade-show recordings (GW22) | Complete in `sources/video-sites.md`, and `media/games-and-web.md` points to it |
| `nick.com/tv/schedule`, and the line counts of `spec-skill.md` | One place only, and corrected |
| Captures of Twitter, Wikia, LiveLeak, Vidme, Plays.tv, the Disney guide and Spotify | Agree with the text. Arctic Shift gave HTTP 500 to one request |
| V Live | The Wayback Machine excludes it, so the entry moved. It is not known that Common Crawl has its pages |

## What was not verified

- `lmt commoncrawl` (HTTP 504), `ia search --fts` and `google cse` did not answer, and the list of files of `candystand.com` gave HTTP 503.
- The live pages of Musipedia, Marginalia, Phoneky, Unseen64 and the National Jukebox refuse a script.
  Archived copies confirm the functions of Musipedia, but not that its three search pages have no spam today.
- No source was opened for six parts of the entry on copies (TIFF or PNG, the disc image, the programs for audio CDs, the projector, the spine of a book, and nitrate film by post).
- No source was opened for DivX, reception with an aerial, Columbia TriStar, the publisher and the bookseller.
- The lines for captions and VITC did not run on a real tape, and no script ran on macOS.
- Each statement on `lmt ask` and `lmt transcribe` in `techniques/audio-and-video.md` and in `sources/video-sites.md` needs a check with the model service.

## Questions for the maintainer

1. Can the agent use the browser with the sign-in of the user at LinkedIn, Instagram and TikTok?
   The text now says "Ask the user first".
2. Does Musipedia stay?
   An archived copy of its start page had spam links.
   The entry gives only the three search pages, and tells the user to download nothing.
3. Are the logs of the Australian regulator ACMA, an idea of closed pull request 31, worth research?
4. Must the user approve a request to Save Page Now, which makes a public copy, and which the text now permits?
