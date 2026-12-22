# 2026-12-22: survey of the search engines of SearXNG

`lmt search` asked few engines, because SearXNG by default asks few.
The maintainer decided on 2026-12-22: "we should have far more on by default", and the settings must fit the search for lost media.
This record gives what each engine did, and the decision for each one with its reason.

- SearXNG is at the commit `7338ddb4683a620c534c4803b7c29dc091949131`, with 360 engines: 82 on, 181 off (`disabled`) and 97 that do not load (`inactive`).
- `uv run task survey` sent one query to each engine: `Doctor Who missing episodes` for `general`, and `Doctor Who` for each other category.
- An engine had 20 s.
- The computer was on a VPN, with the address of a data center.
  Engines refuse such an address more often than the address of a home, so a refusal here does not prove that an engine fails for a user.
- Run the survey again from the address of a home, and compare the two tables.

## The rule

An engine is on when it needs no key, it helps to find lost media, and nothing proves that it is useless.
Thus a refusal alone does not turn an engine off.
These reasons turn an engine off:

- Its code solves the captcha or the challenge of the site: a captcha is a refusal.
- Its answers have no relation to the query, or its results have no address.
- It gives the results of an index that is on.
- The service does not run, or the site has a new form that the engine does not read.
- It gives no answer in 20 s, because each search would wait for it.
- It is about another subject, or it needs a key, or it is for a shadow library.

An engine whose answers are good only in the language of one region is on only for that region.

## The engines that did not get a query

| Engines | Reason |
| --- | --- |
| `mojeek`, `mojeek images`, `mojeek news`, `startpage`, `startpage images`, `startpage news`, `duckduckgo web`, `ayo`, `magnific`, `seekninja`, `tiger`, `tiger news` | The code of the engine solves the captcha or the challenge of the site. The settings do not load them |
| `braveapi`, `marginalia`, `kagi`, `exaapi`, `jina`, `yandex_api`, `freesound` and others | The engine needs a key |
| `wikipedia`, `wikidata`, `openstreetmap` | They load only with a contact address (`LMT_CONTACT`) |
| `torznab eztv`, `elasticsearch` | They need a server of the user |
| The engines for translation, currency, icons, maps, software and science | They do not search for media |

## The new pages of the uncertain indexes

Three queries went to each index: `Cry Baby Lane Nickelodeon`, `Clockman About Dressy Sally animation` and `Max Headroom broadcast signal intrusion 1987`.
The table gives the results that name the subject, and how many of them Google and Yahoo did not give.

| Engine | Query 1 | Query 2 | Query 3 |
| --- | --- | --- | --- |
| yandex | 14, new 10 | 14, new 8 | 15, new 13 |
| keenable | 9, new 3 | 10, new 4 | 10, new 7 |
| xprivo | 10, new 4 | 10, new 4 | 9, new 7 |
| mwmbl | 9, new 7 | 3, new 1 | 9, new 7 |
| readerfunded | 5, new 5 | 7, new 7 | 9, new 9 |
| seznam | 6, new 4 | 8, new 5 | 4, new 3 |
| purili | 4, new 2 | 3, new 3 | 6, new 6 |
| fynd | 0, new 0 | 1, new 1 | 2, new 2 |
| encyclosearch | 0, new 0 | 0, new 0 | 2, new 2 |
| neocities | 0, new 0 | 0, new 0 | 2, new 2 |
| wiby | 0, new 0 | 0, new 0 | 1, new 1 |
| boardreader | 0, new 0 | 0, new 0 | 1, new 1 |
| xonaly | 1, new 0 | 0, new 0 | 1, new 1 |
| rawweb | 0, new 0 | 0, new 0 | 0, new 0 |
| openlibrary | 0, new 0 | 0, new 0 | 0, new 0 |
| crowdview | 0, new 0 | 0, new 0 | 0, new 0 |
| littlelayer | 0, new 0 | 0, new 0 | 0, new 0 |

More queries showed what an engine is good for:

- `Pinwheel Nickelodeon`: `wiby` gave a programme list of 1982, `neocities` gave lists of the 1980s, `readerfunded` gave the Lost Media Wiki, and `keenable` gave an item of the Internet Archive.
  `mwmbl` and `openlibrary` gave nothing, and `xonaly` and `purili` gave pages with no relation.
