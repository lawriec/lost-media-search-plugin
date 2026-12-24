# 2026-12-24: test of the addresses with a browser

The test of the lines of the skill that send an agent to a browser, for PRD 0004 and issue #198.
The build session of the package S3 did the test and wrote this record.
The text files and the screenshots of the pages were in a temporary folder, and they are not in the repo.
[PRD 0004](../prd.md) holds the decisions that are in force.

## The answer in short

- The test opened 333 addresses of 272 hosts, and each one is a row below.
- 112 pages work: they show the content that the line of the skill promises.
- 81 pages open, but their search is a form or their front page only.
  `lmt browser` cannot type, so the test did not see results there.
- 33 pages work in part: they give no results, an empty page or a list that ignores the words of the address.
- 107 pages do not work: a check for a person, a sign-in wall, a refusal or no answer.
- The command did not know 21 of these check pages, and gave `check_seen: false` for them.
  The table below has their forms, and `services/web_page.py` knows each of them now.
- The forum of the Lost Media Wiki gave the browser nothing, Reddit gave a captcha, and the wiki on Fandom works.

## The conditions

- All tests came from one home address in Europe, with no VPN, on 2026-12-24.
  A page can give another answer to another address, most of all to one with a different country.
- The tool was `lmt browser` 3.1.0, with Chromium 161 in a visible window, the true client name and a new empty profile for each page.
- The wait was 12 s after the document, and 20 to 60 s for eight pages.
- The pages opened one after the other, with at most 3 requests to one host.
- The test did not try to pass a check, a captcha or a sign-in wall, and it did not click.
- An agent read the text and looked at the screenshot of each page.
  So the result does not depend on `check_seen`.

## The words of the results

| Result | What it means |
| --- | --- |
| Works | The page shows its content or the results of the search |
| Opens | The page opens, and its search is a form with no address, or only the front page was tested |
| Partly | The page opens, but the content that the line needs does not show |
| Does not work | A check for a person, a sign-in wall, a refusal, no answer, or a page that needs a click first |

## The three community sites

### The forum of the Lost Media Wiki

- `https://forums.lostmediawiki.com/thread/9440?page=1` and `https://forums.lostmediawiki.com/board/2/lost-media` gave no document in 30 s.
- The command stopped with `page_failed` and the text "Timeout 30000ms exceeded".
- There was no status, no title, no text and no screenshot, so the browser did not even see a check page.

### Fandom

- `https://lostmediaarchive.fandom.com/wiki/Lost_Media_Archive` gave status 200, the title "Lost Media Archive | Fandom", 4,955 characters and 100 links.
  The text has the news of the wiki and the full front page.
- `https://lostmediaarchive.fandom.com/f` gave status 200, the title "Discuss Everything About Lost Media Archive | Fandom", 10,258 characters and 156 links.
  The text has the newest posts of the discussions, with the name of each author and the time.
- A cookie window covers a part of the screenshot, but the text file has the page.
- There was no check for a person.

### Reddit

- `https://www.reddit.com/r/LostwaveItalia/` gave status 200 and the title "Reddit - Prove your humanity".
- The page has 240 characters, and its text starts with "Prove your humanity".
  Then it asks the visitor to complete a challenge, to show that the visitor is "a real person".
- The screenshot shows the box "I'm not a robot" of reCAPTCHA.
- `check_seen` was false in the test, and the command now stops with `page_refused` for this page.

## The check pages that the command did not know

| Check | The sign | Seen at |
| --- | --- | --- |
| reCAPTCHA of Reddit | "Prove your humanity" | `reddit.com` |
| Fastly | "Client Challenge", with "Enter the characters seen in the image" | `last.fm`, `jstor.org` |
| Anubis | "Making sure you're not a bot!" | `web.archive.org.au` |
| MirrorWeb, with Turnstile | "Verifying your browser" | `webarchive.nrscotland.gov.uk` |
| Access to Memory | "Verifying your browser", then "Automated or headless browser detected" | `archivescanada.accesstomemory.ca` |
| A library page with Turnstile | "Verifying connection" | `americanarchive.org`, `dpul.princeton.edu` |
| Own page with Turnstile | "Please Verify to Continue" | `etreedb.org` |
| Own page with Turnstile | "help us protect the collection from automated traffic" | `bmac.libs.uga.edu` |
| The national library of Iceland, with Turnstile | "Öryggisathugun" | `vefsafn.is`, `timarit.is` |
| Baidu | "百度安全验证", with a slider | `tieba.baidu.com` |
| CDandLP | "Please enter the 4 digits displayed in the image" | `cdandlp.com` |
| DataDome | A frame of `geo.captcha-delivery.com`, and no text | `ha.com`, `sagaftra.org`, `leboncoin.fr` |
| DataDome, a block with no check | The same frame, with "You have been blocked" | `allegro.pl` |
| Imperva, with hCaptcha | A frame with `_Incapsula_Resource`, and no text | `irishnewsarchive.com` |

The block page of Cloudflare, "Sorry, you have been blocked", has no check that a person can pass.
The command gives it as a normal page, like each other refusal of a site.

## What was not tested

- A second address of a site with the same answer: `r/polish_lostwave` on Reddit, `https://sat7plus.org/fa/series`, and `https://gpa.eastview.com/crl/mena/`.
- The results of each search with the result "Opens".
- The posts of a cafe of Naver or Daum: the test opened only the search pages.
- One page of a paper in the Google News Archive: the test opened the list of its issues.
- The search of Ngā Taonga: the test opened one item.
- The page of a torrent index that refuses `lmt`, because the skill names no fixed address for it.
- The archive of *Cumhuriyet*: the skill already sends it to the user.
- The new address for *El Caribe*, which came from a web search after the test.
- The lines that name another route and no browser, or that say that a browser is refused: eBay, IMDb, Rate Your Music, WorldCat, Filmot, AudioTag, Tumblr, Google Books, BMI, J-WID and Findmypast.
- The pages that only the user opens, such as Save Page Now, the check of Content Credentials, and the loan of a book at the Internet Archive.
- The actor locator of SAG-AFTRA: the site gives a check for a person on its front page, and the skill has no address for the locator.

## A limit of the command

`https://www.svenskfilmdatabas.se/` gave `page_failed` with the text "Map is not a constructor".
The page puts its own object in the place of `Map`, and Playwright needs this object to read a page.
A page on the own computer with `var Map={}` gave the same error, also with a reader that did not use `Map`.

