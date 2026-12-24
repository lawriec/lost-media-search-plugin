# The Middle East and Africa

This file gives the wikis, video sites, archives, newspapers and shops for the media of the Middle East (with Turkey, Iran and Israel) and Africa.
It also gives the terms that find them.

- Web search
- Lost media wikis
- Turkey
- Arabic countries
- Iran
- Israel
- Africa
- Newspapers
- Shops
- Terms

Each address below answered a script in 2026-12, if its entry does not say something else.

## Web search

- **`lmt search` with a region**: use the code of the country, such as `eg` for Egypt, `ir` for Iran, `il` for Israel or `ng` for Nigeria.
  A region does not translate, so write the query in the language of the country.
  Trap: `--region ar` is Argentina, and not Arabic.

## Lost media wikis

Search them with `lmt wiki search <wiki> "<words>"`, and put one of these names in the place of `<wiki>`:

| Wiki | `<wiki>` | It gives |
| --- | --- | --- |
| Kayıp Medya Wiki (Turkish) | `kayipmedyawiki.fandom.com/tr` | About 390 articles on Turkish programmes, dubs, commercials and songs, with the status in each title |
| ويكي الأعمال المفقودة (Arabic) | `lostmediaarchive.fandom.com/ar` | About 30 articles, most of them on lost dubs, with one article for each dub of a series |
| Spacetoon Wiki (English) | `spacetoon.fandom.com` | About 370 articles on the Arabic children's channel, its programmes and its dub studio, Venus Centre. It is not a list of lost media |

- **All articles for one channel, format or distributor.**
  Use the categories of the Turkish wiki: `Cine5`, `Show TV`, `TRT 1`, `VCD`, `DVD` or `FİLMA LTD.`.
  List one with `lmt wiki category kayipmedyawiki.fandom.com/tr "Cine5"`.
- **All lost dubs on the Arabic wiki**: the category `دبلجات مفقودة`.
- **No wiki for the country**: no lost media wiki is known for Iran, Israel or an African country.
  Use the English wikis and the local terms.

## Turkey

- **The archive channel of the state broadcaster TRT**: `https://www.youtube.com/@trtarsiv/search?query=<words>` searches in the channel, and yt-dlp reads it.

- **İzlesene, an old Turkish video site with uploads of users.**
  It had recordings of Turkish TV, such as episodes of *Susam Sokağı*, the Turkish *Sesame Street*.
  The live site `https://www.izlesene.com/` gave a script and a browser no page (checked 2026-12).
  So give the user the link.
  The address of a video has the form `izlesene.com/video/<title>/<number>`.
  List the archived pages by the start of the title, with hyphens and with no Turkish letters:

  ```bash
  lmt archive list "izlesene.com/video/susam-sokagi" --match prefix --collapse urlkey
  ```

  Trap: an archived page can give only the player and the number of the video, and not the address of the file.
  Then search the other video sites for the title.

- **Discs of small distributors.**
  A Turkish dub that is lost on TV can be on a VCD or a DVD of the 2000s.
  Search the Turkish title and the name of the distributor with "VCD" or "DVD".
  Examples of distributors are Palermo, Cinemedya, Spotek and FİLMA LTD.

- **Turkish films, people and film magazines**: TSA, with a search by title and by years.
  - Films: `https://www.tsa.org.tr/tr/arama/detaylifilm/1?Name=<words>&OrderType=ASC&SearchType=1&startDate=1849&finishDate=2025`
  - Magazines: `https://www.tsa.org.tr/tr/arama/detaylidergi/1?Name=<words>&pageIndex=1&OrderType=ASC&SearchType=1&StartDate=1849&FinishDate=2025&MovieLanguageId=1`, with `MovieLanguageId=15` for magazines in Ottoman script

## Arabic countries

- **More than one Arabic dub.**
  One series can have a Lebanese, a Jordanian and a Venus Centre (مركز الزهرة) dub, and a later dub for another channel.
  Record the studio, the channel and the year of each copy.
  A copy of one dub does not prove that another dub survives.