- In the language of the region: `yandex` was very good for Russian, `seznam` for Czech, `360search` for Chinese, `naver` for Korean, `abcnyheter` for Norwegian and `mediathekviewweb` for German.

## The table

"With the title" counts the results that name the series.
"Decision" is `on` for each search, the regions that add the engine, or `off`.

### general

| Engine | Answer | Results | With the title | Seconds | Decision | Reason |
| --- | --- | --- | --- | --- | --- | --- |
| 360search | answers | 5 | 5 | 4.8 | `--region` cn, hk, tw | A Chinese index: good for a Chinese query |
| abcnyheter | answers | 10 | 9 | 2.0 | `--region` no | A Norwegian index: good for a Norwegian query |
| authentic | error: HTTP error | 0 | 0 | 0.2 | off | The service or its engine does not work: an error at each request |
| avalw | answers | 3 | 0 | 0.4 | off | Its answers have no relation to the query |
| baidu | error: parsing error | 0 | 0 | 1.7 | `--region` cn, hk, tw | A Chinese index; this address got a page with no result |
| bing | answers | 10 | 0 | 0.3 | off | Its answers have no relation to the query |
| boardreader | answers | 9 | 7 | 0.9 | on | Forums, which the large indexes show only in part |
| bpb | answers | 0 | 0 | 1.0 | off | The German federal agency for civic education: too narrow |
| cl0q | answers | 0 | 0 | 0.6 | off | It gave nothing; it searches for domains |
| crowdview | answers | 0 | 0 | 0.6 | off | It gave nothing for any of 4 or more queries |
| yep | error: HTTP error | 0 | 0 | 0.2 | off | The service or its engine does not work: an error at each request |
| ddg definitions | answers | 1 | 1 | 0.2 | off | One definition, and no list of pages |
| encyclosearch | answers | 15 | 15 | 0.5 | on | Encyclopedias; quick, and few new pages; low weight |
| dogpile | refuses: access denied | 0 | 0 | 0.2 | off | Its results come from Google or Yahoo, which are on: no new page |
| duckduckgo | refuses: access denied | 0 | 0 | 0.7 | on | A large index of the web; it refused only this address |
| tineye | not asked | 0 | 0 | 0.0 | off | It searches with an image, and not with words |
| fastbot | refuses: access denied | 0 | 0 | 0.1 | `--region` at, ch, de | A German index; it refused only this address |
| findborg | refuses: access denied | 0 | 0 | 0.8 | off | Its results come from Brave; it answered no query |
| fireball | refuses: access denied | 0 | 0 | 0.2 | off | No own index is known, so a new page is not likely |
| fynd | answers | 10 | 10 | 1.5 | on | Few new pages, but it found pages that the large indexes did not give; low weight |
| gabanza | error: SSL error | 0 | 0 | 0.8 | off | The service or its engine does not work: an error at each request |
| gmx | answers | 10 | 10 | 0.7 | off | Its results are the most similar to those of Google, which is on |
| google | answers | 9 | 8 | 0.8 | off | The same index as `google cse` |
| google cse | answers | 20 | 20 | 1.0 | on | A large index of the web |
| grokipedia | answers | 10 | 9 | 0.6 | off | An encyclopedia that a model writes: no source for a fact |
| iseek | error: timeout | 0 | 0 | 20.0 | off | No answer in 20 s, so each search would wait for it |
| kavunka demo | error: timeout | 0 | 0 | 20.0 | off | No answer in 20 s, so each search would wait for it |
| keenable | answers | 10 | 10 | 0.5 | on | Its own index; it gave 3 to 7 good pages for each query that Google and Yahoo did not give |
| kozmonavt | error: HTTP error | 0 | 0 | 0.4 | off | The service or its engine does not work: an error at each request |
| kukei | error: timeout | 0 | 0 | 20.0 | off | No answer in 20 s, so each search would wait for it |
| littlelayer | answers | 0 | 0 | 0.8 | off | It gave nothing for any of 4 or more queries |
| luxxle | refuses: access denied | 0 | 0 | 1.0 | off | No own index is known, so a new page is not likely |
| mwmbl | answers | 14 | 14 | 3.5 | on | An index that volunteers make; up to 7 good new pages for a query |
| neocities | answers | 80 | 14 | 1.6 | on | The sites of Neocities, with old programme lists; it also gives pages with one word of the query; low weight |
| openlibrary | answers | 10 | 3 | 4.7 | on | Books and annuals about a title |
| purili | answers | 10 | 10 | 7.4 | off | It needs 3 to 7 s for few good pages, so each search would wait for it |
| quark | error: unexpected crash | 0 | 0 | 2.6 | `--region` cn, hk, tw | A Chinese index; the engine stopped with an error at the page for this address |
| qwant | refuses: access denied | 0 | 0 | 0.2 | on | A large index of the web; it refused only this address |
| rawweb | answers | 9 | 8 | 0.8 | on | The small web: blogs and personal sites |
| readerfunded | answers | 20 | 20 | 6.5 | on | Blogs and essays; 5 to 9 good new pages for a query; slow at times |
| searchmysite | refuses: access denied | 0 | 0 | 0.1 | on | The small web; it refused only this address |
| searchrockit | answers | 0 | 0 | 6.5 | off | Its results come from Google or Yahoo, which are on: no new page |
| sogou | error: unexpected crash | 0 | 0 | 1.6 | `--region` cn, hk, tw | A Chinese index; the engine stopped with an error at the page for this address |
| privacywall | refuses: access denied | 0 | 0 | 0.3 | off | No own index is known, so a new page is not likely |
| tonline | answers | 0 | 0 | 0.2 | off | Its results come from Google or Yahoo, which are on: no new page |
| tusksearch | error: HTTP error | 0 | 0 | 0.7 | off | Its results come from Brave; it answered no query |
| unobtanium | error: HTTP error | 0 | 0 | 0.3 | on | The small web; the status 418 is a refusal of this address |
| yandex | answers | 10 | 9 | 0.9 | on | A large index of the web |
| yahoo | answers | 7 | 7 | 0.9 | on | A large index of the web, which also gives suggestions |
| wiby | answers | 12 | 0 | 0.6 | on | The old web of personal sites; the first result for `Pinwheel Nickelodeon` was a programme list of 1982; low weight |
| wikibooks | answers | 5 | 1 | 0.3 | off | A wiki with another subject than media |
| wikiquote | answers | 5 | 4 | 0.5 | off | A wiki with another subject than media |
| wikisource | answers | 5 | 0 | 0.4 | off | A wiki with another subject than media |
| wikispecies | answers | 0 | 0 | 0.4 | off | A wiki with another subject than media |
| wikiversity | answers | 5 | 0 | 0.4 | off | A wiki with another subject than media |
| wikivoyage | answers | 5 | 0 | 0.5 | off | A wiki with another subject than media |
| wolframalpha | error: timeout | 0 | 0 | 2.0 | off | No search for media: a calculator of facts |
| seznam | answers | 10 | 10 | 1.8 | `--region` cz | A Czech index: very good for a Czech query |
| naver | answers | 9 | 9 | 2.3 | `--region` kr | The largest index of South Korea; some addresses do not go with their titles |
| neosearch | error: server API error | 0 | 0 | 0.7 | off | The service or its engine does not work: an error at each request |
| yacy | error: timeout | 0 | 0 | 20.0 | off | No answer in 20 s, so each search would wait for it |
| reloado | error: unexpected crash | 0 | 0 | 0.8 | off | No own index is known, so a new page is not likely |
| resulthunter | error: HTTP error | 0 | 0 | 0.4 | off | Its results come from Brave; it answered no query |
| searchch | answers | 0 | 0 | 0.2 | off | It gave nothing, and the site answers with an empty page |
| searchzee | error: parsing error | 0 | 0 | 0.3 | off | The service or its engine does not work: an error at each request |
| startpagina | error: parsing error | 0 | 0 | 2.4 | off | Its results come from Google or Yahoo, which are on: no new page |
| swisscows | refuses: access denied | 0 | 0 | 0.2 | off | No own index is known, so a new page is not likely |
| vuhuv | answers | 0 | 0 | 0.4 | off | It gave nothing, or no answer in 20 s |
| wikimini | error: timeout | 0 | 0 | 20.0 | off | No answer in 20 s, so each search would wait for it |
| xonaly | answers | 8 | 1 | 2.7 | off | Few answers go with the query |
| xprivo | answers | 10 | 9 | 2.1 | on | It gave 4 to 7 good pages for each query that Google and Yahoo did not give; it refused after about 5 searches |
| zapmeta | refuses: access denied | 0 | 0 | 0.2 | off | No own index is known, so a new page is not likely |
| brave | answers | 26 | 25 | 0.9 | off | Its results have no address: Brave gives a redirect with no host |
| metacrawler | error: parsing error | 0 | 0 | 0.5 | off | Its results come from Google or Yahoo, which are on: no new page |
| zoo search | refuses: access denied | 0 | 0 | 0.2 | off | Its results come from Google or Yahoo, which are on: no new page |
| s1search | answers | 4 | 4 | 0.4 | off | Its results come from Google or Yahoo, which are on: no new page |

