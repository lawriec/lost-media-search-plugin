# Russia, Ukraine, the Caucasus and Central Asia

This file gives the search routes, schedules, archives, databases, communities, shops and terms for Russia, Ukraine, Belarus, Moldova, the Caucasus and Central Asia.

- Terms
- Web and video search
- Lost media wikis and channels
- Old TV and radio
- Schedules and newspapers
- State archives
- Films and animation
- Dubs and voice-overs
- Music
- Rutracker
- Help with a memory
- Shops

Each address below answered a script on 2026-12-22, if its entry does not say something else.
Some hosts in the region close a connection from time to time.
So try again later before you write that a site is gone.

## Terms

Search in Cyrillic, because the pages seldom give a title in Latin letters.
For a country other than Russia, search in the national language and also in Russian.
Russian was the common language of TV and press there for many years.

| Russian | Ukrainian | Meaning |
| --- | --- | --- |
| передача, программа, выпуск | передача, програма, випуск | programme, edition of a programme |
| серия, мультфильм, мультсериал | серія, мультфільм, мультсеріал | episode, cartoon, animated series |
| реклама, рекламный блок | реклама, рекламний блок | commercial, commercial break |
| заставка, анонс | заставка, анонс | ident or opening, promo |
| эфир, запись с эфира | ефір, запис з ефіру | broadcast, recording from the air |
| оцифровка, VHS-рип | оцифрування | digitisation, copy from a tape |
| программа передач, телепрограмма | програма телепередач | TV schedule |
| дубляж, закадровый перевод, озвучка | дубляж, озвучення | dub, voice-over |
| одноголосый перевод, авторский перевод | одноголосий переклад | voice-over by one translator, usual on VHS tapes |
| утерянный, утерянные медиа, лост медиа | втрачені медіа | lost, lost media |
| ищу, помогите найти, помогите вспомнить | шукаю, допоможіть знайти | I am looking for, help me find, help me remember |
| советский, ЦТ СССР | радянський, УРСР | Soviet, Central Television of the USSR, Ukrainian SSR |

- **Copies from a broadcast.**
  Add `TVRip`, `SATRip` or `VHSRip` to the title.
  These tags of the trackers find home recordings and not later releases.

## Web and video search

- **Yandex, through the toolkit.**
  `lmt search '<words>' --region ru` and `lmt search '<words>' --region ua` ask Yandex with the other engines, and set the language and the country.
  For Yandex alone, add `--engines yandex`.
  Trap: the search page of `yandex.ru` gives a script a captcha, so do not open it yourself.

- **Old forum posts and blogs**, from before the media became popular: `lmt search 'помогите вспомнить передачу date:<20120101' --engines yandex --region ru`.

- **Yandex Video.**
  Use it as the first video search, because it shows videos of VK, OK, Rutube and YouTube in one list.
  `lmt search` with `--category videos` does not ask it, so read its page:

  ```bash
  curl -sG -A "lost-media-toolkit" https://yandex.ru/video/search --data-urlencode "text=утренняя почта 1985" | sed -E 's/video_ext\.php\?[^" ]*[&;]id=([0-9]+)[^" ]*oid=(-?[0-9]+)/video\2_\1/g' | grep -oE '(ok\.ru/video/|rutube\.ru/video/|vkvideo\.ru/video|youtube\.com/watch\?v=)[-_0-9A-Za-z]+' | sort -u
  ```

  Trap: when the line prints nothing, the page can be a captcha, so this is not a dead end.
  Then give the user the link `https://yandex.ru/video/search?text=<words>`.

| Video site | What it holds | Access (checked 2026-12) |
| --- | --- | --- |
| VK Video, `https://vkvideo.ru/` | Old TV, films and cartoons that other sites removed, and private collections | The site sends a script into a loop of redirects. yt-dlp reads a public video from its address |
| Rutube, `https://rutube.ru/` | Russian TV and films | yt-dlp reads a video from its address |
| OK (Odnoklassniki), `https://ok.ru/video` | Many old TV recordings | yt-dlp failed on two videos: use the browser, or give the link to the user |
| Dzen, `dzen.ru` | TV clips and blogs | The site sends a script to a log-in page: find its pages with `site:dzen.ru` |

- **Ukrainian uploads on Russian sites.**
  Ukraine blocked VK, OK and Yandex in 2017.
  So look for Ukrainian uploads from before 2017 on VK and OK, and not only on YouTube.

## Lost media wikis and channels

