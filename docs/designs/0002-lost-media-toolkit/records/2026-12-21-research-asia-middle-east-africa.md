# 2026-12-21: research on avenues, South Asia, Southeast Asia, the Middle East and Africa

A research report for the full pass over the skill, from an agent that the build started.
The maintainer decides which candidates go into the skill.

## What I read

- Skill files: `SKILL.md`, `regions/japan.md`, `regions/latin-america.md`, `techniques/foreign-language.md`, `regions/dubbing.md`, `media/film-and-tv.md`, and parts of `sources/wikis.md` and `sources/libraries-and-records.md`.
- A grep of the skill for the countries of the four groups: the skill has only the Nigerian *Doctor Who* find, the grid frequencies and one line on Vietnamese.
- About 20 web searches, until the shared limit of 200 searches stopped them.
- The Lost Media Wiki API: searches for each nationality, with `srwhat=text` for the broadcasters, and about 20 articles.
- The APIs of the Turkish, Filipino and Arabic lost media wikis, the Lost Dubbing Wiki and the Hindi Dubbing Wiki.
- The official search APIs of Dailymotion, Aparat, Indiancine.ma and the Internet Archive.
- Articles on finds from CINEMATEK, the Frames Cinema Journal, BiblioAsia, the Film Foundation, Arsenal and newspapers.
- All live checks are from 2026-12-21.
- I did not use `lmt search`, because the notice of the search limit forbids a search engine from the shell.

## Candidates

The rows are in groups by region, and the mark gives the value.

### Useful in all four groups

| ID | Avenue | What it gives that the skill does not | Evidence | Live check | Fits | Old skill |
| --- | --- | --- | --- | --- | --- | --- |
| RS1 | Lost Dubbing Wiki, `lostdubbing.fandom.com` (high) | One wiki for lost dubs, with a category for each language: Arabic 101 pages, Hebrew 114, Turkish 81, Thai 60, Indonesian 60, Hindi 50, Filipino 43, Vietnamese 43, Malay 42, Persian 34. A page tells which channel aired the dub and which copies survive. | `https://lostdubbing.fandom.com/wiki/Akazukin_ChaCha` | API works: 471 articles, 99 active users | `regions/dubbing.md` | no |
| RS2 | A lost film in a foreign archive under a foreign title (high) | Search archives under the export title. *Diwata ng Karagatan* (Philippines, 1936) was in CINEMATEK as the French film *Ligaya, fille des îles*. The BFI had the negative of *Santi-Vina* (Thailand, 1954) under one spelling, and other records used "VEENA". | `https://cinematek.be/en/dossiers/2025/rediscovery-of-lost-filipino-classic-film-in-the-cinematek-archive` ; `https://framescinemajournal.com/article/rediscovery-and-restoration-of-a-lost-thai-classic-santi-vina/` | Both pages open | `media/film-and-tv.md` | no |
| RS3 | The foreign laboratory and its successor (high) | Many countries had no colour laboratory, so the negative stayed abroad. When a laboratory closed, an archive received its stock: Rank to the BFI (1973), Bombay Lab to the NFAI, Labor Ciné to CINEMATEK (1969). Ask which laboratory printed the film, and who has its stock now. | The two pages of RS2; `https://wardheernews.com/somalian-director-finds-his-lost-film-reel-in-punes-nfai-after-34-years` | Pages open | `media/film-and-tv.md` | no |
| RS4 | Countries that bought the film (high) | The Thai Film Archive found *Santi-Vina* prints at Gosfilmofond and the China Film Archive, because records showed a sale to the Soviet Union and China. A list of buyers is thus a list of archives to ask. | Frames Cinema Journal page of RS2 | Page opens | `media/film-and-tv.md` | Gosfilmofond: yes |
| RS5 | Regional papers in the Google News Archive (high) | The skill names the archive, but not these papers: *Indian Express* 1933 to 1994 (9,217 issues), *New Straits Times* 1972 to 2006 (5,001), *Manila Standard* 1984 to 2003 (2,329), *Philippine Daily Inquirer* 2000 to 2007 (2,393). My search of the list for the names of large Arab and African papers gave none. | `https://news.google.com/newspapers` ; 8 of 83 found Filipino articles of the Lost Media Wiki cite it | HTTP 200; counts from the list page | the region file, `sources/libraries-and-records.md` | site: yes; papers: no |
| RS6 | Global Press Archive of CRL and East View, `gpa.eastview.com/crl/` (medium) | Free collections with a title limit and a date limit. "Southeast Asian Newspapers" (1839 to 1976) has the label "open access". "Middle Eastern and North African Newspapers" (1870 to 2021) has more than 60 titles in Arabic script. | `https://gpa.eastview.com/crl/sean/` ; `https://gpa.eastview.com/crl/mena/` | Both HTTP 200; the parent folder gives 403 | `sources/libraries-and-records.md` | no |
| RS7 | The nationality word in a Lost Media Wiki title (medium) | Titles use the adjective: "Filipino" gives 231 results, "Singaporean" 21, "Turkish" 13, "Israeli" 11, "Arabic" 10, "Indonesian" 5. The name of the country gives almost none. The results include redirects. | `https://lostmediawiki.com/w/api.php` with `srsearch=Filipino` | API works | `sources/wikis.md` | no |