### videos

| Engine | Answer | Results | With the title | Seconds | Decision | Reason |
| --- | --- | --- | --- | --- | --- | --- |
| 360search videos | answers | 10 | 10 | 2.8 | `--region` cn, hk, tw | Chinese video sites: good for a Chinese query |
| acfun | answers | 30 | 16 | 2.5 | `--region` cn, hk, tw | Chinese video sites: good for a Chinese query |
| bilibili | answers | 20 | 20 | 2.0 | on | A video site with many foreign programmes; its answers often do not go with a query in Latin letters; low weight |
| bing videos | answers | 50 | 40 | 0.6 | on | A large index of videos |
| bitchute | error: parsing error | 0 | 0 | 0.7 | on | A video site; this address got a page with no result |
| media.ccc.de | answers | 25 | 1 | 2.0 | off | Talks about technology only |
| dogpile videos | refuses: access denied | 0 | 0 | 0.1 | off | The same service as its engine for `general` |
| duckduckgo videos | answers | 59 | 19 | 0.7 | on | A large index of videos; it refused only this address |
| findborg videos | refuses: access denied | 0 | 0 | 0.2 | off | The same service as its engine for `general` |
| findfiles videos | refuses: access denied | 0 | 0 | 0.1 | on | It refused only this address |
| fireball videos | refuses: access denied | 0 | 0 | 0.1 | off | The same service as its engine for `general` |
| google videos | refuses: CAPTCHA | 0 | 0 | 0.2 | on | A large index of videos; it refused only this address |
| google play movies | answers | 60 | 22 | 0.6 | off | A shop of films |
| ina | answers | 0 | 0 | 0.3 | `--region` fr | The archive of French television and radio, with our own engine: the engine of SearXNG gives nothing |
| iqiyi | answers | 22 | 4 | 1.3 | `--region` cn, hk, tw | Chinese video sites: good for a Chinese query |
| luxxle videos | refuses: access denied | 0 | 0 | 0.7 | off | The same service as its engine for `general` |
| niconico | answers | 0 | 0 | 0.6 | off | The site has a new form, and the engine finds nothing in it |
| odysee | answers | 20 | 20 | 0.8 | on | A video site next to YouTube |
| piped | answers | 20 | 19 | 1.1 | off | It gives the videos of YouTube, which is on |
| pixabay videos | answers | 0 | 0 | 0.2 | off | Free stock media: no lost media |
| qwant videos | refuses: access denied | 0 | 0 | 0.0 | on | A large index of videos; it refused only this address |
| sepiasearch | answers | 10 | 10 | 0.2 | on | The search of all PeerTube sites |
| sogou videos | answers | 25 | 25 | 2.4 | `--region` cn, hk, tw | Chinese video sites: good for a Chinese query |
| privacywall videos | refuses: access denied | 0 | 0 | 0.1 | off | The same service as its engine for `general` |
| tonline videos | answers | 19 | 12 | 1.4 | off | It gives the videos of YouTube, which is on |
| tusksearch videos | error: HTTP error | 0 | 0 | 0.3 | off | The same service as its engine for `general` |
| youtube | answers | 19 | 19 | 1.3 | on | The largest video site |
| dailymotion | answers | 10 | 10 | 0.8 | on | A video site next to YouTube |
| vimeo | refuses: access denied | 0 | 0 | 0.1 | on | A video site; it refused only this address |
| wikicommons.videos | answers | 10 | 10 | 0.7 | on | Free media with their source |
| naver videos | answers | 0 | 0 | 1.9 | off | The site has a new form, and the engine finds nothing in it |
| peertube | error: HTTP error | 0 | 0 | 0.2 | off | One site only, and the engine has an error; `sepiasearch` has all sites |
| mediathekviewweb | answers | 9 | 1 | 0.2 | `--region` at, ch, de | The programmes of the German, Austrian and Swiss public channels |
| rumble | refuses: access denied | 0 | 0 | 0.1 | on | A video site; it refused only this address |
| startpagina videos | error: parsing error | 0 | 0 | 18.1 | off | The same service as its engine for `general` |
| swisscows videos | refuses: access denied | 0 | 0 | 0.2 | off | The same service as its engine for `general` |
| vuhuv videos | answers | 0 | 0 | 0.3 | off | It gave nothing |
| xprivo videos | answers | 10 | 10 | 1.2 | off | It gives the videos of YouTube, which is on |
| brave.videos | answers | 50 | 50 | 0.6 | on | A large index of videos |