- **The archive channel of Egyptian state TV**, Maspero Zaman: `https://www.youtube.com/@MasperoZaman/search?query=<words>` searches in the channel.
- **Christian satellite channels.**
  They bought or dubbed children's series, dramas and films, and SAT-7 PLUS shows many of them in Arabic and Persian.
  Search with `lmt search '<title>' --site sat7plus.org`, or read the lists `https://sat7plus.org/ar/series` and `https://sat7plus.org/fa/series` in a browser.
  Trap: a script gets an empty page, and the site first asks for a click on a channel (checked 2026-12).
  So use a browser that can click, or give the user the link.
  Trap: the same title can be a later dub, so compare the voices with an old recording.
- **Credits and channels of Arabic works**: elCinema, `https://elcinema.com/en/search/?q=<title>`, with a title in Arabic or in Latin letters.
  Its page `https://elcinema.com/en/tvguide/` gives the current listings of each channel, which show a rerun.
  Trap: it has no old listings there, so look for an archived copy of a past date with `lmt archive list`.

## Iran

- **Aparat, the large video site of Iran.**
  Its search gives JSON with no key: the title, the date and the `uid` of each video, whose page is `https://www.aparat.com/v/<uid>`.
  Write `%20` for each space in the words.
  It gives at most 10 videos, so change the words to see more.
  Trap: the page with the terms of this API does not answer (HTTP 503, checked 2026-12).
  If the search refuses a request, stop its use, and open `https://www.aparat.com/search/<words>` in a browser.
  Trap: `yt-dlp` cannot read a video page of Aparat (checked 2026-12), so open the page in a browser.

  ```bash
  curl -sL -A "lost-media-toolkit" "https://www.aparat.com/etc/api/videoBySearch/text/<words>/perpage/10" | jq -r '.videobysearch[] | "\(.create_date) \(.uid) \(.title)"'
  ```

- **Letters and years.**
  The file about foreign languages gives the two forms of some Persian letters and the Iranian calendar.
  The search of Aparat treats the two forms as the same.
  In its JSON, `create_date` has the usual calendar, and `sdate` has the Iranian one.

## Israel

- **Films, newsreels, films of the Israel Film Service and home movies**: the Israel Film Archive, `https://jfc.org.il/en/search/?search=<words>`.
  Open the tab "Archive" of the results, because it can hold many more items than the tab "Movies".
  The catalogue `https://catalogue.jfc.org.il/en/` searches by title and by director.
  Trap: the results of both load with scripts.
  So use a browser.
- **Programmes of the public broadcaster**: `https://www.kan.org.il/` refuses a script (HTTP 403, checked 2026-12), so use a browser.

## Africa

- **Nigerian films.**
  Ask the National Film, Video and Sound Archives in Jos, `https://www.nfc.gov.ng/nfvsa/`, which hold negatives and prints.
  Arsenal in Berlin restored a film from this archive, so it is a second contact: `https://www.arsenal-berlin.de/en/institute/contact/`.

- **Nollywood films of deleted channels.**
  The Internet Archive has more than 1,300 copies of YouTube uploads with "nollywood" in the title.
  The file about video sites gives the search by ID and by title.

- **Somali films, and other African films that a Bombay laboratory processed**: ask the National Film Archive of India in Pune.
  The file for South Asia gives its contact page.

- **South African programmes on official discs.**
  SABC put some old series on DVD, and a set can hold only a part of the series.
  Then ask SABC for the other episodes, because their masters can survive.

- **South African radio and records**: the SABC Media Libraries, `http://web.sabc.co.za/sabc/home/bf/medialibraries`, name the departments to ask.

- **Afrikaans dubs of foreign cartoons.**
  Search the Internet Archive and the video sites for the English title of the cartoon.
  Add "Afrikaans dubbed", "SABC" or "SAUK".