### South Asia

| ID | Avenue | What it gives that the skill does not | Evidence | Live check | Fits | Old skill |
| --- | --- | --- | --- | --- | --- | --- |
| RS8 | Indiancine.ma (high) | A database of Indian films with an open JSON API: 86,338 items, with year and language. POST `{"action":"find",...}` to `/api/`. The site itself needs JavaScript, so the API is the only easy route for an agent. | `https://indiancine.ma/api/` : a query for 1931 gave titles such as *Aatishe Ishq* | API works with no key | new file: `regions/south-asia.md` | no |
| RS9 | Censor Board records on the site of the NFAI (high) | Scanned records in sets from 1920 to 1950. They can prove that a film existed and was examined, so they separate "lost" from "existence unconfirmed". | `https://nfai.nfdcindia.com/censorerecord.php` | HTTP 200; I saw the sets, and I did not open a scan | new file: `regions/south-asia.md` | no |
| RS10 | Foreign films in the NFAI in Pune (high) | The archive also has films of other countries that Bombay laboratories processed. The negative of the Somali film *The Somali Dervish* was there for years, and a question from a documentary team led to a database search that found it (2019). | `https://wardheernews.com/somalian-director-finds-his-lost-film-reel-in-punes-nfai-after-34-years` | Page opens | new file: `regions/south-asia.md` | no |
| RS11 | Dailymotion for PTV, Doordarshan and BTV (medium) | It has long runs of old serials and commercials: *Tabeer* (PTV, 1976) in 56 parts, DD1 serials from one uploader, and Bangladeshi commercials. Two lost Hindi dub episodes of *Osomatsu-kun* survive there. | `https://lostdubbing.fandom.com/wiki/Osomatsu-kun_(1988-89)_Hindi_Dub` ; API search "PTV old drama 1980s" | API works with no key | new file: `regions/south-asia.md` | site: yes |
| RS12 | Hindi Dubbing Wiki, `hindi-dubbing.fandom.com` (medium) | A dub database for Hindi: 1,962 articles and an edit on the day of the check. The table in the skill has no language of India. | `https://hindi-dubbing.fandom.com/api.php` | API works | `regions/dubbing.md` | no |
| RS13 | What Doordarshan lost, in the words of the makers (medium) | It saves a dead end: Sai Paranjpye says that her films for Doordarshan are gone, and that a copy exists only if a print went to the archive in Pune. So ask the maker, the production company and the NFAI, and not only the broadcaster. | `https://www.thequint.com/entertainment/sai-paranjpyes-rare-gems-go-missing-at-doordarshan` | Page opens | new file: `regions/south-asia.md` | no |
| RS14 | Sri Lankan film: `films.lk` and the Asian Film Archive (medium) | `films.lk` numbers each Sinhala film released, so it proves a release. In 2017, reels of three films from 1977 to 1981 came from below a stairwell, and the archive in Singapore now has them. It still looks for other copies of two of them. | `https://biblioasia.nlb.gov.sg/vol-19/issue-4/jan-mar-2024/restoring-asian-films/` | Page opens; `films.lk` HTTP 200 | new file: `regions/south-asia.md` | no |
| RS15 | *Filmindia* magazine on the Internet Archive (medium) | 293 items with this word in the title, from 1938 on. The dates in the titles are not reliable: the item `filmindia194612unse` has the title "FilmIndia (1948)". | `https://archive.org/details/filmindia194612unse` | Search API of the Internet Archive | new file: `regions/south-asia.md` | no |
| RS16 | Pad.ma, `pad.ma` (low) | Unfinished and raw documentary footage, with the same open API as Indiancine.ma. A search for "doordarshan" found *Bharat ki Chhap*, episode 1 (1987). | `https://pad.ma/api/` | API works with no key | new file: `regions/south-asia.md` | no |
| RS46 | The Fondation Jérôme Seydoux-Pathé in Paris, for Indian silent film (medium) | The NFAI got the silent film *Behula* (1921) from this foundation, which had kept it for decades. It was the third Indian silent film from an archive in Paris. So ask also the archives of the country of a foreign film company. This last step is a conclusion from one group of finds. | `https://www.inkl.com/news/100-year-old-silent-classic-behula-reaches-the-nfai-s-vaults`; the two earlier films from a search result only | 200, read | new file: `regions/south-asia.md`, `media/film-and-tv.md` | no |

