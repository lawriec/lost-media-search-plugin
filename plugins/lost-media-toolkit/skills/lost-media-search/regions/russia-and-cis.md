# Russia and the CIS

This file gives the search engines, video sites, trackers, archives and communities that hold media from Russia and the other countries of the former Soviet Union, and the terms that find it.

- Terms
- Search engines
- Video sites
- Rutracker
- Archives and databases
- Communities
- Shops
- Ukraine and the other countries

## Terms

Search in Cyrillic, because Russian pages seldom give a transliterated title.

| Term | Meaning |
| --- | --- |
| передача, программа, выпуск | programme, edition of a programme |
| серия, мультфильм, мультсериал | episode, cartoon, animated series |
| реклама, рекламный блок | commercial, commercial break |
| заставка, анонс | ident or opening, promo |
| эфир, запись с эфира | broadcast, off-air recording |
| оцифровка, VHS-рип | digitisation, copy from a tape |
| утерянный, утерянные медиа, лост медиа | lost, lost media |
| ищу, помогите найти, помогите вспомнить | I am looking for, help me find, help me remember |
| советский, ЦТ СССР | Soviet, Central Television of the USSR |

The release names on trackers use the tags `TVRip`, `SATRip` and `VHSRip` for copies from a broadcast, a satellite or a tape.
Add the tag to the title, because it finds home recordings and not later releases.

## Search engines

- Yandex (`yandex.ru`) is the main search engine of Russia.
  Its web search gave a captcha to a plain request (checked 2026-12).
  A web search with the Russian language setting finds much, and for a deeper search, give the user the exact Yandex query.
- Yandex Video (`https://yandex.ru/video/search?text=<query>`) gave results to a plain request (checked 2026-12).
  One search gave videos from Rutube, OK and Dzen, so use it as the first video search for Russian media.

## Video sites

- VK Video (`vk.com/video`, `vkvideo.ru`) holds a large library of old TV, films and cartoons that other sites removed.
  A plain request went into a loop of login redirects (checked 2026-12), so find videos through Yandex Video or a web search.
  yt-dlp read a public VK video from its URL (checked 2026-12).
- Rutube (`rutube.ru`) holds Russian TV and films, and its search page answered a plain request (checked 2026-12).
  yt-dlp read a Rutube video (checked 2026-12).
- OK (`ok.ru`, Odnoklassniki) is a social network with many uploads of old TV recordings.
  Its videos appear in Yandex Video.
- Dzen (`dzen.ru`) holds video too, and its videos appear in Yandex Video.

## Rutracker

Rutracker (`rutracker.org`) is a Russian tracker with a very wide catalogue of international and Soviet media.
Each release has a long description: the source, the channel, the date of the broadcast, the language tracks and screenshots.
This description is evidence even when nobody seeds the release.

- The topic pages and the search gave a Cloudflare challenge to a plain request (checked 2026-12).
  Find topics with a web search with `site:rutracker.org`, and give the links to the user.
- A topic often lists the dub or the voice-over of a release, for example a single-voice translation of a VHS tape.
  Such a voice-over can be the only surviving copy of a foreign film in a version that people remember.

## Archives and databases

- Gosteleradiofond (`gtrf.ru`) is the state fund of Soviet and Russian television and radio programmes.
  It receives the legal deposit copies of Russian broadcasts, and it supplies material as a paid service.
  It is a contact for a Soviet or Russian programme, and a purchase is the user's decision.
- Net-film (`net-film.ru`) is an online archive of Soviet and Russian newsreels and documentaries, with a catalogue and preview clips (checked 2026-12).
- Kino-teatr.ru (`kino-teatr.ru`) is a database of Soviet and Russian films, TV films and actors, and it answered a plain request (checked 2026-12).
- Kinopoisk sent a plain request to a Yandex login (checked 2026-12), so use Kino-teatr.ru or a web search in its place.

## Communities

- The Russian Lost Media wiki is at `lostmedia.fandom.com/ru` (Утерянные медиа Вики).
  Its API answered a plain request (checked 2026-12), so read it through the API and not through the HTML pages.
- Pikabu (`pikabu.ru`) is a Russian site of posts and comments, where people ask others to name an old programme that they remember.
  Its posts appear in a web search with `site:pikabu.ru` and a phrase such as `помогите вспомнить передачу`.
- Many Russian searchers use the English loan "лост медиа", so search that form too.

## Shops

- Avito (`avito.ru`) is the main Russian classifieds site, and Meshok (`meshok.net`) is an auction site for collectors.
  Avito gave HTTP 429 for the address, and Meshok gave a Cloudflare challenge, to a plain request (checked 2026-12).
  Give the links to the user, and a purchase is the user's decision.

## Ukraine and the other countries

- Search Ukrainian media in Ukrainian and in Russian, because many Ukrainian channels broadcast in both languages.
- Ukraine blocked VK, OK and Yandex in 2017.
  So look for Ukrainian uploads from before 2017 on VK and OK too, and not only on YouTube.
- For Belarus, Kazakhstan and the other countries, search in the national language and in Russian.
  Russian was the common language of their TV and press for many years.