## The addresses

The rows are in the order of the files of the skill.

### `media/commercials-and-bumpers.md`

| Address | Result | What the browser showed | Date |
| --- | --- | --- | --- |
| `https://www.bpvideolibrary.com/` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |
| `https://archives.lib.duke.edu/?q=mobius+awards` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |
| `https://www.retrojunk.com/commercials` | Works | The content of the page | 2026-12-24 |
| `https://archives.lib.duke.edu/catalog?q=mobius+awards` | Works | The content of the page | 2026-12-24 |

### `media/film-and-tv.md`

| Address | Result | What the browser showed | Date |
| --- | --- | --- | --- |
| `https://www.sitcomsonline.com/boards/` | Does not work | Check for a person: Cloudflare | 2026-12-24 |
| `https://www.historicfilms.com/search/?q=kinescope` | Works | The content of the page | 2026-12-24 |
| `https://www.libs.uga.edu/bmac` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |
| `https://www.wgfoundation.org/library` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |
| `https://search.library.ucla.edu/discovery/search?vid=01UCS_LAL:UCLA&mode=advanced` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |
| `https://tvnews.vanderbilt.edu/` | Partly | An empty page | 2026-12-24 |
| `https://findingaids.loc.gov/repositories/5/resources/337` | Does not work | Check for a person: Cloudflare | 2026-12-24 |
| `https://ctva.biz/index.htm` | Works | The content of the page | 2026-12-24 |
| `https://bmac.libs.uga.edu/index.php/Search/advanced/objects` | Does not work | Check for a person: "Verify to continue", Turnstile. `check_seen` was false | 2026-12-24 |
| `https://bmac.libs.uga.edu/index.php/MultiSearch/Index?search=kukla` | Does not work | Check for a person: "Verify to continue", Turnstile. `check_seen` was false | 2026-12-24 |
| `https://librarycatalog.wgfoundation.org/Presto/home/home.aspx` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |
| `https://search.library.ucla.edu/discovery/search?query=any,contains,kinescope&tab=LibraryCatalog&search_scope=MyInstitution&vid=01UCS_LAL:UCLA` | Works | The content of the page | 2026-12-24 |
| `https://tvnews.vanderbilt.edu/search?query=challenger` | Partly | An empty page: the tester guessed this address | 2026-12-24 |
| `https://tvnews.vanderbilt.edu/` | Partly | An empty page after 45 s | 2026-12-24 |

### `media/games-and-web.md`

| Address | Result | What the browser showed | Date |
| --- | --- | --- | --- |
| `https://www.classification.gov.au/` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |
| `https://www.mobygames.com/search/?q=rayman` | Does not work | Check for a person: Cloudflare | 2026-12-24 |
| `https://archive.gamehistory.org/search?q=earthbound` | Partly | The page gives a count of 8 and general folders, and it drops the words of the address | 2026-12-24 |
| `https://www.unseen64.net/?s=rayman` | Works | The content of the page | 2026-12-24 |
| `https://tcrf.net/Rayman_(PlayStation)` | Does not work | Check for a person: Cloudflare | 2026-12-24 |
| `https://phoneky.com/games/?id=j1j1000` | Does not work | Refused: HTTP 403 | 2026-12-24 |
| `https://flashpointarchive.org/datahub/Main_Page` | Does not work | Check for a person: Cloudflare | 2026-12-24 |
| `https://www.newgrounds.com/search/summary?terms=badger` | Works | The content of the page | 2026-12-24 |
| `https://demozoo.org/search/?q=second+reality` | Does not work | Check for a person: Cloudflare | 2026-12-24 |
| `https://boardgamegeek.com/geeksearch.php?action=search&objecttype=boardgame&q=atmosfear` | Works | The content of the page | 2026-12-24 |
| `https://www.classification.gov.au/search/title?search=rayman` | Works | The content of the page | 2026-12-24 |

### `media/music-and-audio.md`

| Address | Result | What the browser showed | Date |
| --- | --- | --- | --- |
| `https://www.last.fm/user/RJ/library` | Does not work | Captcha: "Client Challenge". `check_seen` was false | 2026-12-24 |
| `https://www.apmmusic.com/search/retro` | Partly | The address `/search/<words>` goes to the front page | 2026-12-24 |
| `https://www.extrememusic.com/search?query=retro` | Works | The content of the page | 2026-12-24 |
| `https://www.universalproductionmusic.com/` | Opens | The front page opens | 2026-12-24 |
| `https://gnudb.org/` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |
| `https://www.socan.com/repertoire-search/` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |
| `https://servizionline.siae.it/it/archivioOpere` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |
| `https://www.apraamcos.com.au/works-search` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |
| `https://portal.gema.de/app/repertoiresuche/werksuche` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |
| `https://portal.themlc.com/search` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |
| `https://iswcnet.cisac.org/` | Does not work | The page of the terms has a reCAPTCHA box before the search | 2026-12-24 |
| `https://www.ascap.com/repertory` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |
| `https://repertoire.sacem.fr/` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |
| `http://lostmyspace.com/` | Partly | "Loading data" after 12 s | 2026-12-24 |
| `https://www.discogs.com/release/stats/249504` | Works | The content of the page | 2026-12-24 |
| `https://www.discogs.com/release/249504` | Works | The content of the page | 2026-12-24 |
| `https://www.whosampled.com/search/?q=amen+brother` | Works | The content of the page | 2026-12-24 |
| `https://beatsaver.com/?q=nyan` | Works | The content of the page | 2026-12-24 |
| `https://www.thepiratearchive.net/` | Does not work | Check for a person: Cloudflare | 2026-12-24 |
| `https://etreedb.org/` | Does not work | Check for a person: "Please Verify to Continue", Turnstile. `check_seen` was false | 2026-12-24 |
| `https://www.setlist.fm/search?query=nirvana` | Works | The content of the page | 2026-12-24 |
| `https://www.loc.gov/collections/national-jukebox/` | Does not work | Check for a person: Cloudflare | 2026-12-24 |
| `https://sound-effects.bbcrewind.co.uk/search?q=door` | Works | The content of the page | 2026-12-24 |
| `https://www.apmmusic.com/search?query=retro` | Partly | The search page opens, but it drops the words of the address | 2026-12-24 |
| `https://www.universalproductionmusic.com/en-gb/search?q=retro` | Partly | The results page opens, but it drops the words of the address | 2026-12-24 |
| `https://gnudb.org/search/nirvana` | Partly | HTTP 404: the tester guessed this address, and the skill does not give it | 2026-12-24 |
| `http://lostmyspace.com/` | Opens | The page shows after 60 s. Its search is a form, which the command cannot fill | 2026-12-24 |