### Southeast Asia

| ID | Avenue | What it gives that the skill does not | Evidence | Live check | Fits | Old skill |
| --- | --- | --- | --- | --- | --- | --- |
| RS17 | Video CDs of Singapore and Malaysia (high) | English dubs from Singapore (Odex, Voiceovers Unlimited) came out on VCD. All 26 episodes of *Mistin* came from VCDs of Poh Kim Video in 2024, and *One Piece* had eight VCD sets (from a search result only). So search "VCD" and the local distributor, not only VHS and DVD. | `https://archive.org/details/mistin-vcd` ; `https://lostmediawiki.com/Mistin_(found_Singaporean_English_dub_of_%22Kasumin%22_anime_series;_2003)` | Item metadata checked: VCD source with BIN and CUE files | new file: `regions/southeast-asia.md` | no |
| RS18 | Filipino searchers and collectors (high) | The largest regional group on the Lost Media Wiki. Of 83 found articles, 54 cite YouTube, 38 cite Facebook and 11 cite `philstar.com`. The articles name the collectors and channels who upload from tape, such as Jojo Bailon and Philippine Television Archives. | API count over the found "Filipino" articles; `https://lostmediawiki.com/Hello,_Billy_(found_Filipino_TV_commercial_series,_2000-2001)` | API works | new file: `regions/southeast-asia.md` | no |
| RS19 | Entries for a foreign award (high) | Broadcasters sent tapes to the Peabody Awards, and the University of Georgia keeps the collection. In 2022 a Filipino searcher asked, and the university put the first full episode of *Batibot* online. Use it for each country. | Lost Media Wiki article "Batibot (partially found Filipino children's educational TV series; 1984-2002)" | `https://www.libs.uga.edu/bmac` HTTP 200; its catalogue gives 403 | `media/film-and-tv.md` | no |
| RS20 | A local DVD that has the English dub (high) | The Thai DVD of *Demashita! Powerpuff Girls Z* has the rare English dub in high quality. Check the audio tracks of each Asian DVD and VCD, because a disc often has a second track. | Lost Media Wiki article "Demashita! Powerpuff Girls Z (partially found Thai-English dub of anime series; 2006)" | Read through the API | `regions/dubbing.md` | no |
| RS21 | Lost Media Philippines Wiki, `lostmediaphilippines.fandom.com` (medium) | 66 articles, mostly TV and commercials that the English wiki does not have. Its last edit was in 2026-09. | `https://lostmediaphilippines.fandom.com/api.php` | API works, 3 active users | new file: `regions/southeast-asia.md` | no |
| RS22 | Archived schedules of the pan-Asian channels (medium) | Animax Asia put month schedules as PDF files on its site. An archived one gave the number of dubbed episodes of *Cyborg Kuro-chan*. | `https://web.archive.org/web/20060302194028/http://www.animax-southasia.com:80/schedule/animax-schedule-d-200603.pdf` (cited by the Lost Media Wiki) | Not opened; seen in the article | `media/film-and-tv.md` | no |
| RS23 | NewspaperSG of the National Library Board (medium) | Singapore papers from 1827 on. For the papers of the publisher SPH after 1989, a person must go to the library. | `https://eresources.nlb.gov.sg/newspapers/faq`, from a search result only | HTTP 202 with an empty page, so give the link to the user | new file: `regions/southeast-asia.md` | no |
| RS24 | Catalogues of Indonesia: `filmindonesia.or.id` and Irama Nusantara (medium) | The first is a film catalogue with credits and dates. The second is a digital archive of Indonesian popular music from the 1920s to the 2000s, by release, label and artist. The songs need a free account. | `https://filmindonesia.or.id/film` ; `https://www.iramanusantara.org/` | Both HTTP 200 | new file: `regions/southeast-asia.md`, `media/music-and-audio.md` | no |
| RS25 | The uncensored print abroad (medium) | The print of *Surat Untuk Bidadari* (Indonesia, 1994) in Jakarta was censored. The Japan Foundation had the complete print. A festival or a cultural institute abroad can thus have the longer version. | `https://biblioasia.nlb.gov.sg/vol-19/issue-4/jan-mar-2024/restoring-asian-films/` | Page opens | `media/film-and-tv.md` | no |