- **The Russian lost media wiki on Fandom (Утерянные медиа Вики).**
  Read it through its API, `https://lostmedia.fandom.com/ru/api.php`.
  Useful categories are `Дубляжи`, `Телепередачи`, `Частично найдено` and `Не найденное`.
  Its pages with the prefix `Список` list lost cartoons, lost books, unidentified songs and cancelled Ukrainian programmes.
- **The separate Russian wiki, `lostmediawiki.ru`.**
  It has the same name, but other and later pages, so search both.
  The site answers only some requests of a script (checked 2026-12-22).
  If it closes the connection, search with `site:lostmediawiki.ru`, and read its pages with `lmt archive get`.
- **The channel of that wiki on Telegram.**
  `https://t.me/s/lmwru` gives recent finds, searches with no article, and the link of its Discord server.
- **The Ukrainian lost media wiki (Вікі втрачених медіа).**
  It covers programmes, films, dubs, songs and commercials.
  Its API is `https://lostmedia.wiki/w/api.php`.
  Trap: a search with two or three words can give nothing.
  So search one word, such as `дубляж`, or read a category, such as `Знайдені медіа` or `Телепередачі України`.
- **The loan word.**
  Many people write "лост медиа" or "лостмедиа", so search these forms too.

## Old TV and radio

- **Старый Телевизор, `https://staroetv.su/`.**
  A large archive of old TV and radio recordings of Russia, Ukraine and the other countries, with idents and commercials.
  Search it with `https://staroetv.su/records/search?search=<words>&is_radio=0`, and with `is_radio=1` for radio.
  The answer has its results as JSON in the page, and `"total"` gives their number.
  - `https://staroetv.su/teletext`: teletext pages recovered from VHS tapes, by channel and date.
    They can hold the schedule of that day.
  - `https://staroetv.su/video/other/unknown`: recordings that nobody identified.
  - `https://staroetv.su/forum/4`: the forum on old TV, where people ask for recordings.
    `https://staroetv.su/forum/37` is about old schedules.

- **Telepedia (Телепедия).**
  Use it to date a clip by its logo or ident, and to find the old name of a channel.
  Search its API, `https://telepedia.fandom.com/ru/api.php`, for the channel with the word `Оформление` (graphics) or `Архив программ` (old programmes).

- **The Ukrainian site on broadcasts, `https://ukrtvr.org/`.**
  Its forum has a long topic of recordings from the air (Записи з ефіру), at `https://forum.ukrtvr.org/index.php?topic=1902.0`.
  Its members are contacts for a local Ukrainian channel.

- **Старое радио, `https://staroeradio.ru/`.**
  Radio plays, programmes and songs, most of them Soviet.
  It gave a script no answer on 2026-12-22, so search with `site:staroeradio.ru` or give the link to the user.

- **The Soviet TV collection of the Library of Congress.**
  Several thousand videotapes, recorded from satellite from 1986: news, children's programmes, concerts, films, and local Russian and Ukrainian TV of the early 1990s.
  The guide of 1992 gives the date, the time and the shelf number of many programmes:

  ```bash
  curl -sL -A "lost-media-toolkit" "https://webarchive.library.unt.edu/eot2008/20090109025958id_/http://www.loc.gov/rr/mopic/findaid/soviettv.html"
  ```

  The titles are in Latin letters, such as `Vremia` and `Vzgliad`.
  Trap: the guide is old and has gaps.
  Ask the Moving Image Research Center of the library for the present list and the access rules.

## Schedules and newspapers

- **Архив программ передач, `https://tvp.netcollect.ru/`.**
  Schedules of TV and radio from 1924 to now, by day, channel, region and newspaper, also for Ukraine, Belarus, Kazakhstan and the Baltic states.
  Use it to prove a broadcast and to find its channel.
  The address of a day is `https://tvp.netcollect.ru/prog_day.php?y=1985&m=12&d=15`.
  Trap: a day page shows a script a browser check, so give the link to the user.
  You can also try `lmt archive list "tvp.netcollect.ru/prog_day.php?y=1985&m=12&d=15"`, but the archive has only some days.
  Trap: users add the schedules, and the search of the site misses titles, so an empty result proves nothing.
- **The link catalogue of the same site, `https://tvp.netcollect.ru/links.php`.**
  About 500 links to scans of local newspapers, and to the national libraries of Belarus, Moldova, Ukraine, Armenia, Azerbaijan, Georgia, Kazakhstan, Kyrgyzstan and Uzbekistan.
  Search the page for the city or the country in Russian.
  Many links go to a web archive, because the paper removed its scans.
- **Channel One, by day.**
  `https://www.1tv.ru/schedule/<YYYY-MM-DD>` gives the times and the titles from 1998-12-31.