### `media/print.md`

| Address | Result | What the browser showed | Date |
| --- | --- | --- | --- |
| `https://ufdc.ufl.edu/collections/juv` | Works | The content of the page | 2026-12-24 |
| `https://www.comics.org/searchNew/?q=beano` | Does not work | Check for a person: Cloudflare | 2026-12-24 |
| `https://inducks.org/` | Opens | The front page opens | 2026-12-24 |
| `https://www.jstor.org/site/reveal-digital/independent-voices/` | Does not work | Captcha: "Client Challenge". `check_seen` was false | 2026-12-24 |
| `https://christmas.musetechnical.com/` | Works | The content of the page | 2026-12-24 |
| `https://www.tcdb.com/` | Does not work | Check for a person: Cloudflare | 2026-12-24 |
| `https://rpggeek.com/geeksearch.php?action=search&objecttype=rpgitem&q=paranoia` | Does not work | Check for a person: Cloudflare | 2026-12-24 |
| `https://inducks.org/story.php?c=D+2026-023` | Works | The content of the page | 2026-12-24 |

### `media/small-media.md`

| Address | Result | What the browser showed | Date |
| --- | --- | --- | --- |
| `https://collections.nlm.nih.gov/?q=animated+film` | Works | The content of the page | 2026-12-24 |
| `https://www.nypl.org/` | Opens | The front page opens | 2026-12-24 |
| `https://www.oscars.org/film-archive/collections/showscan-collection` | Works | The content of the page | 2026-12-24 |
| `https://www.nypl.org/search/theatre%20on%20film%20and%20tape` | Works | The content of the page | 2026-12-24 |

### `regions/canada-australia-new-zealand.md`

| Address | Result | What the browser showed | Date |
| --- | --- | --- | --- |
| `https://recherche-collection-search.bac-lac.gc.ca/eng/Home/Index` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |
| `https://archivescanada.accesstomemory.ca/informationobject/browse?topLod=0&query=television` | Does not work | "Verifying your browser...", then "Automated or headless browser detected". `check_seen` was false | 2026-12-24 |
| `https://www.nfb.ca/search/?q=animation` | Works | The content of the page | 2026-12-24 |
| `https://searcharchives.vancouver.ca/informationobject/browse?topLod=0&query=television` | Works | The content of the page | 2026-12-24 |
| `https://numerique.banq.qc.ca/patrimoine/details/52327/2187684` | Works | The content of the page | 2026-12-24 |
| `https://broadcasting-history.apps01.yorku.ca/` | Does not work | The address goes to "Service Temporarily Unavailable" | 2026-12-24 |
| `https://www.collection.nfsa.gov.au/` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |
| `https://recordsearch.naa.gov.au/` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |
| `https://trove.nla.gov.au/search?keyword=claymation` | Works | The content of the page | 2026-12-24 |
| `https://www.ngataonga.org.nz/search-use-collection/search/F52438/` | Works | The content of the page | 2026-12-24 |
| `https://paperspast.natlib.govt.nz/newspapers/press/1983/06/01` | Works | The content of the page | 2026-12-24 |
| `https://americanarchive.org/special_collections/kvzk-collection` | Does not work | Check for a person: "Verifying connection", Turnstile. `check_seen` was false | 2026-12-24 |
| `https://www.trademe.co.nz/a/search?search_string=vhs` | Works | The content of the page | 2026-12-24 |
| `https://www.gumtree.com.au/s-vhs/k0` | Does not work | Refused: HTTP 403 | 2026-12-24 |
| `https://recherche-collection-search.bac-lac.gc.ca/eng/Home/Result?q=television&DataSource=Archives` | Does not work | Check for a person: Cloudflare, before the results | 2026-12-24 |
| `https://pro.nfsa.gov.au/collection_search/new` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |

### `regions/china-and-korea.md`

| Address | Result | What the browser showed | Date |
| --- | --- | --- | --- |
| `https://movie.douban.com/subject/1292052/` | Works | The content of the page | 2026-12-24 |
| `https://www.cnbksy.com/` | Does not work | Refused: HTTP 412, with an empty page | 2026-12-24 |
| `https://tieba.baidu.com/f?kw=动画` | Does not work | Captcha: "百度安全验证", a slider. `check_seen` was false | 2026-12-24 |
| `https://weibo.com/u/2803301701` | Partly | The profile shows, but the posts ask for a sign-in | 2026-12-24 |
| `https://sls.hkpl.gov.hk/digital-collection/tc/collection_old-hk-newspapers.html` | Opens | The front page opens | 2026-12-24 |
| `https://collections-search.tfai.org.tw/guide` | Opens | The front page opens | 2026-12-24 |
| `https://tcmb.culture.tw/zh-tw/datasearch?keyword=電視` | Works | The content of the page | 2026-12-24 |
| `https://search.kongfz.com/product/?keyword=录像带` | Does not work | Sign-in wall in place of the results | 2026-12-24 |
| `https://www.goofish.com/search?q=录像带` | Does not work | Sign-in wall in place of the results | 2026-12-24 |
| `https://search.daum.net/search?w=cafe&q=옛날 만화 비디오` | Works | The content of the page | 2026-12-24 |
| `https://newslibrary.naver.com/viewer/index.naver?publishDate=1985-05-04&officeId=00032&pageNo=1` | Works | The scan of the page shows. It is a picture, so the text file has only the menus | 2026-12-24 |
| `https://nl.go.kr/newspaper/keyword_search.do?search_keyword=라디오` | Works | The content of the page | 2026-12-24 |
| `https://www.kmdb.or.kr/db/search/movieSearch?query=태권브이` | Partly | No results for the word 태권브이 | 2026-12-24 |
| `http://www.maniadb.com/` | Opens | The front page opens | 2026-12-24 |
| `https://www.gmarket.co.kr/n/search?keyword=vhs` | Does not work | Check for a person: Cloudflare | 2026-12-24 |
| `https://web.joongna.com/` | Opens | The front page opens | 2026-12-24 |
| `https://weibo.com/2803301701/top` | Partly | The profile shows, but the posts ask for a sign-in | 2026-12-24 |
| `https://sls.hkpl.gov.hk/digital-collection/tc/advancedsearch.html` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |
| `https://collections-search.tfai.org.tw/collection?keyWord=電視&page=1` | Partly | An empty page after 12 s | 2026-12-24 |
| `https://search.daum.net/search?w=fusion&col=cafe&q=옛날 만화 비디오` | Works | Only posts of the cafes show | 2026-12-24 |
| `https://www.kmdb.or.kr/db/search/movieSearch?query=서울의 봄` | Partly | No results for the title of a known film | 2026-12-24 |
| `https://www.maniadb.com/search/?q=사랑해요` | Works | The content of the page | 2026-12-24 |
| `https://web.joongna.com/search/비디오테이프` | Works | The content of the page | 2026-12-24 |
| `https://collections-search.tfai.org.tw/collection?keyWord=電影&page=1` | Partly | An empty page after 45 s | 2026-12-24 |