### files

| Engine | Answer | Results | With the title | Seconds | Decision | Reason |
| --- | --- | --- | --- | --- | --- | --- |
| annas archive | error: SSL error | 0 | 0 | 1.3 | off | A shadow library: a question for the maintainer |
| btdigg | answers | 0 | 0 | 6.6 | on | A torrent index; the site gave this address a captcha page, which SearXNG reads as an empty answer |
| findfiles | refuses: access denied | 0 | 0 | 0.2 | on | It refused only this address |
| kickass | error: SSL error | 0 | 0 | 0.2 | on | It refused only this address |
| library genesis | error: timeout | 0 | 0 | 20.0 | off | A shadow library: a question for the maintainer |
| z-library | error: unexpected crash | 0 | 0 | 0.6 | off | A shadow library: a question for the maintainer |
| nyaa | answers | 0 | 0 | 0.2 | on | Torrents of anime and Japanese television: 75 results for `Doraemon` |
| openrepos | error: timeout | 0 | 0 | 20.0 | off | Programs for telephones; no answer in 20 s |
| piratebay | answers | 100 | 100 | 1.1 | on | A torrent index |
| tokyotoshokan | refuses: access denied | 0 | 0 | 0.1 | on | It refused only this address |
| solidtorrents | answers | 0 | 0 | 0.4 | off | The site has a new form, and the engine finds nothing in it |
| wikicommons.files | answers | 10 | 0 | 0.8 | on | Free media with their source |
| 1337x | refuses: access denied | 0 | 0 | 0.2 | on | It refused only this address |
| bt4g | answers | 15 | 12 | 0.3 | on | A torrent index |

