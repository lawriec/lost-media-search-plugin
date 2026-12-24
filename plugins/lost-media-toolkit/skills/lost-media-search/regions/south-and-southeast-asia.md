# South and Southeast Asia

This file gives the archives, catalogues, newspapers, communities, shops and terms for media from India, Pakistan, Bangladesh, Sri Lanka and Southeast Asia.

- Web and video search
- India: films
- India: television and radio
- Pakistan
- Sri Lanka
- The Philippines
- Singapore and Malaysia
- Indonesia
- Thailand
- Cambodia
- Newspapers
- Sources that refuse a script
- Shops
- Terms

Each address below answered a script in 2026-12, if its entry does not say something else.

## Web and video search

- **`lmt search` with a region**: use the code of the country, such as `in`, `pk`, `id`, `th`, `vn` or `ph`.
  A region does not translate, so write the query in the local language.

- **Dailymotion**, for old serials, films and commercials of PTV, Doordarshan, BTV and the channels of Southeast Asia.
  Search each term of the last section, with the name of the channel.
  The file about video sites gives the line for its search API.
  Trap: news clips fill the results, so add a decade, a channel or a programme to the query.

- **Lost media wikis**: only the Philippines have a known wiki of their own.
  For another country, search the English wikis with the local title and the name of the channel.

- **Hindi titles in Latin letters.**
  Uploaders often write Hindi in Latin letters or use English, so search "purani yadein" and "old Doordarshan ads" before Devanagari.

- **Thai titles**: they give the Buddhist year, so add it to the query.
  The file about foreign languages tells how to calculate it.

## India: films

- **Indiancine.ma**, a database of about 86,000 Indian films with year, language, credits and summary.
  Its pages need scripts, but its API answers.
  This line finds a word in the title in one year:

  ```bash
  curl -sS -A "lost-media-toolkit" https://indiancine.ma/api/ --data-urlencode action=find --data-urlencode 'data={"query":{"conditions":[{"key":"title","value":"ishq","operator":"="},{"key":"year","value":"1931","operator":"="}],"operator":"&"},"keys":["id","title","year","language","director"],"range":[0,100]}' | jq -c '.data.items[]'
  ```

  - The operator `=` finds a part of a title, so "alam" also finds "Balamani".
  - Remove one of the two conditions to search only by title or only by year.
  - Without `keys` and `range`, `.data.items` is the count of results.
  - For the full record, send `action=get` and `data={"id":"<id>"}`.
    The page for the user is `https://indiancine.ma/<id>/info`.
  - Trap: one title has many Latin spellings, so search a short part of it.
    A record proves that a source names the film, and not that a copy exists.

- **Pad.ma**, for raw footage, unfinished documentaries and some old TV series.
  Use the same line with `https://pad.ma/api/`, and with `date` in place of `year` and `language`.
  The key `*` in place of `title` searches all the text, for example for "doordarshan".

- **Censor records, 1920 to 1950**, as evidence that a film existed.
  `https://nfai.nfdcindia.com/censorerecord.php` lists the scanned registers of the Bengal and Bombay boards.
  Each row gives the title, the applicant, the producer, the date and the decision, also for foreign films.
  Trap: the files are pictures with no text, and one has 439 pages.
  So go to the date of the release and read the page images.

- **The National Film Archive of India (NFAI) in Pune**, for Indian films.
  Its site has no catalogue of its films.
  So ask for a search of its database, by title, director and laboratory: `https://nfai.nfdcindia.com/contact.php`.

- **Indian silent films in Paris**: the Pathé foundation held prints of them, so ask it.
  The file about film and TV gives its address.

- ***Filmindia* magazine**, for reviews, advertisements and release dates from 1935 on, on the Internet Archive.

  ```bash
  uvx --from internetarchive ia search 'title:(filmindia) AND mediatype:texts' -f title -f date -s 'date asc' -p rows:300 -p page:1
  ```

  Trap: the date of an item can be wrong, so read the date on the cover.

## India: television and radio

- **The archive channel of Doordarshan and All India Radio**: `https://www.youtube.com/@DDARCHIVES/search?query=<words>` searches in the channel, and yt-dlp reads it.
- **The Prasar Bharati Archives**, the holder of the tapes of both broadcasters.
  `https://prasarbharati.gov.in/en/prasar-bharati-archives/dd-archives/` has the form and the prices for a copy.
  There is no public catalogue, so give the title, the date and the regional station (Kendra) in the request.
  Trap: an applicant from another country needs a letter from the Indian Ministry of External Affairs.
- **A programme that Doordarshan does not have.**
  Ask the director and the production company, and ask the NFAI if it received a film print.
- **A community**: r/IndiaNostalgia, where people share old commercials and programmes.
- **The streaming service of Prasar Bharati**: `https://www.wavespb.com/` refuses a script (HTTP 403).
  Its first page asks for a click on a language (checked 2026-12).
  So use a browser that can click, or give the user the link.