### `regions/dubbing.md`

| Address | Result | What the browser showed | Date |
| --- | --- | --- | --- |
| `https://www.tapatalk.com/groups/altriforum/doppiaggio-f21/` | Works | The content of the page | 2026-12-24 |

### `regions/europe.md`

| Address | Result | What the browser showed | Date |
| --- | --- | --- | --- |
| `https://www.europeanfilmgateway.eu/` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |
| `https://euscreen.eu/collections/` | Works | The content of the page | 2026-12-24 |
| `https://www.raiplay.it/` | Opens | The front page opens | 2026-12-24 |
| `https://www.lrt.lt/mediateka` | Works | The content of the page | 2026-12-24 |
| `https://www.stvr.sk/televizia/archiv` | Works | The content of the page | 2026-12-24 |
| `https://www.rtve.es/play/archivo/` | Works | The content of the page | 2026-12-24 |
| `https://hoerspiele.dra.de/` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |
| `https://www.deutsche-digitale-bibliothek.de/searchresults?query=Fernsehen` | Works | The content of the page | 2026-12-24 |
| `https://www.deutsche-digitale-bibliothek.de/search/newspaper?query=Rundfunk` | Partly | HTTP 404: the tester guessed this address, and the skill does not give it | 2026-12-24 |
| `https://memobase.ch/` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |
| `https://www.letempsarchives.ch/recherche?q=t%C3%A9l%C3%A9vision` | Works | The content of the page | 2026-12-24 |
| `https://www.letempsarchives.ch/page/JDG_1978_07_22/12` | Works | The content of the page | 2026-12-24 |
| `https://www.delpher.nl/nl/kranten/results?query=televisie` | Works | The content of the page | 2026-12-24 |
| `https://www.beeldengeluid.nl/` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |
| `https://hetarchief.be/zoeken?zoekterm=televisie` | Works | The content of the page | 2026-12-24 |
| `https://eluxemburgensia.lu/search?query=television` | Works | The content of the page | 2026-12-24 |
| `https://www.kb.dk/find-materiale/dr-arkivet/find?q=bamse` | Works | A notice says that the access changes on 2027-01-01 | 2026-12-24 |
| `https://www2.statsbiblioteket.dk/mediestream/` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |
| `https://www.dr.dk/alletidersprogramoversigter/` | Works | The content of the page | 2026-12-24 |
| `https://rtva.kavi.fi/` | Does not work | No connection: ERR_ADDRESS_UNREACHABLE | 2026-12-24 |
| `https://sede.mcu.gob.es/CatalogoICAA/` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |
| `https://casacomum.org/diario_de_lisboa/dia?ano=1975&mes=03` | Works | The content of the page | 2026-12-24 |
| `https://polona.pl/` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |
| `https://digitalna.nsk.hr/` | Does not work | Check for a person: Cloudflare | 2026-12-24 |
| `https://www.filmovyprehled.cz/` | Does not work | Check for a person: Cloudflare | 2026-12-24 |
| `https://www.fdb.cz/` | Does not work | Check for a person: Cloudflare | 2026-12-24 |
| `https://www.dabingforum.cz/` | Does not work | Check for a person: Cloudflare | 2026-12-24 |
| `https://dea.digar.ee/` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |
| `https://arhiiv.err.ee/` | Opens | The front page opens | 2026-12-24 |
| `https://www.wunschliste.de/` | Does not work | Check for a person: Amazon | 2026-12-24 |
| `https://efimeris.nlg.gr/` | Does not work | No connection: ERR_CONNECTION_REFUSED | 2026-12-24 |
| `https://adt.arcanum.com/` | Opens | The front page opens | 2026-12-24 |
| `https://timarit.is/` | Does not work | Check for a person: own page "Öryggisathugun / Security check" with Turnstile. `check_seen` was false | 2026-12-24 |
| `https://hemerotecadigital.cm-lisboa.pt/` | Does not work | Check for a person: Cloudflare | 2026-12-24 |
| `https://www.cinemagia.ro/` | Does not work | Check for a person: Cloudflare | 2026-12-24 |
| `https://hemerotecadigital.bne.es/` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |
| `https://prensahistorica.mcu.es/` | Does not work | Refused: HTTP 429 at the first request | 2026-12-24 |
| `https://www.svenskfilmdatabas.se/` | Does not work | The command stopped: the page replaces `Map`, which Playwright needs | 2026-12-24 |
| `https://www.filmarkivet.se/` | Does not work | No answer in 30 s | 2026-12-24 |
| `https://www.e-newspaperarchives.ch/` | Does not work | Check for a person: Cloudflare | 2026-12-24 |
| `https://www.leboncoin.fr/recherche?text=vhs` | Does not work | Check for a person: DataDome, in a frame, with no text. `check_seen` was false | 2026-12-24 |
| `https://www.osta.ee/` | Opens | The front page opens | 2026-12-24 |
| `https://www.vatera.hu/` | Opens | The front page opens | 2026-12-24 |
| `https://www.subito.it/annunci-italia/vendita/usato/?q=vhs` | Works | The content of the page | 2026-12-24 |
| `https://allegro.pl/listing?string=vhs` | Does not work | Block page of DataDome, "You have been blocked", in a frame. `check_seen` was false | 2026-12-24 |
| `https://www.kupujemprodajem.com/` | Opens | The front page opens | 2026-12-24 |
| `https://es.wallapop.com/search?keywords=vhs` | Works | The content of the page | 2026-12-24 |
| `https://www.ricardo.ch/de/s/vhs/` | Works | The content of the page | 2026-12-24 |
| `https://www.europeanfilmgateway.eu/search-efg/television` | Does not work | Refused: HTTP 403, "Forbidden" | 2026-12-24 |
| `https://hoerspiele.dra.de/suche` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |
| `https://www.deutsche-digitale-bibliothek.de/newspaper` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |
| `https://memobase.ch/de/search?term=fernsehen` | Works | The content of the page | 2026-12-24 |
| `https://schatkamer.beeldengeluid.nl/zoeken?q=sesamstraat` | Works | The content of the page | 2026-12-24 |
| `https://www2.statsbiblioteket.dk/mediestream/tv/search/bamse` | Works | The content of the page | 2026-12-24 |
| `https://polona.pl/search/?query=telewizja` | Partly | The address goes to the front page: the tester guessed it | 2026-12-24 |
| `https://dea.digar.ee/?a=q&txq=televisioon` | Partly | The page opens with no results: this address has too few parameters | 2026-12-24 |
| `https://adt.arcanum.com/en/search/results/?query=televizio` | Works | The content of the page | 2026-12-24 |
| `https://www.osta.ee/?fuseaction=search.search&q[q]=vhs` | Works | The content of the page | 2026-12-24 |
| `https://www.vatera.hu/listings/index.php?q=vhs` | Works | The content of the page | 2026-12-24 |
| `https://www.kupujemprodajem.com/pretraga?keywords=vhs` | Does not work | Sign-in wall before the results | 2026-12-24 |
| `https://dea.digar.ee/?a=q&txq=televisioon&r=1&results=1` | Works | The content of the page | 2026-12-24 |

