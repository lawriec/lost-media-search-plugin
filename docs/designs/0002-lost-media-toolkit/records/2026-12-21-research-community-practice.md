# 2026-12-21: research on avenues, community practice

A research report for the full pass over the skill, from an agent that the build started.
The maintainer decides which candidates go into the skill.

**The main gap: this report holds no evidence from Reddit.**
Arctic Shift gave HTTP 404 for each address, also for its home page, in eight rounds from 22:33 to 22:50 UTC on 2026-12-21.
So I read no post, no wiki page and no pinned guide of a subreddit, and I did not measure how active a subreddit is.
The questions about r/lostmedia, r/tipofmytongue, r/ObscureMedia, r/DataHoarder, r/VHS, r/tipofmyjoystick, r/whatsthatbook, r/Lostwave and r/WaveMusic stay open.
Do that part again when the service works.

## What I read

- The skill: `SKILL.md`, the two community files in `sources/`, `techniques/public-posts.md`, `contacts.md`, `hoaxes.md` and `identifying-media.md`, `media/music-and-audio.md`, and part of `sources/wikis.md`.
- The record `2026-12-21-research-handbook.md`.
- Lostwave's Finest Wiki, through its API: the tool pages, the pages of the search communities, the hoax list, the event list of 2026, and 320 song articles that the event list links.
- The Lost Media Wiki (LMW), through its API: text searches, 8 articles in part or in full, and a word count over 200 articles of `Category:Found media`.
- The rules of the Lost Media Archive, of the Spanish wiki and of the Turkish wiki, through their APIs.
- One thread of the LMW forum, "Resources thread" (2019), as a Wayback Machine capture of 2024-11-26.
- The Wikipedia article "Lostwave", and the README of WerZatSong.
- About 20 web searches, until the search budget of the session was used up.
- I did not run `lmt`.

**How I counted.**
A script read the 320 song articles and selected the sentences that say "was identified".
250 articles have such a sentence, and the counts below are the articles where that sentence holds the word.
The counts are a lower limit, because many articles do not give the method.
They describe one community that identifies songs, and not the search for lost media in general.

## Candidates

"LFW" is Lostwave's Finest Wiki, `lostwaves-finest.fandom.com`.
Its articles have the address `https://lostwaves-finest.fandom.com/wiki/<title>`.
A web page of this wiki gives a challenge to an automated reader, so read it through `/api.php`.