- **Ukrainian radio and TV guides, 1957 to 2004.**
  `https://ukrtvr.org/gk/<year>` has scans of "Говорить Київ" and the papers that followed it.
  Trap: the page loads its scans with scripts.
  So use the browser of the harness, or give the link to the user.
- **ICTV of Ukraine, 1992 to 2000.**
  `https://vintagemoviesclub.github.io/ictv-program/` has scans of its schedules by day and city.
- **Georgian newspapers and magazines.**
  Iverieli, the digital library of Georgia: `https://dspace.nplg.gov.ge/community-list` lists its collections, with the sound collection too.
  Trap: its search refuses a script (HTTP 410), so go through the lists.
  Trap: some collections open only in the library.
- **Listings of other sites**: `https://www.vsetv.com/` for Ukraine and `https://epg.by/` for Belarus.
  Both gave a script no answer (checked 2026-12-22), so look for an old date with `lmt archive list`.

## State archives

- **Гостелерадиофонд, the state fund of TV and radio of the USSR and Russia.**
  It gets the legal deposit copies of Russian broadcasts.
  Write a draft of a letter in Russian, which the user sends to the address at `https://gtrf.ru/contacts/index`.
  Give the title, the years and the editorial office.
  Ask which editions the fund holds, with their broadcast dates, and which ones are digitised.
  Such a list can be free, and it can come in some days.
  To order a copy, the user fills in the form at `https://gtrf.ru/sales/index`, which is a paid service.
  Trap: the site often gives a script no answer (checked 2026-12).
  Try it again later, or give the links to the user.
- **Госфильмофонд, the state film archive.**
  `https://gosfilmofond.ru/films/` has a page for each film.
  A page there is evidence that a copy of a "lost" film exists.
  Search with `lmt search 'site:gosfilmofond.ru <title>' --region ru`.
  Trap: the site gave a script no answer on 2026-12-22, and `lmt archive list "gosfilmofond.ru/films/" --match prefix` lists many of its pages.
- **A Soviet film of a republic.**
  Ask Госфильмофонд and also the archive of the republic, because Госфильмофонд returned copies to Georgia and Kazakhstan.

| Archive | What it gives | Address |
| --- | --- | --- |
| Net-film (Russia) | Newsreels and documentaries, with previews | `https://www.net-film.ru/found-page-1/?search=q<words>` |
| РГАКФД (Russia) | The state archive of newsreels, documentaries, photos and sound | `http://www.rgakfd.ru/`: no answer to a script on 2026-12-22 |
| БГАКФФД (Belarus) | An online catalogue of films, video, photos and sound | `https://bgakffd.by/onlajn-katalog`: no answer to a script on 2026-12-22 |
| ЦГА КФДЗ (Kazakhstan) | A film catalogue with fields for the title, year, studio and director | `http://www.kfdz.kz/Kino`: the search needs a browser |
| ЦДАЕА, once ЦДКФФА (Ukraine) | The state archive of films, photos and sound | `https://tsdaea.archives.gov.ua/`: refuses a script with a challenge |

- **The Presidential Library of Russia**, with digitised papers and newsreels: `https://www.prlib.ru/`.
  It often gives a script a security check or no answer (checked 2026-12), so give the link to the user.

## Films and animation

- **The Dovzhenko Centre (Довженко-Центр), the film archive of Ukraine.**
  Its list of films, with the year, the studio, the director and the language of each copy, is a PDF of 280 pages.
  The link is on `https://dovzhenkocentre.org/filmofond/`:

  ```bash
  curl -s -A "lost-media-toolkit" -o files/dovzhenko.pdf https://dovzhenkocentre.org/wp-content/uploads/2025/03/2024_filmofond_baza-filmiv.xlsx-2025.pdf
  ```

- **The Ukrainian version of a Soviet work.**
  Search for it as a separate item, because it can differ from the Russian version.
  It is possible that only one of the two is lost.
  Ask the Dovzhenko Centre, private collectors and foreign archives.

- **Kino-teatr.ru.**
  A database of Soviet and Russian films, TV films and actors: `https://www.kino-teatr.ru/search/?text=<words>`.
  `https://www.kino-teatr.ru/unident/` shows frames of films that nobody identified, and `https://www.kino-teatr.ru/kino/db/undone/movie/` lists unfinished films.

- **Kinopoisk**: the site sends a script to a log-in page, so use Kino-teatr.ru, or search with `site:kinopoisk.ru`.

- **Аниматор.ру, a database of Russian and Soviet animation.**
  It has a page for each film, also for lost ones, with the credits.
  Trap: its search takes Windows-1251 and finds nothing for UTF-8.
  This line searches for "Сердце":

  ```bash
  curl -s -A "lost-media-toolkit" "https://www.animator.ru/db/?p=search&text=%D1%E5%F0%E4%F6%E5" | iconv -f cp1251 -t utf8
  ```