### `regions/japan.md`

| Address | Result | What the browser showed | Date |
| --- | --- | --- | --- |
| `https://www.nicolog.jp/watch/sm9` | Does not work | Check for a person: Cloudflare | 2026-12-24 |
| `https://aucfan.com/search1/q-VHS/s-ya` | Does not work | HTTP 503: a notice of emergency maintenance | 2026-12-24 |
| `https://aucfree.com/` | Does not work | Refused: HTTP 403 | 2026-12-24 |
| `https://jp.mercari.com/search?keyword=VHS&status=sold_out` | Works | The content of the page | 2026-12-24 |
| `https://www.suruga-ya.jp/search?category=&search_word=VHS` | Does not work | Block page of Cloudflare: "Sorry, you have been blocked" (HTTP 403) | 2026-12-24 |
| `https://www.nhk.or.jp/archives/chronicle/search/?keyword=ひょっこりひょうたん島` | Works | The content of the page | 2026-12-24 |
| `https://www.nhk.or.jp/archives/chronicle/timetable/?date=1970-01-01&channel=0` | Works | The content of the page | 2026-12-24 |
| `https://www.tvdrama-db.com/` | Does not work | Refused: HTTP 403 | 2026-12-24 |
| `https://dl.ndl.go.jp/search/searchResult?keyword=テレビ` | Partly | The frame of the page shows, with no results after 12 s | 2026-12-24 |
| `https://members.bpcj.or.jp/iframe/program/search?word=ドラマ` | Works | The content of the page | 2026-12-24 |
| `https://www.nhk.or.jp/archives/hakkutsu/news/` | Works | The content of the page | 2026-12-24 |
| `https://dl.ndl.go.jp/search/searchResult?keyword=ウルトラマン` | Partly | The frame of the page shows, with no results after 45 s | 2026-12-24 |

### `regions/latin-america.md`

| Address | Result | What the browser showed | Date |
| --- | --- | --- | --- |
| `https://www.forumchaves.com.br/` | Does not work | Check for a person: Cloudflare | 2026-12-24 |
| `https://oglobo.globo.com/acervo/` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |
| `https://www.tv-pesquisa.com.puc-rio.br/listatemas.asp` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |
| `https://www.tapatalk.com/groups/recordaresvivir/` | Works | The content of the page | 2026-12-24 |
| `https://www.memoriachilena.gob.cl/` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |
| `https://catalogo.senalmemoria.co/` | Does not work | No answer in 30 s | 2026-12-24 |
| `https://teledossie.com.br/` | Does not work | Check for a person: Cloudflare | 2026-12-24 |
| `https://cinetecavirtual.uchile.cl/` | Does not work | No answer in 30 s | 2026-12-24 |
| `https://bibliotecanacional.gov.co/` | Does not work | Block page of Cloudflare: "Sorry, you have been blocked" (HTTP 403) | 2026-12-24 |
| `https://www.sinabi.go.cr/` | Does not work | Check for a person: Cloudflare | 2026-12-24 |
| `https://www.archivodigital.go.cr/` | Does not work | Check for a person: Cloudflare | 2026-12-24 |
| `https://digitalcollections.crl.edu/search?ln=en&p=oclc:555851441` | Does not work | Check for a person: Amazon | 2026-12-24 |
| `https://ufdc.ufl.edu/AA00011611/00004` | Partly | The page opens, but it shows another paper: *Diario de Pernambuco*, Brazil, and not *El Caribe* | 2026-12-24 |
| `https://www.elsiglodetorreon.com.mx/` | Opens | The front page opens | 2026-12-24 |
| `https://bibliotecadigital.bnp.gob.pe/portal-bnp-web/#/` | Does not work | No answer in 30 s | 2026-12-24 |
| `https://hemeroteca.larepublica.pe/` | Does not work | Refused: HTTP 403 | 2026-12-24 |
| `https://dloc.com/` | Opens | The front page opens | 2026-12-24 |
| `https://cdf.montevideo.gub.uy/` | Does not work | Refused: HTTP 403, "Acceso Restringido", a limit by country | 2026-12-24 |
| `https://listado.mercadolibre.com.mx/vhs` | Does not work | Sign-in wall | 2026-12-24 |
| `https://lista.mercadolivre.com.br/vhs` | Does not work | Sign-in wall | 2026-12-24 |
| `https://www.olx.com.br/` | Opens | The front page opens | 2026-12-24 |
| `https://www.enjoei.com.br/` | Opens | The front page opens | 2026-12-24 |
| `https://www.yapo.cl/` | Does not work | Check for a person: Cloudflare | 2026-12-24 |
| `https://www.revolico.com/` | Opens | The front page opens | 2026-12-24 |