| ID | Avenue | What it gives that the skill does not | Evidence | Live check | Fits | Old skill |
| --- | --- | --- | --- | --- | --- | --- |
| CP1 | Fingerprint search with the sets of the community: WerZatSong (high) | A free program that compares a recording with fingerprint sets from ReverbNation, SoundClick, WFMU and others. Shazam does not hold many of these songs. The full sets are hundreds of GB, but one set of the correct source is enough. Trap: its Shazam mode uses an unofficial client, so leave that mode out. | 79 of 250 songs identified in 2026 name it, and 25 of these say that community fingerprints gave the match. LFW `WerZatSong`; `https://github.com/Nel80s/WerZatSong` | README and `wzs.cosine.club` 200; not run | `media/music-and-audio.md` | no |
| CP2 | Change the speed and the pitch, then recognise again (high) | A tape, a radio recording or an upload often runs too fast or too slow, and a recogniser then finds nothing. Make some versions with ffmpeg, and try each one. | 12 of 250 songs. LFW `Commedia D'Amore` (slower, then AudioTag); `Only A Fool (Extended Re-mix)`; `Cellular` | Articles read | `techniques/identifying-media.md` | - |
| CP3 | A song that only a hoaxer knows (high) | The common hoax is not a hidden copy. The person who posts the "unknown" song knows it, made it, or generated it with AI. Signs: music software in the metadata, dates that contradict, new accounts that find "evidence", one post on one site only. | LFW `Category:Hoaxes` has 161 pages. LFW `Lost In The Code` lists the evidence; `The Golden Age of Lostwave/Hoaxed Songs` gives the reasons | API, 2026-12-21 | `techniques/hoaxes.md` | - |
| CP4 | A shared memory of a work that never existed (high) | More witnesses do not prove that a work exists. A story on Reddit made other people "remember" it too. Ask what the witness watched, read or heard at that time, and search videos and stories, not only games. | LMW "That Evil Farming Game (non-existent farming simulator game; 2000-2015)": the source was a talk in a stream, which the first person heard while asleep | API, 2026-12-21 | `techniques/hoaxes.md` | - |
| CP5 | Lostwave's Finest Wiki (high) | The index of unidentified songs. Check it before you identify a song: it gives placeholder names, lyrics, first posts, dead leads, hoaxes and answers. Trap: the title of an identified song is the real title, so search the placeholder name and the lyrics as text. | 4,889 articles; categories `Unidentified` 1,493 pages and `Identified` 2,987 | API 200; edited 2026-12-21 | `media/music-and-audio.md` | "lostwave" yes, the wiki no |
| CP6 | A recogniser result is only a candidate (high) | People register unidentified songs as their own, so Shazam can give a false artist. Shazam can also give a confident wrong answer for one part. Accept a result only when two parts give the same song at places that agree, and compare by ear. | LFW `Copyright Troll` (list of 12 songs); README of WerZatSong, "The Shazam mode" | Read, 2026-12-21 | `techniques/identifying-media.md` | - |
| CP7 | Search the full text of the LMW (high) | The API searches only titles when you do not give `srwhat=text`. A text search finds leads, people and communities inside articles. | `srsearch=lostwave`: 0 results without the parameter, 8 with it. `"r/tipofmytongue"` as text: 13 articles | API, 2026-12-21 | `sources/wikis.md` | - |
| CP8 | The first post of a snippet, and the people who answered it (high) | Go back past the famous upload. An earlier post can hold a longer part, and a person who downloaded the file then can still have it. | LMW "Subways Of Your Mind": a user kept the full song from a Usenet post of 2007. LMW "Funky": a post from 10 minutes earlier had a longer sample | API, 2026-12-21 | `techniques/identifying-media.md` | - |
| CP9 | Recognise the same clip again after some months (medium) | Old songs come to streaming services, and the recognisers then know them. Record the date of each negative result, and repeat it at each resume. | LFW `Longer` and `January`: identified about 2 weeks after the songs came to streaming. LFW `Hands on time (demo)`: 5 days | Articles read; two of them say "presumably" | `media/music-and-audio.md` | - |
| CP10 | Collecting societies: search the title, then ask each writer (medium) | The databases of SOCAN, GEMA, SIAE and The MLC list works that were never released. A search by title gives the writers, who are contacts. | Wikipedia "Lostwave" ("How Long", SOCAN); LFW `Somewhere In The Night` (GEMA); LFW `Road To Nowhere` (SIAE) | SOCAN, SIAE, BMI and MLC pages 200; GEMA and ASCAP 403; no search tested | `media/music-and-audio.md` | no |
| CP11 | WatZatSong (medium) | The main site where people post an unknown song. A sample has at most 30 seconds, so people link the full one on Vocaroo. Search it for the lyrics first, because the song can be there already. The user reads and posts. | 11 LMW articles name it, for example "Ulterior Motives" and "Just A Game" | 403 challenge; `robots.txt` disallows several AI crawlers | `techniques/identifying-media.md` | no |
| CP12 | Other unknown songs of the same source (medium) | Do not search one song alone. Songs from one tape, station, shop or uploader often share a source. One answer then gives the others. | LFW `Everything Will Be Alright` (a whole playlist came from one MP3.com licence programme); `Distant Visions` (one band, five songs); `Birds Crushing Into Windows` (all from films, then a soundtrack search in IMDb) | Articles read | `techniques/identifying-media.md` | - |
| CP13 | MP3.com archives (medium) | A search by artist, song, genre, place and description over saved files of the first MP3.com, which closed in 2003. A data table with 533,046 files is also available. The place field finds local bands. | LFW `Victoria`, `Trainwreck`, `Replay`, `Echolocation`. `https://dotcomboom.somnolescent.net/mp3/` | `buildism.net/mp3-search/` 200, a test search gave the song; `mp3.xo.tel` 200 | `media/music-and-audio.md` | no |
| CP14 | An investigation has its own server or subreddit (medium) | Active searches of one work often move to a Discord server or a subreddit, and the newest facts are there. The LMW article often links it. Search the article for "discord" and "reddit.com/r/", and give the link to the user. | A text search for "Discord server" gives 72 LMW articles, for example "SpongeBob Town" and "Cr6" | API, 2026-12-21; the servers not checked, because they need a login | `sources/lost-media-community.md` | - |
| CP15 | The Myspace Dragon Hoard (medium) | About 2008 to 2010 songs that people saved before Myspace lost its files. The Internet Archive has the files and an item with a search tool. | LFW `YES YOUNG DIRTY` (found on LostMySpace) | Both Internet Archive items 200; `lostmyspace.com` did not answer; search not tested | `media/music-and-audio.md` | no |
| CP16 | Names from events, not from the song (medium) | When the song has no name, list the bands of the festivals, contests and radio events of that region and year. Then read local newspapers for each band. | LMW "Subways Of Your Mind": an article in the Nordwest-Zeitung archive about a band contest gave FEX, after a search through the Hörfest bands | API, 2026-12-21 | `media/music-and-audio.md` | - |
| CP17 | TuneID (medium) | A forum for unknown dance and club music, with boards for each genre. A guest can read the list of boards. | LFW `TuneID` | 200; newest posts 2026-12-21 | `techniques/identifying-media.md` | no |
| CP18 | AudioTag (medium) | A second recogniser with a web page for the user, and an API with a key. It reads up to 5 minutes, and it also takes a link. Its free budget is about 1,000 songs in a month. | 4 of 250 songs, for example LFW `Jah Give Love`, `Fronto` | 200; `robots.txt` disallows `/upload` and `/api`, so the user does it | `techniques/identifying-media.md` | no |
| CP19 | Ask a radio station to play the song (medium) | A station of the region plays the unknown song. A listener or the maker can know it. | Wikipedia "Lostwave": "Ammunition" (CBC Radio One, 2015), "On the Roof" (Swedish radio, 2013) | Read, 2026-12-21 | `techniques/public-posts.md` | - |
| CP20 | A new upload of the clip (medium) | A post with sound gets answers that a text does not get. Some channels upload unidentified songs again, and viewers name them on the same day. It is a public step of the user. | 21 of 250 songs name a new upload in the sentence of the answer, for example LFW `Love Will See Us Through` (3 hours) | Articles read | `techniques/public-posts.md` | - |
| CP21 | Keep the name of a contact private in the community also during the search (medium) | The skill says this for a post. The community does it to protect the lead, because many messages end the contact. The first poster of "Funky" was silent for months, because he thought that the messages were spam. | LFW `Lights Out`; LMW "Funky" | API, 2026-12-21 | `techniques/contacts.md` | - |
| CP22 | Text in pictures on Discogs (medium) | A scan of a lyric sheet is a picture, so no text search finds its words. For a song with known lyrics and a probable label or genre, read the sleeve pictures. | LFW `War (by Club Adobe)`, `Fury` | Articles read | `media/music-and-audio.md` | - |
| CP23 | The Turkish Lost Media wiki (medium) | `lostmediaarchive.fandom.com/tr` (Kayıp Medya Wiki, which goes to `kayipmedyawiki.fandom.com/tr`) holds only Turkish media: programmes, dubs, commercials and songs. No file of the skill covers Turkey. | Its rules page, revision 2026-06-30 | API 200; 391 articles, edited 2026-12-21 | `sources/lost-media-community.md` | no |
| CP24 | Lostwave communities by language (medium) | Lostwave Italia, Polish Lostwave and the Russian site Неизвестные Песни identify songs in their own language. The first two have a Discord server and a subreddit. | LFW `Lostwave Italia`, `Polish Lostwave`, `Неизвестные Песни` | Wiki pages edited 2026-12-02 and 2026-07-09; the servers and the Russian site not checked | `regions/europe.md`, `regions/russia-and-cis.md` | no |
| CP25 | Make a drawing look like a photo, then search (medium) | An image search did not match printed art. A version that a user changed to look like a real person did match. Risk: the match came from a face search engine, which is a privacy problem, so the skill must not send faces of private people there. | LMW "Celebrity Number Six" | API, 2026-12-21 | `techniques/identifying-media.md` | - |
| CP26 | Television Academy Interviews (medium) | Long interviews with TV makers, with a search by show and by person. They give facts and names of crew for old US shows. The thread warns that memories can be wrong. | LMW forum, "Resources thread" (2019), read in an archived copy | `interviews.televisionacademy.com` 200 | `media/film-and-tv.md` | no |
| CP27 | Cosine.club (low) | It finds electronic music that sounds similar, so it can give an artist or a label when a recogniser fails. | LFW `Cosine.club` names 5 songs that it helped to identify | 200 | `media/music-and-audio.md` | no |
| CP28 | A list of what the Lost Media Archive refuses (low) | It refuses media made with AI that is shown as real, false "talking character" apps, and media that is only closed in some countries. The last point is a test for "not lost". | `Lost Media Archive:Blacklisted Subjects`, revision 2026-12-02 | API, 2026-12-21 | `SKILL.md`, Classify | - |