- **Союзмультфильм (Soyuzmultfilm), the studio.**
  Its owners moved its films between a free YouTube channel and paid services.
  So look again when an official copy is gone.

- **Mults.info.**
  `https://mults.info/mults/?s=<words>` searches a large catalogue of cartoons, also of the Soviet republics.
  Its users post lost cartoons on the forum, `https://mults.info/forum/`.

- **The forum of ArjLover, `http://forum.arjlover.net/`.**
  Its section for requests has thousands of topics on Soviet films, cartoons and audio tales.
  Another section holds works that the archive does not have.
  The archive is at `http://multiki.arjlover.net/`.

## Dubs and voice-overs

- **The dub of one local channel.**
  In the 1990s, a local channel could make its own dub, and its partner channels showed it too.
  Search VK for the private pages of people of that city, with the channel and the title.
- **A dub in a national language.**
  Search the title in that language, because it can be completely different: the Kyrgyz dub of "Лунтик" is "Айдан".
  Look for the state broadcaster and its dub studio, such as Дөөлөт (later Котормо) in Kyrgyzstan.
  Look also for the children's channel that repeats the dub.
  A republic of Russia can have such dubs too, for example those of the channel ТНВ in Tatarstan.
- **The translator of a VHS tape.**
  There is no database that identifies these voices by sound.
  The topic "актёры -> фильмы -> переводы", at `https://rutracker.org/forum/viewtopic.php?t=5779581`, lists films with all their known translations.
  The site refuses a script, so give the link to the user.

## Music

- **Неизвестные Песни, `https://acc59.ucoz.net/`.**
  A site that identifies Soviet and Russian songs.
  `https://acc59.ucoz.net/index/neizvestnye_pesni/0-4` lists the unidentified songs, with the marks for what is known.
  The user can ask in its forum or its guest book.
- **Unidentified songs of the CIS**: the page `Список неопознанных/утерянных песен и альбомов СНГ` of the Russian wiki on Fandom, with a link to the sound of each song.
- **Records of the USSR.**
  `https://records.su/` is a catalogue of Soviet records, tapes and discs by label and number.
  Trap: its search gave a script only the start page, so search with `site:records.su`.

## Rutracker

Rutracker (`rutracker.org`) is a tracker with a very wide catalogue of Soviet, Russian and foreign media.
Each release has a long description: the source, the channel, the broadcast date, the language tracks and screenshots.

- **A release with no seeds.**
  Its description is still evidence that a copy exists, and its uploader is a contact.
- **To find a topic.**
  Use `lmt search 'site:rutracker.org <title>' --region ru`, and read the text that the engines give.
  Trap: the topic pages refuse a script with a Cloudflare challenge (checked 2026-12-22), so give the links to the user.
- **The voice-over of a release.**
  Read the list of the sound tracks, because an old voice-over from a VHS tape can survive only there.

## Help with a memory

- **Pikabu (`https://pikabu.ru/`).**
  People ask others there to name an old programme.
  Search with `lmt search 'site:pikabu.ru помогите вспомнить передачу' --region ru`, and add what the user remembers.
- **Old question sites, forums and LiveJournal**: use the same words with `date:<20120101`, as in the section on web search.

## Shops

| Country | Search address | Access (checked 2026-12-22) |
| --- | --- | --- |
| Russia | Avito, `https://www.avito.ru/all?q=vhs` | Refuses a script (HTTP 429): give the link to the user |
| Russia, auctions for collectors | Meshok, `https://meshok.net/` | Refuses a script with a challenge: give the link to the user |
| Ukraine | `https://www.olx.ua/uk/list/q-vhs/` | Answers |
| Ukraine, auctions for collectors | Violity, `https://auction.violity.com/search?query=vhs` | Refuses a script with a challenge: give the link to the user |
| Kazakhstan | `https://www.olx.kz/list/q-vhs/` | Answers, but can refuse (HTTP 403) |
| Uzbekistan | `https://www.olx.uz/list/q-vhs/` | Answers, but can refuse (HTTP 403) |
| Belarus | Kufar, `https://www.kufar.by/l?query=vhs` | Refuses a script (HTTP 403): give the link to the user |
| Armenia | `https://www.list.am/category?q=vhs` | Refuses a script with a challenge: give the link to the user |

- **Words for a search in a shop**: `видеокассета`, `VHS`, `запись с ТВ`, and in Ukrainian `відеокасета`.
  A tape with home recordings (`с записями`) can hold a broadcast that its seller does not name.
