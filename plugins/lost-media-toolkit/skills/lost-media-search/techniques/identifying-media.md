# Identifying media

This file tells how to name unidentified media from a memory, a frame, a sound or some words.

- Candidates and proof
- Chatbots
- A memory with no material
- Words
- A frame or a picture
- Photos and unidentified films
- Anime frames
- A recording of a song
- Fingerprint sets for a song
- A hummed tune
- What aired on a date
- StackExchange

## Candidates and proof

- A name is a candidate until a source confirms it: a frame, a credit, a listing or a clip.
- Show the user the evidence, such as a frame or a cover, and ask if it matches the memory.
  Only the person with the memory can confirm the match.
- Compare each detail of the memory with the candidate, and record each detail that does not match.
  A memory often joins two works, so a detail that no candidate has can come from a second work.

## Chatbots

- A chatbot invents titles, dates, episode numbers and plot details that sound correct.
  Its answer is not a source.
- This is also true for your own guesses.
  Find a source for a title that comes from your memory before you give it to the user.
- The identification communities reject information from chatbots.
  Do not put a chatbot answer in a post, and do not write that a chatbot suggested a title.

## A memory with no material

- **The first query.**
  Put the characters, the objects and the scenes in it first.
  The release date, the visual style and the place where the user saw it help less.
  Trap: one detail can be false, so drop each detail in turn and search again.
- **The frequent answers.**
  Read the FAQ of r/tipofmytongue before a post, because many requests have the same few answers.
  For example, a woman who sings "do do-do do" with no instruments is often "Tom's Diner".
- **A horror scene from childhood that no film has.**
  Search the anthology films and TV series of the era and the country.

## Words

- **A remembered line.**
  Search it in quotes.
  Trap: memory changes words, so also search the three to five most unusual words without quotes.
- **A lyric.**
  Search the line in quotes with the word "lyrics".
  Trap: people often hear a lyric wrongly, so also try words that sound the same.
- **A line of a film**: QuoDB (`www.quodb.com`) searches the lines of films.
  Its results load with JavaScript, so use the browser of the harness, or give the link to the user (checked 2026-12).
- **Text in a frame or a picture**: read each title, credit, sign or phone number, and search it.
  It is often more specific than the picture.

## A frame or a picture

1. Select the clearest frame.
2. Make several crops: the full frame, and each distinct part.
   A part can be a logo, a title, a character or the face of a performer.
   Remove black borders and subtitles.
   An engine matches the full composition, so each crop can find a different match.
3. Search each crop in Google Lens, Yandex Images and TinEye, because each engine has a different index.
   In TinEye, sort the results by the oldest, to find the first appearance of the image.
4. Record each engine, each crop and each result in the search log.

These engines need an upload or a public address of the image.

- When the harness has a browser, upload the image there.
  If not, give the user the image and the engines.
  Ask the user first when the image is private, because the engine gets a copy.
- When the image has a public address already, give the user these links, with that address in place of `<image URL>`:

```text
https://lens.google.com/uploadbyurl?url=<image URL>
https://yandex.com/images/search?rpt=imageview&url=<image URL>
https://tineye.com/search?url=<image URL>
```

- Do not open the Google Lens address yourself: give it to the user.
- TinEye refuses a script (HTTP 403, checked 2026-12), so give its link to the user.
- **An address for the image.**
  Use one that exists already.
  It can be a frame of an Internet Archive item or the image address of the source page.
  Trap: an upload to an image host makes the image public, and it can stay online.
  So ask the user before you upload their material.
- **Drawn art and illustrations**: the user can also upload the image to SauceNAO (`saucenao.com`).
- **An image that the user only remembers.**
  Make a rough picture of the cover, the title card or the logo, with the same layout, colours and shapes.
  Search with it.
  Change it with the corrections of the user, and search again.
- **Printed or drawn art that an engine does not match.**
  The art can be a copy of a photo.
  So make a version that looks more like a photo, and search with it.
  Trap: do not send the face of a private person to a face search engine.

## Photos and unidentified films

- **The first file name of a photo.**
  Find the oldest post of the photo, and take the file name from it, for example `Dsc00161.jpg`.
  Search this exact name on the web, in old posts, and in the archived addresses of likely sites.
  Trap: many cameras give the same names, so compare the picture.
- **Frames of unidentified films.**
  The Flickr account "Unidentified Films" of the Nitrate Film Interest Group has about 10,000 frames, at `https://www.flickr.com/photos/nfig/` (checked 2026-12).
  Search it for a subject of your target, with a word in place of `train`: `https://www.flickr.com/search/?user_id=30124077@N07&text=train`.
  A title that starts with "IDENTIFIED" has an answer.
- **Signs that date and place a film**: car models, licence plates, bottles and clothes.

## Anime frames

trace.moe finds the series, the episode and the time of an anime frame.
It needs no key, and it accepts an upload.
Save the frame as a JPEG file, and replace `frame.jpg` with its absolute path:

```bash
curl -s -A "lost-media-toolkit" -X POST -H "Content-Type: image/jpeg" --data-binary "@frame.jpg" "https://api.trace.moe/search?cutBorders&anilistInfo"
```