- **Names of South African actors, crew and companies**: ESAT, the encyclopaedia of the University of Stellenbosch, `https://esat.sun.ac.za/index.php?search=<words>&fulltext=1`.
  Trap: a programme with no article is still in the articles of its people.
  So use this search and not the address of a title.
  Trap: its API gives an error (HTTP 500, checked 2026-12).

- **Seasons and dates of South African and pan-African TV**: `https://www.tvsa.co.za/`.
  It refuses a script (HTTP 403, checked 2026-12), so use a browser.

- **State broadcasters**: ask the broadcaster, because its site shows the current programmes and no old ones.
  NTA (Nigeria), `https://www.nta.ng/`, still airs a programme "From the Archives", so it holds old recordings.
  KBC (Kenya) is at `https://www.kbc.co.ke/`.

## Newspapers

- ***Milliyet* (Turkey), each day from 1950-05-03 to 2007-12-31.**
  `https://gazetearsivi.milliyet.com.tr/liste?tarih=1976.11.26` shows a script which issues exist on a date.
  The user reads the pages with a free account, and searches a word with `https://gazetearsivi.milliyet.com.tr/liste?basitArama=<word>`.
  Trap: the word search gave an error (HTTP 504, checked 2026-12), so go by the date.
  Trap: worn pages are missing, and the site does not let a person save a page.
- ***Cumhuriyet* (Turkey)**: `https://www.cumhuriyetarsivi.com/` has the certificate of another site (checked 2026-12), so a browser stops too: give the link to the user.
- **Newspapers of Israel and of the Jewish communities**: `https://www.nli.org.il/en/newspapers/`.
  It refuses a script with a captcha (checked 2026-12), so give the link to the user.
- ***Daily Graphic* (Ghana) on Google Books.**
  Each issue is one entry with a preview, and its title has the date: "Daily Graphic: Issue 7516 December 10 1974".
  Find an issue with `lmt search '"Daily Graphic" "December 10 1974"' --site books.google.com`, with the date in this form.
  Then give the user `https://books.google.com/books?id=<ID>&q=<word>`, which searches in that issue, because the site gives a script a captcha.
  The same publisher, Graphic Communications Group, also has *The Mirror* and the entertainment paper *Graphic Showbiz* there.

## Shops

Each of these refuses a script and a visible browser (checked 2026-12), so give the user the link.
Sahibinden asks for a sign-in outside Turkey, and the other two give a check for a person.

| Country | Site | It sells |
| --- | --- | --- |
| Turkey | `https://www.sahibinden.com/` | Second-hand goods |
| Turkey | `https://www.nadirkitap.com/` | Second-hand books and magazines |
| Nigeria | `https://jiji.ng/` | Second-hand goods |

## Terms

| Term | Language | Meaning |
| --- | --- | --- |
| kayıp medya, kayıp film | Turkish | lost media, lost film |
| kayıp, kısmen kayıp, kısmen bulundu, bulundu | Turkish | lost, partially lost, partially found, found |
| varlığı şüpheli | Turkish | existence in doubt |
| Türkçe dublaj, seslendirme kadrosu, çizgi film | Turkish | Turkish dub, voice cast, cartoon |
| eski reklamlar, nostalji | Turkish | old commercials, nostalgia |
| وسائط مفقودة, أعمال مفقودة | Arabic | lost media, lost works |
| دبلجات مفقودة, أعمال تم العثور عليها | Arabic | lost dubs, found works |
| كرتون قديم, رسوم متحركة, اعلانات قديمة | Arabic | old cartoon, animation, old commercials |
| رسانه گمشده, فیلم گمشده | Persian | lost media, lost film |
| تیتراژ کارتون قدیمی, دوبله فارسی | Persian | opening of an old cartoon, Persian dub |
| מדיה אבודה, סרט אבוד | Hebrew | lost media, lost film |
| מעבר פרסומות, פרומואים | Hebrew | commercial break, promos |
| SAUK, Afrikaans dubbed | Afrikaans, English | the Afrikaans name of SABC, the usual name of the dubs |
| ድሮ | Amharic | the old days |
| Nigeria old school | English | old Nigerian media |