### The Middle East, with Turkey, Iran and Israel

| ID | Avenue | What it gives that the skill does not | Evidence | Live check | Fits | Old skill |
| --- | --- | --- | --- | --- | --- | --- |
| RS26 | Kayıp Medya Wiki, `kayipmedyawiki.fandom.com/tr` (high) | The Turkish lost media wiki (`lostmediaarchive.fandom.com/tr` goes to it): 391 articles, 14 active users, 133 lost dubs and 21 finds. It has a category for each channel, for VCD and DVD, and for distributors such as FİLMA LTD. | `https://kayipmedyawiki.fandom.com/tr/wiki/Cine5` | API works; new page on the day of the check | new file: `regions/middle-east.md` | no |
| RS27 | An Arabic dub as the only copy (high) | All 26 episodes of *Space Oz no Bouken* survive in Arabic, and the Japanese sound is lost. 21 of the 26 episodes of the French series *Tom Thunder* survive in Arabic, as "فرسان بلا حدود", and the French sound is lost. Search the Arabic title for each lost cartoon of the 1980s and 1990s. | Lost Media Wiki articles "Space Oz no Bouken" and "Tom Thunder" | Both read through the API | `regions/dubbing.md`, new file: `regions/middle-east.md` | no |
| RS28 | Milliyet newspaper archive (high) | All pages from 1950-05-03 to 2007-12-31, with a word search and a date search. It says that some worn pages are missing. A person can read a page, but cannot save it. | `https://gazetearsivi.milliyet.com.tr/sss` | HTTP 200; there is a member login, and I did not test a search | new file: `regions/middle-east.md` | no |
| RS29 | Christian satellite channels as holders (high) | All 26 episodes of the Egyptian series *Wuz Wuz & Bott Bott* are on the service SAT-7 PLUS since 2024. Season 3 there is a later dub, and the first dub from MBC 3 is on YouTube. Only its credits and a few seconds of one episode are missing. | Lost Media Wiki article "Wuz Wuz & Bott Bott (found Arabic children's CGI animated TV series; 2000-2006)" | `https://sat7plus.org/` HTTP 200, needs JavaScript | new file: `regions/middle-east.md` | no |
| RS30 | Aparat, `aparat.com` (high) | The large video site of Iran, with a search address that gives JSON: `/etc/api/videoBySearch/text/<term>/perpage/6`. It found old cartoon openings from 2013. Titles mix Arabic and Persian letters, so search كارتون and کارتون. | `https://www.aparat.com/etc/api/videoBySearch/text/تیتراژ کارتون قدیمی/perpage/6` | Works with no key; its page about the API gave 503, so I could not confirm the terms of use | new file: `regions/middle-east.md` | no |
| RS31 | ويكي الأعمال المفقودة, `lostmediaarchive.fandom.com/ar` (medium) | The Arabic part of the Lost Media Archive: 29 articles, 17 of them lost dubs. It separates the Lebanese, the Jordanian and the مركز الزهرة (Venus Centre) dub of one series. | `https://lostmediaarchive.fandom.com/ar/api.php`, category تصنيف:دبلجات مفقودة | API works; last edit 2026-12-12 | new file: `regions/middle-east.md` | no |
| RS32 | Turkish discs of small distributors (medium) | The found dubs of *Jem* (Palermo, DVD, 2004) and *Ghost in the Shell* (Cinemedya and Spotek, VCD and DVD, 2006) came out on disc. Search the distributor name with "VCD" or "DVD". | `https://kayipmedyawiki.fandom.com/tr/wiki/Kategori:Bulundu` | Read through the API | new file: `regions/middle-east.md` | no |
| RS33 | Film cans outside archives (medium) | The film *Chess of the Wind* (Iran, 1976) was in a Tehran junk shop, where the cans were for sale as decoration. A 1967 Turkish *Mandrake* film was in the basement of a family with an earlier link to cinema. A search of archives had found nothing for the first. | `https://www.film-foundation.org/chess-of-the-wind-guardian` ; `https://www.hurriyetdailynews.com/lost-turkish-film-go-back-before-audiences-54982` | Both pages open | `media/film-and-tv.md` | no |
| RS34 | Official channels: TRT Arşiv and Maspero Zaman (medium) | The YouTube channels of the archives of Turkish and Egyptian state TV. The old site `trtarsiv.com` has no DNS answer now. | `https://www.youtube.com/@trtarsiv` ; `https://www.youtube.com/@MasperoZaman` | Both HTTP 200 | new file: `regions/middle-east.md` | no |
| RS35 | Israel Film Archive, `jfc.org.il` (medium) | A catalogue, feature films, newsreels, the Israel Film Service and home movies, with an English interface. | `https://jfc.org.il/en/` | HTTP 200 | new file: `regions/middle-east.md` | no |
| RS36 | TSA and elCinema (low) | `tsa.org.tr` has Turkish film pages, documents and lists of film magazines. `elcinema.com` has credits and TV listings for Arabic works. | `https://www.tsa.org.tr/tr/` ; `https://elcinema.com/en/tvguide/` | Both HTTP 200 | new file: `regions/middle-east.md` | no |

