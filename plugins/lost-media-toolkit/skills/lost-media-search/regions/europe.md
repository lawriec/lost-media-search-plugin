# Europe

This file gives the national archives, broadcaster archives, search engines, video sites and shops that hold European media, with the sites that refuse automated readers.

- The method for Europe
- All of Europe
- France
- Germany, Austria and Switzerland
- The Netherlands and Belgium
- The United Kingdom
- The Nordic countries
- Southern Europe
- Central and Eastern Europe

## The method for Europe

- Search in the language of the country, with the diacritics.
  A search without the diacritics can miss the pages that use them.
- Look first at the free archive of the national broadcaster.
  Many European public broadcasters put old programmes online, and a search engine shows few of them.
- Look for the broadcast date in the digitised newspapers of the country, because their TV listings give the channel, the date and often the episode title.
- A European archive often shows a programme only in its building.
  When the online catalogue lists the programme, a copy exists, so the media is not lost even if the public cannot watch it online.

## All of Europe

- Europeana (`europeana.eu`) searches the digital collections of many European libraries, archives and museums in one place (checked 2026-12).
- The European Film Gateway (`europeanfilmgateway.eu`) searches the film collections of European film archives (checked 2026-12).

## France

- Gallica (`gallica.bnf.fr`), the digital library of the BnF, holds French newspapers and magazines with full-text search, so it holds old TV listings.
  It gave a Cloudflare challenge to a plain request (checked 2026-12).
  Find pages with a web search with `site:gallica.bnf.fr`, or give the user the link to open.
- INA (`ina.fr`) keeps the archive of French television and radio.
  Its public site has free clips and articles, and its search page answered a plain request (checked 2026-12).
  The catalogue of the INA (`catalogue.ina.fr`) lists the programmes that INA holds, also those that the public can watch only in its reading rooms.
  So a hit in the catalogue proves that a copy exists.
- Dailymotion (`dailymotion.com`) holds many French uploads of old TV, cartoon openings and commercials.
  Its search page gave 0 items through yt-dlp, but its public API needs no key (checked 2026-12):

```bash
curl -sG -A "generic-research-client/1.0" "https://api.dailymotion.com/videos" --data-urlencode "search=générique dessin animé 1985" --data-urlencode "fields=id,title,created_time,owner.screenname" --data-urlencode "sort=relevance" --data-urlencode "limit=50"
```

- The page of each result is `https://www.dailymotion.com/video/<id>`, and `sort=old` gives the oldest uploads first.
- Leboncoin (`leboncoin.fr`) is the main French classifieds site.
  It gave HTTP 403 to a plain request (checked 2026-12), so give the link to the user.

## Germany, Austria and Switzerland

- The Deutsche Digitale Bibliothek (`deutsche-digitale-bibliothek.de`) searches German libraries and archives, and it answered a plain request (checked 2026-12).
  Its newspaper portal (`/newspaper`) gave a bot check to a plain request (checked 2026-12).
- Fernsehserien.de (`fernsehserien.de`) gives the German broadcasts of each series, with the channel and the date of each episode.
  It gave an empty answer (HTTP 202) to a plain request (checked 2026-12), so find its pages with a web search, or give the link to the user.
- The Österreichische Mediathek (`mediathek.at`) holds Austrian audio and video recordings, with an online catalogue (checked 2026-12).
- Memobase (`memobase.ch`) searches the audiovisual heritage of Switzerland.
  It gave HTTP 403 to a plain request (checked 2026-12), so give the link to the user.
- Kleinanzeigen (`kleinanzeigen.de`) is the main German classifieds site, and it answered a plain request (checked 2026-12).
  eBay Germany (`ebay.de`) gave HTTP 403 to a plain request (checked 2026-12).

## The Netherlands and Belgium

- Delpher (`delpher.nl`) holds Dutch newspapers, books and magazines with full-text search, and it answered a plain request (checked 2026-12).
  Use it for Dutch TV and radio listings.
- Beeld & Geluid (`beeldengeluid.nl`) keeps the archive of Dutch broadcasting.
  Its catalogue search did not answer a plain request (checked 2026-12), so give the link to the user.
- Marktplaats (`marktplaats.nl`) is the main Dutch classifieds site, and it answered a plain request (checked 2026-12).
- Belgian media is in Dutch or in French, so search in the language of the channel.

## The United Kingdom

- BBC Genome (`genome.ch.bbc.co.uk`) holds the BBC listings of the Radio Times from 1923 to 2009.
  Its search gave a human verification page to a plain request (checked 2026-12).
  Find its pages with a web search with `site:genome.ch.bbc.co.uk`, or give the link to the user.
- The BFI Collections Search (`collections-search.bfi.org.uk`) is the online catalogue of the BFI National Archive (checked 2026-12).
  A hit shows that the archive holds a film or a programme.

## The Nordic countries

- SVT puts old Swedish programmes on its free service Öppet arkiv, which is now a part of SVT Play (`svtplay.se/kategori/oppet-arkiv`, checked 2026-12).
- Svensk mediedatabas (`smdb.kb.se`) is the catalogue of the National Library of Sweden for Swedish radio, TV, film and recordings (checked 2026-12).
  Use it to confirm that a Swedish broadcast existed, and on which date.
- Yle Elävä arkisto (`yle.fi/elavaarkisto`) shows old Finnish programmes and clips for free (checked 2026-12).
  The Finnish film database Elonet (`elonet.finna.fi`) gave a Cloudflare challenge to a plain request (checked 2026-12).

## Southern Europe

- RTVE shows old Spanish programmes for free in its archive (`rtve.es/play/archivo/`, checked 2026-12).
- Todocoleccion (`todocoleccion.net`) is a Spanish market for collectors, with VHS tapes, comics and toys, and it answered a plain request (checked 2026-12).
  Wallapop gave HTTP 403 to a plain request (checked 2026-12).
- RTP keeps old Portuguese programmes in RTP Arquivos (`arquivos.rtp.pt`).
  It gave HTTP 406 to a plain request (checked 2026-12), so give the link to the user.
- Rai Teche (`teche.rai.it`) is the archive of the Italian broadcaster Rai, and RaiPlay (`raiplay.it`) shows many old Rai programmes (checked 2026-12).
  Subito, the main Italian classifieds site, gave HTTP 403 to a plain request (checked 2026-12).

## Central and Eastern Europe

- CDA (`cda.pl`) is a Polish video site with uploads of films, series and TV, and it answered a plain request (checked 2026-12).
  Search it for Polish uploads that are not on YouTube.
- Polona (`polona.pl`) holds the digitised books, magazines and newspapers of the National Library of Poland (checked 2026-12).
- Allegro (`allegro.pl`), the main Polish market, gave HTTP 403 to a plain request (checked 2026-12).
- Seznam (`seznam.cz`) is a Czech search engine with its own index of the Czech web, and its search page answered a plain request (checked 2026-12).
  Use it for Czech media together with the web search, because its index is different.
