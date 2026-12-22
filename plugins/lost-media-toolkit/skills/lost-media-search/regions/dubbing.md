# Dubs and foreign releases

This file tells how to find a dub or a foreign release that holds lost media.
It also gives the dub databases, and it tells how to identify the voices of a dub that has no credits.

- Find the foreign versions
- Where a foreign copy survives
- Compare the broadcast dates
- Dub databases
- Lists of lost and unknown dubs
- Identify an uncredited voice
- From a voice to a studio
- Traps

Each address below answered a script in 2026-12, if its entry does not say something else.

## Find the foreign versions

- **The countries that aired or sold the media.**
  The Dubbing Database lists the dubs of a series by language, with the network and the cast.
  Wikipedia in other languages and the alternative titles of IMDb also give foreign broadcasts.
- **The sales list of the distributor.**
  A distributor can publish a PDF with the countries and the channels that bought a series, often with "sales to date" in its name.
  Look on its site, then list the archived PDF files with `lmt wayback <site of the distributor> --match domain --mime application/pdf --collapse urlkey`.
  Search each country and channel of the list.
- **The local title.**
  Search the title of each dub on the video sites, the auction sites and the forums of that country.
- **A second dub in the national language.**
  A country that uses a large foreign language on TV can also have a dub in its national language.
  Its title can be a new name, so search for the title in the national language.
- **The pressings of a record.**
  Compare the pressings of each country on Discogs, because a regional pressing can hold other tracks, mixes or mastering.
- **Collectors of the releases of that region**: find them through the forums and the sellers of that country.

## Where a foreign copy survives

- **Foreign video sites.**
  The original sound or an English dub can be on Bilibili, VK or a Russian game site, below a local title.
  Search the local title of each country that bought the media, and do the search again each year.

- **An Arabic dub.**
  For a lost cartoon of the 1980s or 1990s, also from Japan or Europe, search for the Arabic title.
  The Arabic dub can be the only full copy.

- **Recordings from Latin America and Israel.**
  Search there for a lost European children's series.
  It can be a part of a local programme, such as "Glub Glub" of TV Cultura in Brazil.
  Search for the name of that programme too.

- **A second language on a disc.**
  An Asian DVD can hold a rare English dub, so read the languages on the box and examine each audio track.
  A Video CD can have one language in the left channel and a different one in the right channel.
  This line writes the right channel to a file, and `c0=c0` gives the left one (`ffmpeg -h` gives each option):

  ```bash
  ffmpeg -i <file> -af "pan=mono|c0=c1" files/right.wav
  ```

- **A foreign home release.**
  It can come from an earlier master, with the original title cards, scenes or sound mix.
  A foreign cut of a film can hold scenes that the home cut does not have.

- **An overseas station in the language of the home country.**
  A station for emigrants can air programmes in their original language, also an episode that the owner later withdrew.
  Search for home recordings with the name of the station.

- **Sound recordings of the first TV dub.**
  Fans recorded the sound of a TV film on audio tape, and the station often has no master of its first dub.
  Ask collectors for sound recordings too, and not only for video.

- **The dub of one regional channel.**
  Look in the uploads of private persons on the social and video sites of that country.
  A recording of the schedule screen of the channel gives the time of the broadcast.

- **The picture of a lost episode.**
  A dubbed copy gives the picture, also when the original sound is lost.
  Record which parts a copy holds, because the status of the media depends on them.

## Compare the broadcast dates

1. List the dates of the missing episodes in the country of origin.
2. Find the broadcast dates of the same series in other countries, with the episode guides below.
3. Find a foreign broadcaster that aired the series in the same period as the missing episodes, or soon after.
   It probably received those episodes, so its archive or the recordings of its viewers can hold them.
4. Search for the dub of each missing episode by its foreign title.
5. Write the foreign broadcasts in the timeline of the investigation, because a gap or an early date is a lead.

- **France**: `https://www.planete-jeunesse.com/recherche.php?selection=tout&MOT=<words>` gives the broadcasts, the episodes and the dub of each children's series.
  Its list `https://www.planete-jeunesse.com/studios-doublage.html` gives the series that each French studio dubbed.