### Africa

| ID | Avenue | What it gives that the skill does not | Evidence | Live check | Fits | Old skill |
| --- | --- | --- | --- | --- | --- | --- |
| RS37 | The chain of prints between broadcasters (high) | Prints went from one buyer to the next. *Doctor Who* prints found in Nigeria in 1984 came from New Zealand. A reel found in Australia came from Singapore. Cyprus (1984) and Dubai (1991) also gave episodes back. So follow the full chain, and not only the first sale. | `https://en.wikipedia.org/wiki/Doctor_Who_missing_episodes` | Page opens; I read the first part and the table | `media/film-and-tv.md` | no |
| RS38 | National Film, Video and Sound Archive in Jos, of the Nigerian Film Corporation (high) | In 2016, negatives and prints of the lost film *Shaihu Umar* (1976) were found there. Arsenal in Berlin restored it and works with this archive, so Arsenal is a possible contact. | `https://www.arsenal-berlin.de/en/news/shaihu-umar-2/` | Page opens | new file: `regions/africa.md`, or a common file | no |
| RS39 | *Daily Graphic* (Ghana) on Google Books (high) | Issues of this daily paper are separate Google Books entries, with the publisher "Graphic Communications Group" and a preview. The entry has an issue number and a date, so a search needs the name of the publisher and the date. | `https://books.google.com/books?id=N4SQzY0f4k8C` (issue of 2006-03-07) | HTTP 200, "Preview this book"; the range of years is not checked | `sources/libraries-and-records.md` | no |
| RS40 | Cinema prints at the end of their route (medium) | An English print of *The Big Boss Part II* (Hong Kong, 1976) was with a South African owner and then with a Zambian cinema. So for an export film, ask collectors and cinemas in Africa too. | `https://lostmediawiki.com/The_Big_Boss_Part_II_(found_martial_arts_film_sequel;_1976)` | Read through the API; the later find in 2024 is by Severin Films | `media/film-and-tv.md` | no |
| RS41 | SABC releases and Afrikaans versions (medium) | SABC put episodes 1 to 13 of *Interster* on DVD in 2009. A preview of a planned new dub used an episode that is not on the discs, which is a sign that masters exist. Afrikaans dubs of foreign cartoons are on the Internet Archive. | Lost Media Wiki article "Interster"; `https://archive.org/details/sabc-random-afrikaans-dubbed-sylvester-tweety-epis` | Article read; item seen in the search API | new file: `regions/africa.md`, or a common file | no |
| RS42 | ESAT, `esat.sun.ac.za` (medium) | An open encyclopaedia of South African theatre, film and media, from the University of Stellenbosch: more than 25,800 entries for people, works and companies. It gives names for `techniques/contacts.md`. | `https://esat.sun.ac.za/index.php/Main_Page` | HTTP 200 | new file: `regions/africa.md`, or a common file | no |
| RS43 | African film negatives outside Africa (medium) | *The Somali Dervish* was in India, because a Bombay laboratory did the work. For an African film, find the laboratory in the credits first. | See RS10 | Page opens | `media/film-and-tv.md` | no |
| RS44 | TVSA, `tvsa.co.za` (low) | A database of South African TV with a page for each season. A Lost Media Wiki article uses it for the pan-African series *Survivor Africa: Panama*. | Lost Media Wiki article "Survivor Africa: Panama" | HTTP 403, so give the link to the user | new file: `regions/africa.md`, or a common file | no |
| RS45 | Nollywood copies on the Internet Archive (low) | 1,364 videos with "nollywood" in the title. The five most used are copies of YouTube uploads (IDs that start with `youtube-`), so they can hold films of deleted channels. | Search API, `title:(nollywood) AND mediatype:movies` | API works | new file: `regions/africa.md`, or a common file | no |