### `regions/middle-east-and-africa.md`

| Address | Result | What the browser showed | Date |
| --- | --- | --- | --- |
| `https://www.izlesene.com/` | Does not work | No answer in 30 s | 2026-12-24 |
| `https://sat7plus.org/ar/series` | Partly | The page asks for a choice with a click before it shows its content | 2026-12-24 |
| `https://www.aparat.com/search/کارتون` | Works | The content of the page | 2026-12-24 |
| `https://jfc.org.il/en/search/?search=television` | Works | The content of the page | 2026-12-24 |
| `https://catalogue.jfc.org.il/en/` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |
| `https://www.kan.org.il/` | Opens | The front page opens | 2026-12-24 |
| `https://www.tvsa.co.za/` | Opens | The front page opens | 2026-12-24 |
| `https://www.sahibinden.com/` | Does not work | Sign-in wall | 2026-12-24 |
| `https://www.nadirkitap.com/` | Does not work | Check for a person: Cloudflare | 2026-12-24 |
| `https://jiji.ng/` | Does not work | Check for a person: Cloudflare | 2026-12-24 |
| `https://www.aparat.com/v/toky24q` | Works | The content of the page | 2026-12-24 |

### `regions/russia-and-cis.md`

| Address | Result | What the browser showed | Date |
| --- | --- | --- | --- |
| `https://ok.ru/video` | Works | The content of the page | 2026-12-24 |
| `https://staroeradio.ru/` | Opens | The front page opens | 2026-12-24 |
| `https://tvp.netcollect.ru/prog_day.php?y=1985&m=12&d=15` | Works | The content of the page | 2026-12-24 |
| `https://ukrtvr.org/gk/1985` | Works | The content of the page | 2026-12-24 |
| `https://gtrf.ru/` | Opens | The front page opens | 2026-12-24 |
| `http://www.kfdz.kz/Kino` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |
| `https://www.prlib.ru/` | Opens | The front page opens | 2026-12-24 |
| `https://rutracker.org/forum/viewtopic.php?t=5779581` | Does not work | Check for a person: Cloudflare | 2026-12-24 |
| `https://www.avito.ru/all?q=vhs` | Works | The first status was an error (439 or 403), but the results show | 2026-12-24 |
| `https://meshok.net/` | Does not work | Check for a person: Cloudflare | 2026-12-24 |
| `https://auction.violity.com/search?query=vhs` | Does not work | Check for a person: Cloudflare | 2026-12-24 |
| `https://www.kufar.by/l?query=vhs` | Works | The first status was an error (439 or 403), but the results show | 2026-12-24 |
| `https://www.list.am/category?q=vhs` | Works | The content of the page | 2026-12-24 |

### `regions/south-and-southeast-asia.md`

| Address | Result | What the browser showed | Date |
| --- | --- | --- | --- |
| `https://www.wavespb.com/` | Partly | The page asks for a choice with a click before it shows its content | 2026-12-24 |
| `https://dpul.princeton.edu/pakistani-film/catalog?q=poster` | Does not work | Check for a person: "Verifying connection", Turnstile. `check_seen` was false | 2026-12-24 |
| `https://eresources.nlb.gov.sg/newspapers/search?q=cartoon&df=2003-01-01&dt=2004-12-31` | Works | The content of the page | 2026-12-24 |
| `https://www.iramanusantara.org/release?search=koes` | Partly | The page opens, but it drops the words of the address and shows the full list | 2026-12-24 |
| `https://www.kaskus.co.id/search?q=vhs` | Works | The content of the page | 2026-12-24 |
| `https://memory.bophana.com/archiveonline` | Works | The content of the page | 2026-12-24 |
| `https://bfa.gov.bd/` | Opens | The front page opens | 2026-12-24 |
| `https://khastara.perpusnas.go.id/` | Does not work | Block page of Cloudflare: "Sorry, you have been blocked" (HTTP 403) | 2026-12-24 |
| `https://www.arkib.gov.my/` | Does not work | No answer in 30 s | 2026-12-24 |
| `https://www.finas.gov.my/` | Opens | The front page opens | 2026-12-24 |
| `https://www.nas.gov.sg/archivesonline/` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |
| `https://www.jstor.org/site/saoa/` | Does not work | Captcha: "Client Challenge". `check_seen` was false | 2026-12-24 |
| `https://eap.bl.uk/` | Opens | The front page opens | 2026-12-24 |
| `https://www.carousell.sg/` | Does not work | Check for a person: Cloudflare | 2026-12-24 |
| `https://www.carousell.com.my/` | Does not work | Check for a person: Cloudflare | 2026-12-24 |
| `https://www.carousell.ph/` | Does not work | Check for a person: Cloudflare | 2026-12-24 |
| `https://www.olx.in/` | Does not work | Refused: HTTP 403 | 2026-12-24 |
| `https://www.tokopedia.com/search?q=vcd` | Works | The content of the page | 2026-12-24 |

### `regions/uk-and-ireland.md`

| Address | Result | What the browser showed | Date |
| --- | --- | --- | --- |
| `https://genome.ch.bbc.co.uk/schedules/service_bbc_one_london/1975-06-11` | Does not work | Check for a person: Amazon | 2026-12-24 |
| `https://collections-search.bfi.org.uk/web` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |
| `http://sami.bl.uk/` | Does not work | The first page asks for a click on "OK", because an empty profile has no cookie yet | 2026-12-24 |
| `https://www.macearchive.org/` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |
| `https://www.yfanefa.com/search/results?query=television` | Partly | The page opens, but it drops the words of the address and shows the full list | 2026-12-24 |
| `https://www.rte.ie/archives/search/?q=wanderly` | Works | The content of the page | 2026-12-24 |
| `https://www.irishnewsarchive.com/` | Does not work | Check for a person: Imperva with hCaptcha, in a frame, with no text. `check_seen` was false | 2026-12-24 |
| `https://www.adverts.ie/for-sale/q_vhs/` | Does not work | Check for a person: Cloudflare | 2026-12-24 |
| `https://www.donedeal.ie/all?words=vhs` | Works | The content of the page | 2026-12-24 |

### `sources/blind-spots.md`