- Treat a similarity below 0.9 as no match.
  Trap: a title card with text on black can give almost 0.9 for a wrong series (checked 2026-12).
  So use a scene frame.
- `cutBorders` removes black borders before the search, and `anilistInfo` adds the titles of the series.
- The free quota is 100 searches in 24 hours for each IP address, one search at a time (checked 2026-12).
- The frame goes to trace.moe, so ask the user first when the frame is private.
- Look at the frame at the time that the result gives, and compare it with your frame.
  A similar scene of another episode can give a high value.

## A recording of a song

The file about music and audio gives the order of work for an unidentified song.
This section gives the techniques.

- **The recognisers.**
  The user does this step, with the part of the recording that has the clearest melody.

| Recogniser | What it takes |
| --- | --- |
| Shazam, `https://www.shazam.com/` | The sound that a phone hears |
| SoundHound, `https://music.soundhound.com/soundhound` | The sound that a phone hears, or a hummed tune |
| AudioTag, `https://audiotag.info/` | A file, or the address of a video. A part of 15 to 45 s is best, and it reads the first 5 minutes at most. Its upload page refuses a script (HTTP 403, checked 2026-12) |
| AHA Music, `https://aha-music.com/` | A file, the address of a video, the sound that a microphone hears, or a hummed tune. It also finds covers. In a file, the user moves a window of 15 s to the clearest music. With no account, it is free for 200 searches and 10 minutes of linked video in a day (checked 2026-12) |

- **The result of a recogniser is only a candidate.**
  Accept it when two parts of the recording give the same song, at places that agree.
  Then compare by ear.
  Trap: people register unidentified songs as their own, so the name of the artist can be false.
- **Copies at other speeds.**
  Use this when the recognisers find nothing.
  A tape, a radio recording or an upload often runs too fast or too slow.
  Make copies at other speeds in small steps with ffmpeg, and recognise each one.
  The file about audio and video gives the line.
- **The words under the music.**
  The user uploads the recording to MVSEP (`https://mvsep.com/en`), which separates the voice from the music.
  Then listen for words, and search them as a lyric.
- **The communities that name a song from a snippet.**
  The user first searches WatZatSong for the lyrics, because the song can be there already, and then posts the snippet.
  The file about public posts gives the sites and their rules, also for club music.
- **The film credits of the writers.**
  An unidentified song can be background music of a cheap film.
  When a similar song has a credit, read all the film credits of its writers.
  Then check the music of these films.
  Trap: some are adult films, so warn the user before you give a title or a link.
- **Line-ups in local newspapers.**
  Use this when you know the region and the years.
  List the bands of its festivals, contests and radio events from the newspapers.
  Then search for recordings of each band.
- **The copyright check of YouTube.**
  The user uploads the recording to their own channel, and a copyright claim names a recording.
  Trap: the upload can give the user a copyright strike, so tell them before.
  The name in the claim can be false, so it is only a candidate.

## Fingerprint sets for a song

WerZatSong compares a recording with sets of audio fingerprints, which its community made from music libraries, artist sites, radio and YouTube channels.
Use it as an optional step for an unidentified song, after the usual searches and the recognisers.
It needs `uv` and `git`, no key and no account, and the recording stays on the computer.
The commands ran on Linux only (checked 2026-12).
Run all steps in one folder, `files/fingerprints/` of the investigation.

1. Get the engine at this commit, and give it ffmpeg:

```bash
git init -q WerZatSong
git -C WerZatSong fetch -q --depth 1 https://github.com/Nel80s/WerZatSong.git 245ea120a119868967aab8f03ee8452093755608
git -C WerZatSong checkout -q FETCH_HEAD
mkdir -p bin sets
ln -sf "$(uv run -q --no-project --python 3.13 --with imageio-ffmpeg python -c 'import imageio_ffmpeg as f; print(f.get_ffmpeg_exe())')" bin/ffmpeg
```

2. Select one set that fits the style, the place and the probable use of the song.
   `https://wzs.cosine.club/` lists the sets in folders, and the name of a set gives its source, for example `librarymusic/` for production music.
   To find the set of a YouTube channel or a library, search its name in `WerZatSong/resources/credits/pklz-credits.tsv`.
   Trap: a row there is only a lead.
   So use one with `<UPLOADED>`, and then find its file in the lists.
3. Tell the user the size of the set before the download: the list gives it.
   Many sets have 1 to 60 MB, and some archives have more than 10 GB.
   A `.zip` file holds many sets: extract it with `uv run --no-project python -m zipfile -e "<file>" sets/`, and search each `.pklz` file in turn.
4. Get the set, then search it for `song.wav`, a cut of 15 s or more with the clearest music.
   An MP3 or a FLAC file also works.
   The address here is an example, so put the address of your set in its place.
   Give each set its own file name, in the two commands.
   Trap: the site can send nothing for minutes.
   Then `curl` stops after 60 s with an error, so try again later.
   Run these commands:

```bash
curl -sSfL --speed-time 60 --speed-limit 1000 -A "lost-media-toolkit" -o sets/youtube-audio-1.pklz "https://wzs.cosine.club/librarymusic/YouTube%20Audio%20Library%20(Part%2001).pklz" && \
PATH="$PWD/bin:$PATH" uv run -q --no-project --python 3.13 --with docopt --with joblib --with numpy --with psutil --with scipy -- python WerZatSong/libs/audfprint/audfprint.py match --dbase sets/youtube-audio-1.pklz --min-count 5 --max-matches 75 --search-depth 10000 --shifts 4 song.wav
```

- **The answer** is one JSON line for each position of a match, or a line with `NOMATCH`.
  `matched_file` names the song, and `match_time` is the position in it, such as `20.02s`.
  Read these lines, because the exit code is 0 in the two cases.
- **Judge a match by two numbers.**
  `common_hashes` is the count of the hashes that agree in time, and `total_hashes` is the count of all equal hashes.
  The share is the first number divided by the second one.
  A match is strong from 45 common hashes with a share of 2%.
  It is probable from 25 with 5%, or from 13 with 10%.
  Trap: a low share is chance, for example 19 of 801.
- **Listen before it is a find**: compare the recording with the named song at that position.
- **Load a set only with this engine.**
  Trap: a set is a Python pickle, which can run code in a different program, and this engine refuses such code.
- **A recording at a wrong speed** can hide a match.
  So also search copies at other speeds, in steps of 1%.
  Trap: in a test, a clean cut that was 2% too fast or too slow gave no match.

## A hummed tune

- The user hums the tune in the Google app, in SoundHound or on `https://aha-music.com/`.
- **Musipedia**, for a tune that the user can play or describe.
  The user plays the notes at `https://www.musipedia.org/js_piano.html`, or taps the rhythm at `https://www.musipedia.org/query_by_tapping.html`.
  When the exact notes are not known, the user enters the contour at `https://www.musipedia.org/melodic_contour.html`.
  The contour has one letter for each next note: `U` for up, `D` for down and `R` for the same note.
  Trap: the site refuses a script (HTTP 403, checked 2026-12), so give the link to the user.
  Trap: its start page had spam links to casinos and program downloads (checked in a copy of 2025-09).
  So tell the user to use only these three pages, and to download nothing.
- For a post, the user records the tune on Vocaroo (`vocaroo.com`), or enters the notes in Online Sequencer (`onlinesequencer.net`).
  Then the user puts the link in the post.
- Describe the sound in the post too: the kind of voice, the speed, the instruments and the style.
  Also give where and when the user heard it.

## What aired on a date

- **The programmes of one day in one country**: the TVmaze API, which needs no key.
  Use it when a witness knows only the date.
  Use it also to date a recording from the programmes next to the target.
  This line gives the channel, the local time, the programme and the episode:

```bash
curl -s -A "lost-media-toolkit" "https://api.tvmaze.com/schedule?country=US&date=1998-02-11" | jq -r '.[] | [.show.network.name // .show.webChannel.name, .airtime, .show.name, .name] | @tsv'
```

- `country` takes the two-letter ISO code, so the United Kingdom is `GB` and not `UK`.
- Send at most 20 requests in 10 s.
- Trap: old lists are not complete, so an absence proves nothing.
- Trap: a channel can have its name of today, for example "Sky Showcase" in a list of 1998.
  So check the name of the channel in that year.
- **The series of a channel or of a year**: `https://epguides.com/common/allshows.txt` is one file with all its series.
  Each line gives the title, the first and last month, the count of episodes, the network and the country.
  Search it for the channel and for the year in which the series started or ended:

```bash
curl -s -A "lost-media-toolkit" https://epguides.com/common/allshows.txt | grep -ai '"FOX"' | grep -a "1998"
```

- Trap: this file also has gaps for old and cancelled series, so an absence proves nothing.

## StackExchange

These sites identify media in a question and answer form.
The person who asked confirmed an accepted answer, so it is stronger evidence than a guess in a forum.
Still check it with a source.

| Site (API name) | Tag | Scope |
| --- | --- | --- |
| Science Fiction & Fantasy (`scifi`) | `story-identification` | Books, films, TV and games of science fiction and fantasy |
| Movies & TV (`movies`) | `identify-this-movie` | Films and TV |
| Literature (`literature`) | `identification-request` | Books, stories and poems |
| Arqade (`gaming`) | `game-identification` | Video games; few new questions |

Search the questions with accepted answers through the API.
Change `site`, `tagged` and the words in `q`:

```bash
curl -s -A "lost-media-toolkit" --compressed "https://api.stackexchange.com/2.3/search/advanced?site=scifi&tagged=story-identification&q=lighthouse&accepted=True&sort=relevance&pagesize=20"
```

- The API needs no key for 300 requests in a day from one IP address (checked 2026-12).
- Each item of the JSON has a `title` and a `link`.
  Read the question and the accepted answer of each likely item.
- Anime & Manga StackExchange closes identification requests (checked 2026-12).
- A new question on these sites is a public post, so the user posts it.