## Terms

Each term is on a page or in a video title that I saw on 2026-12-21.
"Wikipedia" means the title of the article on lost media, lost films or lost broadcasts in that language.

### South Asia

| Term | Language | Meaning | Seen on |
| --- | --- | --- | --- |
| گم شدہ فلم | Urdu | lost film | Wikipedia |
| پی ٹی وی ڈرامہ | Urdu | PTV drama | Dailymotion titles |
| পুরনো দিনের বিটিভি'র বিজ্ঞাপন | Bengali | BTV commercials of the old days | Dailymotion title |
| purani yadein, old Doordarshan ads | Hindi in Latin letters, English | old memories, old commercials | Dailymotion titles |

- Hindi uploads often have titles in Latin letters.
  Two searches in Devanagari on Dailymotion gave only news, and the English forms gave old serials and commercials.

### Southeast Asia

| Term | Language | Meaning | Seen on |
| --- | --- | --- | --- |
| nawawalang pelikula | Tagalog | lost film | Wikipedia |
| patalastas, Tagalog dubbed | Filipino | commercial, dubbed | Dailymotion titles |
| media hilang, film hilang | Indonesian | lost media, lost film | Wikipedia |
| iklan jadul | Indonesian | old commercial (slang) | Dailymotion titles |
| media hilang, filem hilang, iklan lama | Malay | lost media, lost film, old commercial | Wikipedia; Dailymotion titles |
| โฆษณาเก่า, หนังไทยเก่า | Thai | old commercial, old Thai film | Dailymotion titles |
| lồng tiếng, quảng cáo | Vietnamese | dubbed, commercial | Dailymotion titles |

- Thai titles give the Buddhist year: `โฆษณาเก่า ปี2533` is from 1990.
  Subtract 543.