- **Germany**: `https://www.zeichentrickserien.de/` gives episode guides with German and original titles for more than 650 cartoon series.
  Its list `https://www.zeichentrickserien.de/vhs/index.htm` gives dubs that came out only on VHS, but it is not complete.
- **An English dub that was made in Canada**: the list of certified Canadian programmes gives its title, date and run time.
  The guide on Canada gives the address.

## Dub databases

Each database gives the voices of the dubs, and many also give the studio and the dub director, who are possible contacts.

| Language | Database | Access (checked 2026-12) |
| --- | --- | --- |
| Many languages | The Dubbing Database, `dubdb.fandom.com` | Wiki API |
| Arabic, Cantonese, Hebrew, Thai and many more | Lost Dubbing Wiki, `lostdubbing.fandom.com` | Wiki API |
| Chinese (Taiwan) | 台灣配音維基, `vocustaiwan.fandom.com/zh-tw` | Wiki API |
| English | Dubbing Wikia, `dubbing.fandom.com`: English dubs of foreign media, with the studios | Wiki API |
| French (France) | RS Doublage, `https://www.rsdoublage.com/dessins-animes-a.html` | Lists by letter; `films-a`, `series-a` and the other kinds have the same form |
| French (Quebec) | Doublage Québec, `https://www.doublagequebec.com/` | The titles are free, but the casts and the search need a paid access |
| German | Deutsche Synchronkartei, `https://www.synchronkartei.de/suche?q=<words>` | The search also finds roles, episodes, dub studios, the dialogue writer (Dialogbuch) and the dialogue director (Dialogregie) |
| Hindi | Hindi Dubbing Wiki, `hindi-dubbing.fandom.com` | Wiki API |
| Hungarian, cinema films | ISzDb, `https://iszdb.hu/?oldal=ker_eredmeny&holkeres=3&mitkeres=<title>` | Answers. It numbers each Hungarian dub of a film ("1. magyar változat") |
| Hungarian, also series and cartoons | Szinkronok.hu, `https://szinkronok.hu/?module=movies&action=list&category=rajzfilmsorozat` | Lists by letter; `sorozat` gives the live series |
| Italian | Il mondo dei doppiatori, `https://www.antoniogenna.net/doppiaggio/anim.htm` | Lists by letter; `film.htm` and `telefilm.htm` give films and series |
| Polish | Dubbingpedia, `https://dubbingpedia.pl/w/api.php` | Wiki API. It gives the cast, the studio, the director and the TV station |
| Portuguese (Brazil) | Dublapédia, `dublagem.fandom.com` | Wiki API |
| Spanish (Latin America) | Doblaje Wiki, `doblaje.fandom.com/es` | Wiki API |
| Spanish (Spain) | eldoblaje, `https://www.eldoblaje.com/` | Its name gave a DNS error; see below |
| Swedish, and some Norwegian | Dubbningshemsidan, `https://www.dubbningshemsidan.se/` | It closes the connection of a script; see below |
| Turkish | Dublaj Wikia, `dublaj.fandom.com/tr`: a small wiki | Wiki API |

- **"Wiki API" in the table.**
  The pages of a Fandom wiki refuse a script with a challenge, but this line searches the text of its articles.
  Put the host of the table, with its language part, in the place of `<wiki>` (`curl --help all` gives each option).
  For Dubbingpedia, use the address in the table:

  ```bash
  curl -sGL -A "lost-media-toolkit" "https://<wiki>/api.php" --data-urlencode action=query --data-urlencode list=search --data-urlencode "srsearch=<words>" --data-urlencode srwhat=text --data-urlencode srlimit=20 --data-urlencode format=json --data-urlencode formatversion=2
  ```

- **eldoblaje.**
  Each dub has a page with a number, so search the web for `eldoblaje.com <Spanish title>` to get the number.
  If the site does not answer, read the page with `lmt wayback "www.eldoblaje.com/datos/FichaPelicula.asp?id=<number>" --get latest --text`.