### images

| Engine | Answer | Results | With the title | Seconds | Decision | Reason |
| --- | --- | --- | --- | --- | --- | --- |
| artic | answers | 20 | 0 | 0.5 | off | Its subject is too narrow |
| artstation | answers | 20 | 12 | 0.5 | on | Art of fans and of people who worked on media |
| baidu images | answers | 10 | 9 | 2.4 | `--region` cn, hk, tw | A Chinese index of images |
| bing images | answers | 28 | 27 | 0.4 | on | A large index of images |
| openverse | answers | 20 | 20 | 0.8 | on | Free images of many archives |
| deviantart | answers | 24 | 17 | 2.2 | on | Art of fans and of people who worked on media |
| dogpile images | refuses: access denied | 0 | 0 | 0.1 | off | The same service as its engine for `general` |
| duckduckgo images | error: parsing error | 0 | 0 | 0.4 | on | It refused only this address |
| findborg images | refuses: access denied | 0 | 0 | 0.2 | off | The same service as its engine for `general` |
| findfiles images | refuses: access denied | 0 | 0 | 0.1 | on | It refused only this address |
| findthatmeme | answers | 50 | 33 | 1.2 | off | Its subject is too narrow |
| flickr | answers | 25 | 23 | 1.6 | on | Photos of people, also scans of old print |
| frinkiac | answers | 36 | 0 | 0.4 | off | Its subject is too narrow |
| giphy | answers | 15 | 15 | 0.9 | off | Its subject is too narrow |
| google images | answers | 20 | 12 | 0.7 | off | The same index as `google cse images` |
| google cse images | answers | 20 | 19 | 1.6 | on | A large index of images |
| imgur | refuses: access denied | 0 | 0 | 0.1 | on | It refused only this address |
| ipernity | refuses: access denied | 0 | 0 | 0.2 | on | It refused only this address |
| luxxle images | refuses: access denied | 0 | 0 | 0.7 | off | The same service as its engine for `general` |
| openclipart | answers | 1 | 0 | 0.4 | off | Free stock media: no lost media |
| pinterest | answers | 18 | 8 | 1.2 | on | Collections of old pictures |
| pixiv | answers | 60 | 60 | 0.8 | `--region` jp | Japanese art; good for a Japanese title |
| public domain image archive | error: unexpected crash | 0 | 0 | 0.3 | off | The engine stops with an error: the site has a new form |
| purili images | answers | 0 | 0 | 0.8 | off | It gave nothing |
| quark images | answers | 10 | 10 | 2.3 | `--region` cn, hk, tw | A Chinese index of images |
| qwant images | refuses: access denied | 0 | 0 | 0.0 | on | It refused only this address |
| searchrockit images | answers | 0 | 0 | 0.7 | off | The same service as its engine for `general` |
| sogou images | answers | 0 | 0 | 1.9 | off | The site has a new form, and the engine finds nothing in it |
| privacywall images | refuses: access denied | 0 | 0 | 0.1 | off | The same service as its engine for `general` |
| tonline images | answers | 0 | 0 | 0.1 | off | The same service as its engine for `general` |
| tusksearch images | error: HTTP error | 0 | 0 | 0.3 | off | The same service as its engine for `general` |
| yandex images | answers | 30 | 26 | 0.9 | on | A large index of images |
| wikicommons.images | answers | 10 | 10 | 0.8 | on | Free media with their source |
| naver images | answers | 50 | 26 | 1.5 | `--region` kr | A Korean index of images |
| yacy images | error: timeout | 0 | 0 | 20.0 | off | No answer in 20 s, so each search would wait for it |
| resulthunter images | error: HTTP error | 0 | 0 | 0.4 | off | The same service as its engine for `general` |
| startpagina images | error: parsing error | 0 | 0 | 6.0 | off | The same service as its engine for `general` |
| swisscows images | refuses: access denied | 0 | 0 | 0.2 | off | The same service as its engine for `general` |
| vuhuv images | answers | 0 | 0 | 0.4 | off | It gave nothing |
| wallhaven | answers | 24 | 0 | 0.5 | off | Free stock media: no lost media |
| brave.images | answers | 200 | 185 | 1.2 | on | A large index of images |