### The Middle East

| Term | Language | Meaning | Seen on |
| --- | --- | --- | --- |
| kayıp medya, kayıp film | Turkish | lost media, lost film | Wikipedia |
| kayıp, kısmen kayıp, kısmen bulundu, bulundu | Turkish | lost, partially lost, partially found, found | Kayıp Medya Wiki |
| varlığı şüpheli | Turkish | existence in doubt | Kayıp Medya Wiki |
| Türkçe dublaj, seslendirme kadrosu, çizgi film | Turkish | Turkish dub, voice cast, cartoon | Kayıp Medya Wiki |
| eski reklamlar, nostalji | Turkish | old commercials, nostalgia | Dailymotion titles |
| وسائط مفقودة, أعمال مفقودة | Arabic | lost media, lost works | Wikipedia; the Arabic wiki of RS31 |
| دبلجات مفقودة, أعمال تم العثور عليها | Arabic | lost dubs, found works | the Arabic wiki of RS31 |
| كرتون قديم, رسوم متحركة, اعلانات قديمة | Arabic | old cartoon, animation, old commercials | Dailymotion titles |
| رسانه گمشده, فیلم گمشده | Persian | lost media, lost film | Wikipedia |
| تیتراژ کارتون قدیمی, دوبله فارسی | Persian | opening of an old cartoon, Persian dub | Aparat and Dailymotion titles |
| מדיה אבודה, סרט אבוד | Hebrew | lost media, lost film | Wikipedia |
| מעבר פרסומות, פרומואים | Hebrew | commercial break, promos | Dailymotion titles |

- Aparat gives dates in the Iranian calendar: 1392 is 2013.
  Add 621, or 622 for the last months of the Iranian year.

### Africa

| Term | Language | Meaning | Seen on |
| --- | --- | --- | --- |
| SAUK | Afrikaans | the Afrikaans name of SABC | Dailymotion title "1988 SAUK SABC NEWS" |
| Afrikaans dubbed | English | the usual name of these dubs | Internet Archive title |
| ድሮ | Amharic | the old days | Dailymotion title |
| Nigeria old school | English | old Nigerian media | Dailymotion title |

- I found no page with lost media terms in Swahili, Hausa, Yoruba or Zulu.

## A file for each region?

| Group | Answer | Reason |
| --- | --- | --- |
| Middle East with Turkey, Iran and Israel | A file of its own | It has two active wikis, a newspaper archive, a video site with an API, official channels, and terms in four languages. |
| Southeast Asia | A file of its own | It has the strongest documented finds (Filipino TV, Singapore VCDs), one wiki, two free newspapers with listings, and terms. |
| South Asia | A file of its own, but short | Indiancine.ma, the censor records and the *Indian Express* are strong for film. The knowledge on TV is thin, and I found no lost media community. |
| Africa | A part of a common file | The finds are real, but they are about routes and foreign holders. That part goes into `media/film-and-tv.md`. The local sources fill less than one page. |

- The best form is thus three files, with Africa as a section of a short file `regions/africa.md` only if a later search finds a community.
- Until then, put Africa at the end of `regions/middle-east.md`, with the name `regions/middle-east-and-africa.md`.
- RS2, RS3, RS4, RS19, RS25, RS33, RS37 and RS40 are not regional.
  They tell how copies move, so they fit better in `media/film-and-tv.md`.

## What the skill has too thin or wrong

- `regions/dubbing.md`: the table of dub databases has no language of Asia, the Middle East or Africa.
  It also does not name the Lost Dubbing Wiki (RS1), which is the direct source for lost dubs.
- `regions/dubbing.md`: "From a voice to a studio" names only cities of Europe and Latin America.
  Singapore, Manila, Hong Kong, Amman, Beirut and Istanbul had dubbing work that the found media of this report show or name.
- `media/film-and-tv.md`: the table "Where copies survive" has no line for a film laboratory, for an award collection, or for an archive that has the film under an export title.
- `media/film-and-tv.md`: the one example for foreign broadcasters is Nigeria in 2013.
  Nigeria (1984), Cyprus (1984), Hong Kong (1991) and Dubai (1991) also returned *Doctor Who* episodes.