| Address | Result | What the browser showed | Date |
| --- | --- | --- | --- |
| `https://www.reddit.com/r/LostwaveItalia/` | Does not work | Captcha: status 200, title "Reddit - Prove your humanity", 240 characters: "We're committed to safety and security. But not for bots. Complete the challenge below and let us know you're a real person.", with the box of reCAPTCHA. `check_seen` was false | 2026-12-24 |

### `sources/directories.md`

| Address | Result | What the browser showed | Date |
| --- | --- | --- | --- |
| `https://www.newsjunkie.net/memory-institutions` | Works | The content of the page | 2026-12-24 |
| `https://www.auction.co.kr/` | Opens | The front page opens | 2026-12-24 |
| `https://www.catawiki.com/` | Opens | The front page opens | 2026-12-24 |
| `https://www.cdandlp.com/` | Does not work | Captcha: "Please enter the 4 digits displayed in the image". `check_seen` was false | 2026-12-24 |
| `https://ekkiy.com/` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |
| `https://eworldsearch.com/` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |
| `https://www.barnebys.com/realized-prices/search?q=vhs` | Partly | Results show, but the page drops the words of the address | 2026-12-24 |
| `https://tgstat.com/` | Does not work | Check for a person: Cloudflare | 2026-12-24 |
| `https://anvaka.github.io/map-of-reddit/` | Works | The content of the page | 2026-12-24 |
| `https://www.auction.co.kr/n/search?keyword=vhs` | Works | The content of the page | 2026-12-24 |
| `https://www.catawiki.com/en/s?q=vhs` | Works | The content of the page | 2026-12-24 |
| `https://eworldsearch.com/?q=vhs+commercials&market=ALL` | Works | The content of the page | 2026-12-24 |

### `sources/file-hosts-and-torrents.md`

| Address | Result | What the browser showed | Date |
| --- | --- | --- | --- |
| `https://prehraj.to/hledej/krtek` | Partly | No results for the word "krtek" | 2026-12-24 |
| `https://predatoriwd.github.io/ArchiveTeam-Data-Finder/` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |
| `https://odcrawler.xyz/search/teletubbies` | Works | The content of the page | 2026-12-24 |
| `https://www.searchftps.net/` | Does not work | Block page of Cloudflare: "Sorry, you have been blocked" (HTTP 403) | 2026-12-24 |
| `http://www.filesearching.com/cgi-bin/s?q=teletubbies&t=f&w=a` | Does not work | Refused: HTTP 403 | 2026-12-24 |
| `https://prehraj.to/hledej/teletubbies` | Partly | No results for the word "teletubbies" either | 2026-12-24 |

### `sources/forums-and-old-web.md`

| Address | Result | What the browser showed | Date |
| --- | --- | --- | --- |
| `https://boardreader.com/s/claymation%20commercial.html` | Works | The content of the page | 2026-12-24 |
| `https://groups.io/search?q=vhs` | Works | The content of the page | 2026-12-24 |
| `https://www.flickr.com/search?text=television%20studio%201970s` | Works | The content of the page | 2026-12-24 |

### `sources/libraries-and-records.md`

| Address | Result | What the browser showed | Date |
| --- | --- | --- | --- |
| `https://www.loc.gov/collections/chronicling-america/?q=bozo+the+clown` | Does not work | Check for a person: Cloudflare | 2026-12-24 |
| `https://fultonhistory.com/Fulton.html` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |
| `https://cdnc.ucr.edu/?a=q&txq=%22television+tonight%22` | Does not work | Check for a person: Cloudflare | 2026-12-24 |
| `https://elephind.com/` | Does not work | Check for a person: Cloudflare | 2026-12-24 |
| `https://www.britishnewspaperarchive.com/search/results?basicsearch=crossroads` | Does not work | Check for a person: Cloudflare | 2026-12-24 |
| `https://gpa.eastview.com/crl/sean/?a=q&txq=televisi` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |
| `https://news.google.com/newspapers?nid=8cBNEdFwSQkC` | Works | The content of the page | 2026-12-24 |
| `https://lantern.mediahist.org/catalog?q=unsold+pilot` | Works | The content of the page | 2026-12-24 |
| `https://www.worldradiohistory.com/IDX2/search.cgi` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |
| `https://babel.hathitrust.org/cgi/ls?q1=claymation&anyall1=phrase&lmt=ft` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |
| `https://researchworks.oclc.org/archivegrid/?q=screenplay` | Works | The content of the page | 2026-12-24 |
| `https://kvk.bibliothek.kit.edu/` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |
| `https://discover.libraryhub.jisc.ac.uk/search?q=television%20scripts` | Works | The content of the page | 2026-12-24 |
| `https://tmsearch.uspto.gov/` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |
| `https://tsdr.uspto.gov/#caseNumber=73000001&caseSearchType=US_APPLICATION&caseType=DEFAULT&searchType=statusSearch` | Works | The content of the page | 2026-12-24 |
| `https://branddb.wipo.int/` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |
| `https://patents.google.com/?assignee=Kenner&before=priority:19900101&after=priority:19800101` | Works | The content of the page | 2026-12-24 |
| `https://www.loc.gov/search/?q=copyright+descriptions+motion+pictures` | Does not work | Check for a person: Cloudflare | 2026-12-24 |
| `https://gpa.eastview.com/crl/sean/?a=q&hs=1&r=1&results=1&txq=televisi&e=-------en-25--1--img-txIN----------` | Works | 75 results show, under a window with the text "reCAPTCHA validation error" | 2026-12-24 |
| `https://www.worldradiohistory.com/IDX2/search.cgi?zoom_sort=0&zoom_query=claymation&zoom_per_page=10&zoom_and=1` | Works | The results of the text search show. The wait was 60 s | 2026-12-24 |
| `https://babel.hathitrust.org/cgi/ls?a=srchls&anyall1=phrase&q1=claymation&lmt=all` | Works | The content of the page | 2026-12-24 |
| `https://kvk.bibliothek.kit.edu/hylib-bin/kvk/nph-kvk2.cgi?maske=kvk-redesign&lang=de&title=KIT-Bibliothek&TI=kinderfernsehen&kataloge=K10PLUS` | Partly | An empty page: the tester guessed this address, and the skill does not give it | 2026-12-24 |
| `https://branddb.wipo.int/en/similarname/results?sort=score%20desc&start=0&rows=30&asStructure=%7B%22_id%22%3A%221%22%2C%22boolean%22%3A%22AND%22%2C%22bricks%22%3A%5B%7B%22_id%22%3A%222%22%2C%22key%22%3A%22brandName%22%2C%22value%22%3A%22kenner%22%2C%22strategy%22%3A%22Simple%22%7D%5D%7D` | Partly | The list of records shows, but the page drops the words of this address, which the tester made | 2026-12-24 |