## Pakistan

- **Pakistan Film Magazine**, a database of Pakistani films with dates, credits and songs.
  `https://www.pakmag.net/film/db/history.php?gid=1975` gives the films of one year.
  For a title, use `lmt search '<title>' --site pakmag.net`.
- **Posters and booklets**: the Pakistani Film Ephemera Collection of Princeton, `https://dpul.princeton.edu/pakistani-film`, with about 3,000 posters.
  Trap: its search gives a script and a browser a check for a person (checked 2026-12).
  So give the user the link.

## Sri Lanka

- **Sinhala films**: `https://films.lk/search.php?q=<title>` gives the release number and the release date of each film, which prove a release.
  Trap: spellings differ (Avith, Awith), so search one word of the title.
- **Prints**: search the catalogue of the Asian Film Archive, in the section on Singapore.
  Ask the National Film Corporation of Sri Lanka if it knows another print.

## The Philippines

- **Collectors and uploaders.**
  Most finds of Filipino TV and commercials are home tapes on YouTube and Facebook.
  Read the articles of the Lost Media Wiki on found Filipino media.
  Take the names of the uploaders from their links.
  Then search all the uploads of each one, for example Jojo Bailon and Philippine Television Archives.

- **Facebook groups and pages.**
  These need a log-in, so the user searches and asks there.
  - Obscure and Lost Media Philippines Archiving Community: `https://www.facebook.com/groups/olmph/`.
  - The Philippine Advertisement History Group, for commercials: `https://www.facebook.com/groups/pahg.ph/`.
  - Philippine Television Archives: `https://www.facebook.com/PhilippineTelevisionArchivesOFFICIAL/`.

- **Lost Media Philippines Wiki**, with about 66 articles, most of them on TV programmes and commercials.

  ```bash
  lmt wiki search lostmediaphilippines.fandom.com "commercial"
  ```

- **PinoyExchange**, a large forum on TV, films and music that gives an error (HTTP 530).
  List its threads with `lmt archive list "pinoyexchange.com" --match domain`, and the links in lost media articles give single threads.

- **The Philippine Film Archive**, with a catalogue of its films at `https://philippinefilmarchive.ph/catalogue`.
  The site gave HTTP 500 in 2026-12.
  Then read the old address in a web archive: `lmt archive list "philippinefilmarchive.fdcp.ph/catalogue" --match prefix`.

## Singapore and Malaysia

- **Video CDs.**
  English dubs from Singapore, cartoons and local films came out on VCD, and not only on VHS and DVD.
  Search the title with "VCD" and the distributor, such as Odex or Poh Kim Video.
  Search it also with the dub studio Voiceovers Unlimited.
  Many VCDs are on the Internet Archive:

  ```bash
  uvx --from internetarchive ia search 'vcd AND (singapore OR malaysia OR odex OR "poh kim") AND mediatype:movies' -f title -p rows:100 -p page:1
  ```

- **The Asian Film Archive in Singapore**, for films of all Southeast Asia and of Sri Lanka.
  `https://catalogue.asianfilmarchive.org/simple-search?q=<title>` searches its catalogue.
  The field "Availability" tells where a person can watch the film.

- **NewspaperSG**, Singapore papers from 1827 on, with listings and advertisements.
  It gives a script an empty page (HTTP 202).
  Open this address in a browser, with the title and the dates: `https://eresources.nlb.gov.sg/newspapers/search?q=<title>&df=2003-01-01&dt=2004-12-31`.
  Trap: a person can read many issues after 1989 only in the library.

## Indonesia

- **Films**: `https://filmindonesia.or.id/pencarian?q=<title>` searches a catalogue with credits, dates and posters.
  Old titles use the old spelling, such as "Achlak" for "Akhlak", so search both.
- **Popular music, from the 1920s to the 2000s**: Irama Nusantara, `https://www.iramanusantara.org/release?search=<words>`, by release, label and artist.
  The results load with scripts, so use a browser.
  Trap: this address showed the full list in a browser (checked 2026-12).
  So type the words in its search field with the harness browser, or give the user the link.
  To play a song, the user needs a free account.
- **Commercials**: the channel Museum Iklan Indonesia, `https://www.youtube.com/@museumiklanindo`.
- **Communities**: r/indolostmedia, r/indonesia, and the forum Kaskus, `https://www.kaskus.co.id/search?q=<words>`.
  The results of Kaskus load with scripts, so use a browser.

## Thailand

- **The list of holdings of the Thai Film Archive**, about 24,700 films, most of them newsreels of the 1960s to the 1980s.
  It gives the title, the Buddhist year, the format, the maker and the donor.
  These lines get the file, which has 59 MB, and search it for Thai words:

  ```bash
  curl -sL -A "lost-media-toolkit" "https://docs.google.com/spreadsheets/d/1UQ1mtK1ZNefvu5PRw2CvkGde-TZKYMsbFfsb2qbeldQ/export?format=csv" > files/thai-film-archive.csv
  grep "แม่นาค" files/thai-film-archive.csv | cut -c1-300
  ```

  Trap: the archive calls this list temporary.
  If the address is gone, take the link for films from `https://www.fapot.or.th/main/library/view2/4`.