- `techniques/foreign-language.md`: it has nothing on Arabic, Persian, Hebrew, Thai or the scripts of India.
  Three facts have evidence here: mixed Arabic and Persian letters on Aparat, the Buddhist year in Thai titles, and Hindi titles in Latin letters.
- `techniques/foreign-language.md`: the table of old encodings has no line for Arabic, Hebrew, Turkish or Thai.
  I did not check which encodings the old pages use.
- `sources/wikis.md`: it does not say that the Lost Media Wiki API reads only titles by default.
  "Arabic dub" gave 15 results with `srwhat=text`.
- `sources/libraries-and-records.md`: it says to find the paper in the list of the Google News Archive, but it does not say which regions the list covers.
- `SKILL.md`: the table "Where to read" has no row for these four regions.
- `lmt`: I did not use it, so I report no defect.

## Checked and not proposed

- `wavespb.com`, the service of Prasar Bharati: HTTP 403, and I could not see its old programmes.
- The page of the Prasar Bharati Archives: HTTP 200, but I saw no searchable catalogue.
- The Thai Film Archive, `fapot.or.th`: HTTP 200, with pages to watch films, but I did not find a catalogue address that works.
- `filmnegara.gov.my`, `finas.gov.my`, `gbcghanaonline.com`: no answer.
- `sinematek.id`, `nfvsa.gov.za`, `pfa.fdcp.ph`, `trtarsiv.com`: the host name has no DNS answer.
- `springbokradio.com`: the domain is for sale.
- `sinematikyesilcam.com`: HTTP 526.
- `pinoyexchange.com`: HTTP 530 today, but 9 of 83 found Filipino articles cite it, so its archived copies have value.
- `nta.ng` and `kbc.co.ke`: live news sites, with no old programmes on the front page.
- `sourehcinema.com` (Iranian film site): HTTP 200, but I did not check its database.
- `dublaj.fandom.com/tr`: a Turkish dub wiki with 153 articles, weaker than RS26.
- `spacetoon.fandom.com`: a fan wiki of the channel with 371 articles, and not a list of lost media.
- Dailymotion for Africa: the searches for Nigeria and South Africa gave almost only news.

## Not found, and refusals

- No lost media wiki for Indonesia, Malaysia, Thailand, Vietnam, India, Iran, Israel or an African country.
  I tried about 45 possible Fandom addresses through the API, so a wiki with an unusual name can still exist.
- The Lost Media Wiki has no article text with "Doordarshan", "Pakistan Television", "TVRI" or "Malay dub".
- Arctic Shift was down (HTTP 500, "Technical difficulties"), so I did not check any regional subreddit.
- WebSearch: the shared limit of 200 searches was used up.
  A later search on India gave RS46.
  The searches on lost films of Indonesia and Pakistan, and on the communities of Malaysia and Israel, did not run.
- Google Books API: HTTP 429, because the limit for requests with no key is 0 for each day.
- Wikipedia API: HTTP 429 after fast requests, and it worked with a pause of 12 s.
- HTTP 403: `asianfilmarchive.org`, `nli.org.il` (newspapers), `kan.org.il`, `khastara.perpusnas.go.id`, `tvsa.co.za`, `eastman.org`, `entertainment.inquirer.net`, and the catalogue of the University of Georgia.
- HTTP 403 with a challenge, markets: `carousell.sg`, `carousell.ph`, `carousell.com.my`, `sahibinden.com`, `nadirkitap.com`, `jiji.ng`.
  Give these links to the user.
- HTTP 202 with an empty page: `eresources.nlb.gov.sg`, `nas.gov.sg`, `eap.bl.uk`.
- A "Client Challenge" page: the South Asia Open Archives on `jstor.org`.
- HTTP 503: `pakmag.net` (Pakistani film database).
- Connection errors: `olx.in`, `tokopedia.com`, `izlesene.com`.
  Certificate errors: `arkib.gov.my`, `bfa.gov.bd`, `cumhuriyetarsivi.com`.
- I did not try a refused address through another route.