### news

| Engine | Answer | Results | With the title | Seconds | Decision | Reason |
| --- | --- | --- | --- | --- | --- | --- |
| ansa | answers | 0 | 0 | 0.5 | `--region` it | Italian news |
| bing news | answers | 5 | 5 | 0.3 | on | A large index of news |
| chinaso news | answers | 10 | 10 | 2.2 | `--region` cn, hk, tw | Chinese news |
| dogpile news | refuses: access denied | 0 | 0 | 0.1 | off | The same service as its engine for `general` |
| duckduckgo news | answers | 23 | 23 | 0.5 | on | It refused only this address |
| findborg news | refuses: access denied | 0 | 0 | 0.2 | off | The same service as its engine for `general` |
| fireball news | refuses: access denied | 0 | 0 | 0.1 | off | The same service as its engine for `general` |
| google news | refuses: CAPTCHA | 0 | 0 | 0.1 | on | It refused only this address |
| il post | answers | 10 | 1 | 0.2 | `--region` it | Italian news |
| luxxle news | refuses: access denied | 0 | 0 | 0.4 | off | The same service as its engine for `general` |
| purili news | answers | 98 | 0 | 0.4 | off | Its answers have no relation to the query |
| qwant news | refuses: access denied | 0 | 0 | 0.0 | on | It refused only this address |
| reuters | error: HTTP error | 0 | 0 | 0.2 | on | It refused only this address |
| searchrockit news | answers | 8 | 1 | 3.8 | off | The same service as its engine for `general` |
| sogou wechat | error: parsing error | 0 | 0 | 1.9 | `--region` cn, hk, tw | Chinese news; this address got an empty page |
| tagesschau | answers | 0 | 0 | 0.3 | `--region` at, ch, de | German news of the public channels |
| tonline news | answers | 0 | 0 | 0.3 | off | The same service as its engine for `general` |
| tusksearch news | error: HTTP error | 0 | 0 | 0.3 | off | The same service as its engine for `general` |
| yahoo news | answers | 10 | 7 | 0.7 | on | Good for a name, weak for common words; low weight |
| wikinews | answers | 5 | 1 | 0.3 | on | News that volunteers write |
| naver news | answers | 10 | 5 | 1.5 | `--region` kr | Korean news |
| searchzee news | error: parsing error | 0 | 0 | 0.2 | off | The service does not run (an error at each request) |
| startpagina news | error: parsing error | 0 | 0 | 2.1 | off | The same service as its engine for `general` |
| swisscows news | refuses: access denied | 0 | 0 | 0.2 | off | The same service as its engine for `general` |
| xprivo news | answers | 12 | 9 | 2.3 | off | It uses the service of `xprivo`, which refuses after a few searches |
| brave.news | answers | 31 | 31 | 0.5 | on | A large index of news |
| sina | answers | 6 | 6 | 1.8 | `--region` cn, hk, tw | Chinese news |