- **A copy from the Thai Film Archive**: `https://www.fapot.or.th/main/library/view2/2` gives the form and the prices.
  The owner of the rights must first agree.
  The archive also shows films on its channel, `https://www.youtube.com/@FilmArchiveThailand`.

- **Thai films and TV dramas by title or year, from 1923 on**: `https://thaimovie.org/search?q=<title>`.

## Cambodia

- **Films, TV, radio and photographs**: the catalogue of the Bophana Center, `https://memory.bophana.com/archiveonline`.
  It loads with scripts, so use a browser.

## Newspapers

These papers are free scans in the Google News Archive.
The file about libraries and records tells how to open an issue by its date.

| Paper | Years | Address |
| --- | --- | --- |
| *The Indian Express* | 1933 to 1994 | `https://news.google.com/newspapers?nid=P9oYG7HA76QC` |
| *The Sunday Standard*, India | 1954 to 1988 | `https://news.google.com/newspapers?nid=vzY-6mMDyDUC` |
| *New Straits Times*, Malaysia | 1972 to 2006 | `https://news.google.com/newspapers?nid=x8G803Bi31IC` |
| *New Sunday Times*, Malaysia | 1979 to 2006 | `https://news.google.com/newspapers?nid=3wLP7v6BnpwC` |
| *Manila Standard*, the Philippines | 1984 to 2003 | `https://news.google.com/newspapers?nid=8cBNEdFwSQkC` |
| *Philippine Daily Inquirer* | 2000 to 2007 | `https://news.google.com/newspapers?nid=83UE6yvegO4C` |
| *The Manila Times* | 2005 to 2008 | `https://news.google.com/newspapers?nid=z5I2ou_Dk_MC` |

## Sources that refuse a script

These sources gave a script no usable page (checked 2026-12-22).
The table tells what a visible browser got.
Where the page does not open, read a web archive.
If the archive has nothing, give the user the link.

| Country | Source | In a browser (checked 2026-12-24) |
| --- | --- | --- |
| Bangladesh | Bangladesh Film Archive, `https://bfa.gov.bd/` | Opens |
| Indonesia | Khastara, the digital collections of the national library, `https://khastara.perpusnas.go.id/` | Refuses the browser (HTTP 403) |
| Malaysia | National Archives, `https://www.arkib.gov.my/` | No answer |
| Malaysia | FINAS, the national film agency, with the documentaries of the old state film unit Filem Negara Malaysia, `https://www.finas.gov.my/` | Opens |
| Singapore | Archives Online of the National Archives, with TV, radio and interviews, `https://www.nas.gov.sg/archivesonline/` | Opens |
| South Asia | South Asia Open Archives, with newspapers and magazines, `https://www.jstor.org/site/saoa/` | A check for a person stays |
| Many countries | Endangered Archives Programme of the British Library, with newspapers, photographs and sound, `https://eap.bl.uk/` | Opens |

## Shops

| Country | Search address | Access (checked 2026-12) |
| --- | --- | --- |
| Malaysia | `https://www.mudah.my/malaysia/for-sale?q=vcd` | Answers a script |
| Sri Lanka | `https://ikman.lk/en/ads?query=vcd` | Answers a script |
| Singapore, Malaysia, the Philippines | `https://www.carousell.sg/`, `https://www.carousell.com.my/`, `https://www.carousell.ph/` | Refuses a script and a browser with a check: give the user the link |
| India | `https://www.olx.in/` | Refuses a script and a browser (HTTP 403): give the user the link |
| Indonesia | `https://www.tokopedia.com/search?q=vcd` | Gives a script no answer: use a browser |

## Terms

| Term | Language | Meaning |
| --- | --- | --- |
| purani yadein | Hindi in Latin letters | old memories |
| گم شدہ فلم | Urdu | lost film |
| پی ٹی وی ڈرامہ | Urdu | PTV drama |
| পুরনো দিনের বিটিভি'র বিজ্ঞাপন | Bengali | BTV commercials of the old days |
| nawawalang pelikula | Tagalog | lost film |
| patalastas, TVC | Filipino | commercial |
| Tagalog dubbed | English | the usual name of these dubs |
| media hilang, film hilang | Indonesian | lost media, lost film |
| iklan jadul | Indonesian | old commercial |
| media hilang, filem hilang, iklan lama | Malay | lost media, lost film, old commercial |
| โฆษณาเก่า, หนังไทยเก่า | Thai | old commercial, old Thai film |
| lồng tiếng, quảng cáo | Vietnamese | dubbed, commercial |