### `sources/lost-media-community.md`

| Address | Result | What the browser showed | Date |
| --- | --- | --- | --- |
| `https://forums.lostmediawiki.com/thread/9440?page=1` | Does not work | No answer in 30 s, and no page at all: `page_failed`, "Timeout 30000ms exceeded" | 2026-12-24 |
| `https://forums.lostmediawiki.com/board/2/lost-media` | Does not work | No answer in 30 s, and no page at all: `page_failed`, "Timeout 30000ms exceeded" | 2026-12-24 |

### `sources/marketplaces.md`

| Address | Result | What the browser showed | Date |
| --- | --- | --- | --- |
| `https://shopgoodwill.com/categories/listing?st=vhs` | Partly | No results after 12 s | 2026-12-24 |
| `https://www.popsike.com/php/quicksearch.php?searchtext=acetate` | Works | The content of the page | 2026-12-24 |
| `https://www.liveauctioneers.com/search/?keyword=pee-wee%27s+playhouse&status=archive` | Works | The content of the page | 2026-12-24 |
| `https://www.ha.com/c/search/results.zx?term=animation+cel` | Does not work | Check for a person: DataDome, in a frame, with no text. `check_seen` was false | 2026-12-24 |
| `https://shopgoodwill.com/categories/listing?st=betamax` | Partly | No results after 12 s | 2026-12-24 |
| `https://www.liveauctioneers.com/item/248193036_matchbox-pee-wee-s-playhouse-action-figure-lot-1988-woodbury-ga` | Works | The lot shows. Its price is hidden | 2026-12-24 |
| `https://shopgoodwill.com/categories/listing?st=vhs` | Partly | No results after 45 s | 2026-12-24 |

### `sources/video-sites.md`

| Address | Result | What the browser showed | Date |
| --- | --- | --- | --- |
| `https://www.youtube.com/watch?v=jNQXAC9IVRw` | Works | The content of the page | 2026-12-24 |
| `https://quiteaplaylist.com` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |

### `sources/web-archives.md`

| Address | Result | What the browser showed | Date |
| --- | --- | --- | --- |
| `https://player.vimeo.com/video/76979871` | Works | The content of the page | 2026-12-24 |
| `https://waext.banq.qc.ca/wayback/timemap/link/http://www.radio-canada.ca/` | Does not work | The list of captures is a download, so the command gives `not_a_page` | 2026-12-24 |
| `https://vefsafn.is/timemap/link/http://www.ruv.is/` | Does not work | Check for a person: own page "Öryggisathugun / Security check" with Turnstile. `check_seen` was false | 2026-12-24 |
| `https://web.archive.org.au/awa/timemap/link/http://www.abc.net.au/rage/` | Does not work | Check for a person: Anubis, "Making sure you're not a bot!". `check_seen` was false | 2026-12-24 |
| `https://webarchive.nrscotland.gov.uk/timemap/link/http://www.scotland.gov.uk/` | Does not work | Check for a person: "Verifying your browser" with Turnstile. `check_seen` was false | 2026-12-24 |
| `https://wayback.nli.org.il/timemap/link/http://www.iba.org.il/` | Does not work | Check for a person: Cloudflare | 2026-12-24 |
| `https://webarchive.loc.gov/all/timemap/link/http://www.pbs.org/` | Does not work | Check for a person: Cloudflare | 2026-12-24 |
| `https://www.e-helvetica.nb.admin.ch/` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |

### `sources/web-search.md`

| Address | Result | What the browser showed | Date |
| --- | --- | --- | --- |
| `https://search.naver.com/search.naver?ssc=tab.cafe.all&query=옛날 만화 비디오` | Works | The content of the page | 2026-12-24 |
| `https://marginalia-search.com/search?query=claymation` | Works | The content of the page | 2026-12-24 |

### `sources/wikis.md`

| Address | Result | What the browser showed | Date |
| --- | --- | --- | --- |
| `https://lostmediaarchive.fandom.com/wiki/Lost_Media_Archive` | Works | Status 200, title "Lost Media Archive, Fandom", 4,955 characters and 100 links: the full page, under a cookie window | 2026-12-24 |
| `https://lostmediaarchive.fandom.com/f` | Works | Status 200, title "Discuss Everything About Lost Media Archive, Fandom", 10,258 characters and 156 links: the newest posts of the discussions with their authors, under a cookie window | 2026-12-24 |

### `techniques/contacts.md`

| Address | Result | What the browser showed | Date |
| --- | --- | --- | --- |
| `https://www.sagaftra.org/` | Does not work | Check for a person: DataDome, in a frame, with no text. `check_seen` was false | 2026-12-24 |
| `https://www.youtube.com/@KoreanFilm/about` | Does not work | Only a consent page, which needs a click. It appears in Europe | 2026-12-24 |
| `https://www.sec.gov/edgar/search/#/q=%22lost%20episodes%22` | Opens | The page opens. Its search is a form, which the command cannot fill | 2026-12-24 |
| `https://www.sec.gov/edgar/search/#/q=%22lost%20episodes%22&dateRange=custom&startdt=2001-01-01&enddt=2026-12-24` | Works | 3 results show | 2026-12-24 |

### `techniques/identifying-media.md`

| Address | Result | What the browser showed | Date |
| --- | --- | --- | --- |
| `https://www.quodb.com/search/we%20need%20a%20bigger%20boat` | Works | The content of the page | 2026-12-24 |
| `https://tineye.com/search?url=https://upload.wikimedia.org/wikipedia/commons/thumb/a/a9/Example.jpg/320px-Example.jpg` | Does not work | Check for a person: Cloudflare | 2026-12-24 |

### `techniques/media-forensics.md`

| Address | Result | What the browser showed | Date |
| --- | --- | --- | --- |
| `https://www.google.com/maps/@40.7579747,-73.9855426,17z` | Does not work | Only a consent page, which needs a click. It appears in Europe | 2026-12-24 |

### `techniques/records-requests.md`

| Address | Result | What the browser showed | Date |
| --- | --- | --- | --- |
| `https://www.courtlistener.com/?q=%22lost+episodes%22` | Works | The content of the page | 2026-12-24 |