### music

| Engine | Answer | Results | With the title | Seconds | Decision | Reason |
| --- | --- | --- | --- | --- | --- | --- |
| bandcamp | answers | 0 | 0 | 0.1 | on | A music site; its refusal looks like an empty answer |
| deezer | answers | 0 | 0 | 0.3 | off | A decision of the maintainer |
| findfiles music | refuses: access denied | 0 | 0 | 0.1 | on | It refused only this address |
| genius | refuses: access denied | 0 | 0 | 0.1 | on | It refused only this address |
| mixcloud | answers | 10 | 10 | 0.3 | on | A music site with radio shows and tapes of listeners |
| radio browser | answers | 0 | 0 | 0.3 | off | Radio stations; it looks up a host name around the proxy of a region |
| soundcloud | answers | 10 | 10 | 1.0 | on | A music site with radio shows and tapes of listeners |
| yandex music | error: parsing error | 0 | 0 | 0.4 | `--region` ru | A Russian music site; this address got a page with no result |
| wikicommons.audio | answers | 10 | 2 | 0.6 | on | Free media with their source |

### movies

| Engine | Answer | Results | With the title | Seconds | Decision | Reason |
| --- | --- | --- | --- | --- | --- | --- |
| imdb | answers | 7 | 7 | 0.3 | off | No category of `lmt search` has it: proposed for a category `films` |
| rottentomatoes | answers | 20 | 20 | 0.5 | off | No category of `lmt search` has it: proposed for a category `films` |
| tmdb | error: unexpected crash | 0 | 0 | 0.3 | off | No category of `lmt search` has it: proposed for a category `films`, but its engine has an error |
| moviepilot | answers | 5 | 5 | 0.3 | off | No category of `lmt search` has it: proposed for a category `films` |
| senscritique | answers | 16 | 16 | 0.4 | off | No category of `lmt search` has it: proposed for a category `films` |

### shopping

| Engine | Answer | Results | With the title | Seconds | Decision | Reason |
| --- | --- | --- | --- | --- | --- | --- |
| ebay | refuses: access denied | 0 | 0 | 0.2 | off | No category of `lmt search` has it: proposed for a category `shops` |
| geizhals | answers | 0 | 0 | 0.4 | off | Prices of new products only |

### social media

| Engine | Answer | Results | With the title | Seconds | Decision | Reason |
| --- | --- | --- | --- | --- | --- | --- |
| 9gag | answers | 10 | 0 | 0.6 | off | No category of `lmt search` has it: proposed for a category `social` |
| lemmy communities | answers | 6 | 6 | 0.3 | off | No category of `lmt search` has it: proposed for a category `social` |
| lemmy users | answers | 7 | 7 | 0.0 | off | No category of `lmt search` has it: proposed for a category `social` |
| lemmy posts | answers | 10 | 1 | 3.4 | off | No category of `lmt search` has it: proposed for a category `social` |
| lemmy comments | answers | 10 | 3 | 1.3 | off | No category of `lmt search` has it: proposed for a category `social` |
| mastodon users | answers | 40 | 32 | 1.2 | off | No category of `lmt search` has it: proposed for a category `social` |
| mastodon hashtags | answers | 1 | 1 | 1.2 | off | No category of `lmt search` has it: proposed for a category `social` |
| tootfinder | refuses: access denied | 0 | 0 | 0.4 | off | No category of `lmt search` has it: proposed for a category `social` |

### other