- **Dubbningshemsidan.**
  List its archived credits with `lmt wayback www.dubbningshemsidan.se/credits/ --match prefix --collapse urlkey`, and read a page with `--get latest --text`.

- **French dubs.**
  A dub from France, a dub from Quebec and a dub from Belgium are different dubs, so check each French database.

## Lists of lost and unknown dubs

- **Lost dubs of one language.**
  The Lost Dubbing Wiki has a category for each language, and its pages tell which channel aired the dub and which copies survive.
  This line lists one category:

  ```bash
  curl -sGL -A "lost-media-toolkit" https://lostdubbing.fandom.com/api.php --data-urlencode action=query --data-urlencode list=categorymembers --data-urlencode "cmtitle=Category:Lost Arabic dubs" --data-urlencode cmlimit=500 --data-urlencode format=json --data-urlencode formatversion=2
  ```

- **All the categories of that wiki.**
  One language can have more than one category, such as "Lost Mandarin dubs" and "Lost Taiwanese Mandarin dubs".
  To see all their names, use `list=allcategories` with `acprefix=Lost` and `aclimit=500`.

- **Dubs with few known facts**: the pages `Unknown dubs/<language>` of the Dubbing Database, such as `Unknown dubs/Thai`, list them with the network.

## Identify an uncredited voice

Many dubs on VHS and in early broadcasts have no dub credits.

1. Cut a clip of 10 to 20 seconds in which only the voice speaks.
2. Compare the voice with the actors that the database of that language lists for the same studio and period.
3. Ask the community of that language to identify the voice.
   The users of the dub databases do this, for example on the forum of Il mondo dei doppiatori, `https://www.tapatalk.com/groups/altriforum/doppiaggio-f21/`.
   Tapatalk refuses a script (HTTP 403, checked 2026-12), so give the link to the user.

## From a voice to a studio

One known voice often gives the city of the dub, and the city gives a short list of studios.
The distributor on the back of a VHS box often points to the city too.

| Dub | Cities and studios |
| --- | --- |
| Arabic | Amman (Media Marketing and Production Company, Near East Artistic Production), Beirut (Super M Productions, Image Production House) and Damascus (Venus Centre, مركز الزهرة, for Spacetoon) |
| English, for Asia | Singapore (Odex, Voiceovers Unlimited) and Hong Kong (Omni Productions, before that Chase & Company). The Philippines also made English dubs |
| Filipino | Manila and its area (Alta Productions in Makati) |
| German | Mostly Berlin, Munich and Hamburg |
| Italian | Rome (CDC, CVD, SEDIF) or Milan |
| Portuguese (Brazil) | Mostly São Paulo and Rio de Janeiro |
| Spanish (Latin America) | Mostly Mexico City, and some from Venezuela, Argentina, Chile and Colombia |
| Spanish (Spain) | Madrid or Barcelona. A VHS from Filmax or Manga Films was usually dubbed in Barcelona |
| Turkish | Istanbul (İmaj Seslendirme, Saran Digital Studios) |

- **The studios of another city.**
  Search the Dubbing Database for `dubbing studio located in <city>`.
  The page of a studio gives its years, its owner, its older names and its dubs.
- **The people of a studio.**
  The dub director and the actors are contacts.
  The actors of a small dub recorded together, so one actor often remembers the others and the studio.

## Traps

- **Invented dubs.**
  The Dubbing Fanon Wiki (`dubbing-fanon.fandom.com`, before that `fandubdb.fandom.com`) lists dubs that do not exist, so do not use it as evidence.
- **A fan dub.**
  It is a recreation and not an official dub.
  Check the studio and the broadcaster before you call a dub on a video site the lost dub.
- **A first dub and a redub.**
  The first dub is often the lost one, and the redub is easy to find, so check the year and the cast of each copy.
- **More than one dub in one language.**
  A series can have an English dub for North America and a different one for Asia.
  The Dubbing Database puts the studio in the title of the page, such as `One Piece (English, Odex)`.
- **A cut broadcast.**
  A foreign broadcast can cut or censor scenes, so compare its run time with the original before you call it complete.