## What the skill has too thin or wrong

1. **Unidentified songs have almost no route.**
   `techniques/identifying-media.md` tells the user to play the clip to Shazam or SoundHound, and it stops there.
   The words "lostwave", "WatZatSong" and "AudioTag" are not in the skill.
   The community has its own index, tools, forums and hoaxes (CP1, CP5, CP11, CP17).
2. **`techniques/hoaxes.md` has no word about media made with AI.**
   The hoax list of LFW gives AI as the reason for some songs, and the Lost Media Archive has a rule against it.
   The opposite error also happens: people called the true photo of "Celebrity Number Six" an AI picture, until the model showed the print.
3. **The skill has no warning about shared false memories.**
   `techniques/identifying-media.md` says that a memory can join two works, and `media/commercials-and-bumpers.md` says that a witness can remember the wrong format.
   No file says that a public story can make other people "remember" a work that never existed (CP4).
4. **The search line for the LMW searches titles only.**
   `sources/wikis.md` uses `gsrwhat=title`, and it does not say that a search with no parameter also reads only titles (CP7).
   An agent that gets 0 results can record a false dead end.
5. **Arctic Shift has no fallback in the skill.**
   `sources/lost-media-community.md` names HTTP 530 as the sign that the service is down.
   On 2026-12-21 the sign was HTTP 404 with the text "404 Not Found", which looks like a missing post.
   Proposed text: when the home page gives 404 too, the service is down, so do not record a dead end.
   The status page `status.arctic-shift.photon-reddit.com` answers, but it shows its data only with scripts.