| Engine | Answer | Results | With the title | Seconds | Decision | Reason |
| --- | --- | --- | --- | --- | --- | --- |
| fyyd | answers | 10 | 10 | 0.4 | off | No category of `lmt search` has it: proposed for a category `podcasts` |
| goodreads | answers | 0 | 0 | 0.1 | off | No category of `lmt search` has it: proposed for `openlibrary`, but it refuses with a page that looks empty |
| podchaser | answers | 25 | 25 | 0.7 | off | No category of `lmt search` has it: proposed for a category `podcasts` |
| steam | answers | 8 | 8 | 0.3 | off | No category of `lmt search` has it: proposed for a category `games` |

## Why an engine gave an empty answer

One look at the page behind each empty answer showed three causes:

- The page is a refusal, and SearXNG reads it as an empty answer: `bandcamp` (a client challenge), `btdigg` (a captcha) and `goodreads` ("verify that you're not a robot").
  Thus the text of `lmt search` names each engine that answered with no result.
- The site has a new form that the engine does not read: `niconico`, `naver videos`, `sogou images` and `solidtorrents` (the site moved to `bitsearch.eu`, which gives 40 results for `Doraemon` in the new form).
- `ina` asks for the second page of the site, and only the first page has the form that it reads.
  The settings have an engine for the first page, which gives good results for `Les Shadoks`.

`brave` answered with 26 results in the survey.
Each address was a redirect of Brave with no host (`/go/v1/...`), so the command leaves the result out.
`brave.videos`, `brave.images` and `brave.news` give good addresses.

## The other settings

| Setting | Decision | Reason |
| --- | --- | --- |
| `request_timeout` and `max_request_timeout` | 8 s for all engines, in place of 3 s | SearXNG gives the longest limit of the asked engines to all of them, so one engine with 20 s would let each search wait 20 s. Good engines needed 0.3 to 6.5 s |
| Suspension after a refusal | No change | A refusal stays a refusal |
| Plugins | None | `tracker_url_remover` changes `index.php?/topic/1234-old-show/&page=2` into `index.php?page=2`, and it changes characters in old encodings. The others give answers that `lmt search` does not show |
| Built-in answers | They have no setting. The command stops with an error | `sum 41` gives a sum, and SearXNG then asks no engine |
| Autocomplete | No change | Only the web page of SearXNG uses it |
| Pages | No limit in SearXNG | Some engines have their own last page, and the command names them |
| `weight` | 2 for `google cse`, `yahoo` and `yandex`; 0.2 for `wiby`, `neocities`, `fynd`, `encyclosearch`, `bilibili` and `yahoo news` | With no weight, the first result of each index has the same score |

## The time and the results of one search

Each search ran one time with the old settings and one time with the new ones, on the same day.
"Pages" counts the results after the command joins the same pages.

| Category | Query | Seconds before | Seconds after | Engines that answered before | after | Pages before | after |
| --- | --- | --- | --- | --- | --- | --- | --- |
| general | `Cry Baby Lane Nickelodeon` | 1.1 | 1.0 | 2 | 13 | 22 | 113 |
| general | `Clockman Dressy Sally animation` | 0.8 | 2.1 | 2 | 13 | 23 | 62 |
| general | `Doctor Who missing episodes` | 0.8 | 3.9 | 2 | 13 | 23 | 208 |
| videos | `Max Headroom broadcast signal intrusion` | 1.0 | 1.5 | 6 | 9 | 111 | 137 |
| files | `Doraemon 1979` | 0.7 | 0.5 | 3 | 6 | 23 | 98 |
| images | `Clockman animation` | 1.4 | 2.5 | 5 | 10 | 92 | 138 |
| news | `lost film found` | 0.7 | 0.7 | 3 | 3 | 33 | 37 |
| music | `Panchiko Deathmetal` | 0.9 | 0.9 | 5 | 5 | 27 | 27 |

An agent waits about 1 s for a search with the old settings, and 1 to 6 s with the new ones.
With a refusal, an engine answers in less than 1 s, so refusals do not make a search slow.
The searches ran before the list of engines was final, and again with the final list; the table has the final list.
In the first of the two runs, the third query took 5.5 s.

## Queries for a next look

- `authentic` (personal sites) gave the status 503 two times, and `kukei` (the small web) gave no answer in 20 s.
  A later survey can show that they run again.
- `tineye` searches with the address of an image, and needs no key.
  SearXNG asks it only when the query is an address with `http://` or `https://`, so the word queries of this survey did not go to it.