6. **Defects of `lmt`:** none to report, because I did not run it.

Points where the community and the skill agree, so no change is necessary:

- Do not send many messages to a contact, and stop when there is no answer.
- Do not use an AI answer as a source.
- Search the old posts before a new post.
- The Spanish wiki uses the same six status words, and it also says that toys, food and memories are not media.

## Checked and not proposed

| Item | Reason |
| --- | --- |
| The upload page of Spirit of Radio (`spiritofradio.ca`) | LFW says that the site stopped new songs in February 2024 because of spam. The home page gives 200. |
| Mudcat (`mudcat.org`), for folk songs | It is active (posts of 2026-12-21), but I found no documented find of lost media. Its `robots.txt` disallows its search pages. |
| A test upload to YouTube, so that Content ID names the song | It worked for LFW `Piping`, but it can give the user a copyright strike. |
| Bounties for songs (LFW `Bounties`) | They cost money, and the page does not show that they help. |
| The Google sheet "Lostwave's Finest" | It answers 200, but the wiki holds the same kind of data in a form that is easier to read. I did not read the sheet. |
| Newspapers, UCLA, Paley Center, WorldCat and Library of Congress from the "Resources thread" | They are well known, and they are a subject of other files of the skill. |
| The Annenberg TV script archive, from the same thread | It can be useful for US scripts, but I did not check that its list is still online. |
| Soulseek as a source of the full song | It is frequent (12 of 320 articles), but the skill has SoulSeek already. |
| The Russian and the Spanish Lost Media wikis | The skill has them. Both had edits on 2026-12-21 (862 and 2,886 articles). |
| A Lost Media wiki on Fandom in French, German, Polish, Italian, Portuguese, Japanese, Chinese or Korean | I tried the probable addresses under `lostmedia.fandom.com`, and each gave 404. A wiki with another name can exist. |

A word count over the 200 articles that most recently entered `Category:Found media` of the LMW gives a weak picture of where finds are.
The words are in a sentence about a find or an upload: YouTube 99, Internet Archive 47, tape or VHS 35, Twitter 9, Reddit 8, Discord 8, Facebook 8, Vimeo 7, eBay 6.
I did not read each article, so use the order and not the numbers.

## Not found, and refusals

Not found:

- A public guide of the community about AI answers, or about harassment of creators, apart from the rules that the handbook record already has.
  The absence is weak evidence, because the discussion is probably on Reddit and Discord, which I did not read.
- A search guide on YouTube with a public description.
  One web search gave only guides for media library software.
- Communities for lost media in Portuguese, French, German, Polish, Italian or Japanese.
  Three web searches gave only English pages, apart from the Lostwave communities of CP24.
- Guides of VHS collectors, of data hoarders and of r/tipofmyjoystick.
  They need Reddit.

Refusals and failures, all on 2026-12-21:

| Service | Result |
| --- | --- |
| Arctic Shift, all addresses | 404, eight rounds from 22:33 to 22:50 UTC |
| `watzatsong.com` | 403 with a challenge; `robots.txt` answers 200 |
| `online.gema.de`, `ascap.com/repertory` | 403 |
| `tvtropes.org`, `mobygames.com/forum` | 403 with a challenge |
| `lostwaves-finest.fandom.com/robots.txt` | A challenge page; the API works |
| `2ser.com`, an interview with a lostwave searcher | 429, one try |
| `lostmyspace.com`, `mp3-2003.computer-legacy.com` | No connection |
| The built-in web search | The budget of the session (200 searches, shared by all agents) was used up |

The web search also gave mirror sites of Reddit.
I did not open them, because Reddit refuses automated readers and Arctic Shift is the only agreed route.
I did not open the forum `forums.lostmediawiki.com`, and I read one archived thread.
