# 2026-12-21: research on avenues, real finds

A research report for the full pass over the skill, from an agent that the build started.
The maintainer decides which candidates go into the skill.

## What I read

- The skill: `SKILL.md`, the section list of each reference file, and all of `sources/lost-media-community.md`, `sources/file-hosts-and-torrents.md`, `sources/marketplaces.md`, `techniques/contacts.md`, `media/film-and-tv.md`, `media/music-and-audio.md` and `media/commercials-and-bumpers.md`.
  I also read parts of the files for wikis, records, games, Japan, China, Russia and Latin America.
- The Lost Media Wiki API: the wikitext of all 1,434 articles in `Category:Found media`, in 29 requests.
  I read the availability or discovery sections of about 110 articles, and a random sample of 45 articles in short form.
- The Wikipedia API: the articles of 18 found works.
- News and archive pages: the Library of Congress blog, the University of Maryland, RTÉ, O Povo, Qué!, British Comedy Guide, Arsenal, Film is Fabulous!, The Radio Circle.
- A French master thesis on lost media (enssib, 2025), in part.
- I used no `lmt` command.
  The shared budget of the built-in web search ended, and the tool then did not permit a search from the shell.

## The finds

"LMW" is the page number of an article of the Lost Media Wiki.
I read each one through the wiki API, where `action=query&pageids=<number>` gives it: `https://lostmediawiki.com/w/api.php`.
"WP" is `https://en.wikipedia.org/wiki/<title>`, read through its API.
The last column gives the main route only: yes, thin or no.

| No. | Media (type, region, year) | Found | Route that found it | Evidence | In the skill? |
| --- | --- | --- | --- | --- | --- |
| 1 | *Doctor Who*, nine episodes (TV, UK, 1967-68) | 2013 | A programme recovery company searched stations abroad: a relay station in Jos, Nigeria | WP Doctor_Who_missing_episodes | yes, film-and-tv |
| 2 | *The Cave of the Silken Web* (film, China, 1927) | 2011 | The National Library of Norway inspected about 9,000 reels, and one was the Norwegian release print | WP The_Cave_of_the_Silken_Web_(1927_film) | thin, film-and-tv |
| 3 | *Metropolis*, long version (film, Germany, 1927) | 2008 | Museo del Cine, Buenos Aires: a copy of the print of an Argentine distributor | WP Metropolis_(1927_film) | thin, film-and-tv |
| 4 | *Zamboanga* (film, Philippines, 1937) | early 2000s | A researcher found a print, which came from Finland, in the Library of Congress | WP Zamboanga_(film) | no |
| 5 | *Amazonas, o Maior Rio do Mundo* (film, Brazil, 1918-20) | 2023 | The Czech film archive had it, catalogued as an American film of 1925 | LMW 83302 | no |
| 6 | *Sherlock Holmes* (film, US, 1916) | 2014 | Cinémathèque française: mixed with other Holmes items and labelled wrongly | WP Sherlock_Holmes_(1916_film) | no |
| 7 | *The Heart of Lincoln* (film, US, 1922) | 2024 | An intern found it in the basement of a stock-footage library, in 10,000 films from a school supplier | WP The_Heart_of_Lincoln | no |
| 8 | *Shaihu Umar* (film, Nigeria, 1976) | 2016 | Negatives and prints were in the archive of the Nigerian Film Corporation | `https://www.arsenal-berlin.de/en/news/shaihu-umar-2/` | thin, contacts |
| 9 | *Chasing Two Hares*, Ukrainian version (film, 1961) | 2013 | A regional film store in Mariupol had the version that the centre did not have | LMW 80375 | no |
| 10 | *Khraniteli* (TV, USSR, 1991) | 2021 | The successor of the station found it in its own archive | LMW 40842 | yes, contacts |
| 11 | *Golgo 13* (anime, Japan, 1971) | 2023 | A warehouse of the production company TBS Sparkle | LMW 101405 | thin, contacts |
| 12 | American *Sailor Moon* pilot (TV, US, 1994) | 2022 | The Library of Congress had a copy; a searcher asked for access, and the producer gave permission | LMW 333 | no |
| 13 | *Dream On The Run* (TV film, Canada, 1977) | 2023 | Library and Archives Canada had it; the rights owner agreed to a copy (15 months) | LMW 51358 | thin, contacts |
| 14 | *Raggedy Ann* (stage musical, US, 1985-86) | 2021 | The New York State Archives had two tapes; the group paid for the transfer | LMW 12607 | thin, contacts |
| 15 | *Doctor Who*, two episodes (TV, UK, 1965) | 2026 | The collection of a dead collector, through the trust Film is Fabulous! | WP Doctor_Who_missing_episodes | thin, film-and-tv |
| 16 | *Late Night Horror*, one episode (TV, UK, 1968) | 2026 | A projectionist examined a collection before its destruction, and read the label of a can | `https://www.que.es/2026/06/07/pelicula-vampiros-perdida-1968-bbc/` | thin, film-and-tv |
| 17 | *Dinosaurs Against Cosmic Men* (film, Taiwan, 1969) | 2025 | An Indonesian collector had a Betamax tape with the English dub, and sold a copy | LMW 98983 | thin, dubbing |
| 18 | *The Passion of Joan of Arc*, first cut (film, France, 1928) | 1981 | A closet of a hospital in Norway, in the package that its director got in 1928 | WP The_Passion_of_Joan_of_Arc | no |
| 19 | *Gugusse et l'Automate* (film, France, 1897) | 2025 | The great-grandson of a travelling showman gave the family reels to the Library of Congress | `https://blogs.loc.gov/loc/2026/02/lost-19th-century-film-by-melies-discovered-at-the-library/` | no |
| 20 | *Roy del Espacio* (animated film, Mexico, 1983) | 2021, out 2026 | Wiki users confirmed that the Cineteca Nacional had the negatives; the daughter of the maker gave a label the rights | LMW 25202 | thin, contacts |
| 21 | *Aquarius no Senshi-tachi* (song, Japan, 1991) | 2026 | Local reporters, radio and theatre people led to the widow of the composer, who searched the home | LMW 110200 | no |
| 22 | *Feels Like A Wish* (song, Brazil, 1989) | 2023 | The mix engineer had possibly the only full tape; the producer did not give it | LMW 77476 | no (the role) |
| 23 | *Subways Of Your Mind* (song, Germany, 1984-85) | 2024 | An article in a digital newspaper archive named the band, and a member had the recording | LMW 89648 | thin, contacts |
| 24 | *Ready 'n' Steady* (song, US, 1979) | 2016 | A copyright registration gave the co-author, and he had the recording | WP Ready_%27n%27_Steady | thin, libraries-and-records |
| 25 | *Chute* (TV, UK, 2007) | 2016-17 | Seven episodes were on the site of the host; the dubbing mixer led to the others | LMW 8432 | yes, contacts |
| 26 | *The Day the Clown Cried*, workprint (film, 1972) | 2025 | A Swedish actor secretly made a copy when he worked at Europafilm in 1980; it was sold, and is not public | WP The_Day_the_Clown_Cried | thin, film-and-tv |
| 27 | *Cosmic Cowboys*, English dub (TV, France, 2004) | 2025 | All of it was on Bilibili from 2017, with Chinese subtitles | LMW 66256 | thin, china-and-korea |
| 28 | *Uncle Niou's Great Adventure* (film, Taiwan, 1982) | 2025 | A Russian dub on VK, and then the original | LMW 105227 | yes, dubbing |
| 29 | *Liigub? Liigub!* (short film, Estonia, 1977) | 2024 | It was on Arkaader, the site of the Estonian film heritage | LMW 83628 | no |
| 30 | *Joe Ball's World* (game, Spain, 1994) | 2024 | It was on the Russian site old-games.ru from 2019 | LMW 15538 | no |
| 31 | *O parádivé Sally* (short film, Czechoslovakia, 1976) | 2017 | A synopsis in WorldCat gave the title, and the owner had it on YouTube | LMW 892 | yes, libraries-and-records |
| 32 | *Ellen's Acres* (TV, US, 2006-07) | 2025 | Amazon Prime in the UK had the full series | LMW 87323 | thin, `SKILL.md` |
| 33 | *Chess of the Wind* (film, Iran, 1976) | 2014 | The children of the director found the cans in a Tehran junk shop, for sale as decoration | WP Chess_of_the_Wind | no |
| 34 | *Empress Chung* (animated film, Korea, 2005) | 2025 | Copies for Japanese and English-speaking distributors were for sale on Yahoo Japan | LMW 28668 | thin, marketplaces |
| 35 | *Qiqihao Cruiser* (puppet TV, China, 1987) | 2025 | A purchase on Xianyu, the Chinese second-hand market | LMW 70568 | no |
| 36 | *Hoodwinked!*, first voice cast (US, 2004) | 2026 | A DVD-R of a story reel, 75 cents in a thrift store | LMW 435 | no |
| 37 | *Kurikuri Golf* (phone game, Japan, 2007) | 2026 | A group got an old phone that still held the game | LMW 50587 | no |
| 38 | *Ik Ben Een Gummiber* (German song on a Dutch album, 2008) | 2023 | The library catalogue Muziekweb gave the album, and a Dutch user bought it | LMW 100195 | thin, marketplaces |
| 39 | *El Chavo del Ocho*, one episode (TV, Mexico, 1974) | 2025 | A 1982 home tape from a family in Bucaramanga, Colombia | `https://www.opovo.com.br/divirtase/2025/02/10/lost-media-episodio-do-chaves-e-encontrado-por-fa-apos-50-anos.html` | yes, latin-america |
| 40 | *Moi Renart* (TV, France, 1986) | early 2010s | A fan who taped all of it wrote to the person who uploaded the other episodes | LMW 65452 | yes, contacts |
| 41 | *Hancock's Half Hour*, "A Visit to Swansea" (radio, UK, 1950s) | 2023 | A recording off the air, which a member of The Radio Circle found | WP Hancock%27s_Half_Hour | no (radio) |
| 42 | *Witch's Lunch Box Factory* (commercial, Japan, 2001) | 2022 | The owner of a recording came into the 5ch thread | LMW 63419 | thin, japan |
| 43 | *41200* (song, Czech Republic, 1997) | 2026 | A reader of the wiki article had the MP3 from Uloz.to, from about 2023 | LMW 91468 | no |
| 44 | *Spider-Man 2: Enter Electro*, web video (US, 2001) | 2025 | A reader of the wiki article found his download of 2001 on an old hard drive | LMW 69617 | no |
| 45 | Sumitomo Life, *Wallace & Gromit* (commercial, Japan, 2000-01) | 2022 | An anonymous person with a DVD sent an e-mail to the founder of the wiki | LMW 386 | no |
| 46 | *El Fin del Tiempo* (arcade game, Spain, 1981) | 2015 or later | The owner asked a forum for help with a repair, and did not know that the machine was unique | LMW 48517 | no |
| 47 | *The Burning*, songs (film music, US, 1981) | 2025 | The shared folder of a SoulSeek user | LMW 488 | yes, file-hosts-and-torrents |
| 48 | *Uncle Slam* (iOS game, US, 2011) | 2023 | The Wayback Machine had copies of apps from Apple's TestFlight server | LMW 52875 | no |
| 49 | *Ulterior Motives*, "Everyone Knows That" (song, US, 1985) | 2024 | A rights registry gave the names; the film credits of the composers led to an adult film with the song | WP Ulterior_Motives_(song) | no |
| 50 | "VOT FOR D CHAMMP" (political jingle, Philippines, 2001) | 2026 | It was in the breaks of a recording of *Miss Universe 2001* | LMW 89024 | yes, commercials-and-bumpers |

33 finds are of works from outside the US and the UK.
Small finds, which I know only from a community source: 13, 14, 17, 21, 22, 25, 27 to 30, 35, 37, 38, 40 and 42 to 48.

## The count of the routes

Each find has one main route, so the main count adds up to 50.

| Main route | Finds | Count | Weight in the skill |
| --- | --- | --- | --- |
| The holding of an archive, a library, a broadcaster or a company | 1-14, 20 | 15 | Medium: contacts and film-and-tv, but no word on wrong labels, on the Library of Congress for TV, or on foreign film archives as a list to search |
| People who made it, showed it or worked on it, and their families | 19, 21-26 | 7 | High for the crew, none for the family |
| A purchase, second-hand | 33-38 | 6 | Medium: one file, about online listings only |
| Already online, but nobody noticed | 27-32 | 6 | Medium: spread over the files, with no rule to do it again on foreign sites |
| The holder came forward | 42-46 | 5 | Low: the posts file has the form of a post, not this effect |
| A private collection or a forgotten store | 15-18 | 4 | Low: "film collectors" in one table |
| A home recording from a viewer or a listener | 39-41 | 3 | High for TV, none for UK radio |
| Peer-to-peer or an archived server | 47-48 | 2 | High |
| Inside another work or recording | 49-50 | 2 | High for commercials, low for songs |
| Total | | 50 | |

Helping routes, which are a separate count, and one find can have more than one:

| Helping route | Finds | Count |
| --- | --- | --- |
| The copy was in a country, or on a site of a country, that is not the origin | 1-6, 17-19, 27, 28, 30, 32, 34, 39 | 15 |
| A searcher asked a person or an institution directly | 12, 13, 14, 17, 20, 21, 22, 23, 24, 25 | 10 |
| A rights registry or a copyright record gave names or proof | 21, 24, 49 | 3 |
| The catalogue or the label was wrong | 5, 6 | 2 |
| A library catalogue gave the title or the edition | 31, 38 | 2 |
| A newspaper archive gave the name | 23 | 1 |

Limits of this count:

- I selected the finds for variety, so the table is not a random sample, and it has more archive finds than the wiki has.
- A find means here that somebody located a copy, also when the public cannot see it yet, as in find 26.
- In the find sentences of all 1,434 wiki articles, a keyword scan gives tapes or home recordings in 253 articles, a contact in 81, and an auction or a thrift store in 44.
  YouTube is in 711, but usually only as the place of the upload.
- Most wiki articles say only "user X uploaded it", so the real route stays unknown.

## Candidates

"Table n" is a find in the table above.

| ID | Avenue | What it gives that the skill does not | Evidence | Live check | Fits | Old skill |
| --- | --- | --- | --- | --- | --- | --- |
| RF1 | Library of Congress, moving image holdings (high) | Copyright deposits of US TV films, series and pilots. The Library itself says that it holds six titles from a lost media list. Anyone can view them on site, and staff answer questions. | `https://blogs.loc.gov/now-see-hear/2023/09/lost-and-found-at-the-library-of-congress/`; table 4, 12; LMW 60554 | 2026-12-21: blog read; `catalog.loc.gov` HTTP 403 challenge, so the user searches it | `media/film-and-tv.md` | yes, for other uses |
| RF2 | The rights registries of music (high) | SOCAN, GEMA, JASRAC, BMI, ASCAP and SACEM give the writers of a title. They also prove that an unreleased song exists. Then go to the writers and to their film credits. | `https://en.wikipedia.org/wiki/Ulterior_Motives_(song)` (SOCAN); LMW 110200 (JASRAC) | 2026-12-21: SOCAN, GEMA, BMI and J-WID pages 200; ASCAP and SACEM 403 | `media/music-and-audio.md` | no |
| RF3 | The family of a dead maker (high) | When a maker is dead, go to the widow, the children or the grandchildren. They can have the only tape, or the rights that a release needs. Local reporters and former colleagues can pass on the request. | Table 19, 21 (the copy), 20 (the rights), 33 (they searched) | Sources read 2026-12-21 | `techniques/contacts.md` | no |
| RF4 | Wrong labels in an archive (high) | A "not held" answer can come from a wrong title, year or country. Search the release title of the archive's own country, the format and the years around it, and ask for unidentified reels. | Table 5, 6; LMW 60554 (the Library of Congress had the *StarStorm* pilot labelled as a trailer) | Sources read 2026-12-21 | `techniques/contacts.md` | no |
| RF5 | Repeat the search on foreign video sites (high) | English or original audio can stay unnoticed for years on Bilibili, VK or a Russian game site, below a local title. Search the local title of each country that bought it, and do it again each year. | Table 27 (8 years), 28, 30 (5 years) | Sources read 2026-12-21 | `regions/dubbing.md` | yes, the sites only |
| RF6 | A sales list of the distributor (high) | Gaumont had a PDF "sales to date" with the countries and channels that bought *Cosmic Cowboys*. An archived copy tells which countries to search. | LMW 66256, with the archived PDF address of `gaumontanimation.com` | 2026-12-21: the archived PDF did not answer in 60 s; read in the wiki article only | `regions/dubbing.md` | no |
| RF7 | A public article that lists the missing parts (high) | An exact public record of what is missing makes a holder come forward: 41200, the Spider-Man video and two NetNobody songs came from readers of the article. So list the exact missing parts and give a contact route. | LMW 91468, 69617, 39393; table 45 | Sources read 2026-12-21 | `techniques/public-posts.md` | no |
| RF8 | Film is Fabulous!, `filmisfabulous.org.uk` (high) | A UK trust that works with film collectors and their families. It recovered *Doctor Who* and other TV episodes and a silent film. It is the contact for a UK collection after a death. | The site; table 15 | 2026-12-21: 200, text read | `media/film-and-tv.md` | no |
| RF9 | The Radio Circle, `radiocircle.org.uk` (high) | A UK group that gets reel collections and looks for missing BBC radio. It has listings that are not on BBC Genome, takes most tape formats, and passes TV finds to partners. | The site; table 41 | 2026-12-21: 200, text read | `media/music-and-audio.md` | no |
| RF10 | Post-production sound staff (medium) | The mix engineer and the dubbing mixer keep tapes when the producer does not. The skill names art, effects and music, and not these roles. | LMW 77476, 8432 | Sources read 2026-12-21 | `techniques/contacts.md` | no |
| RF11 | Order a copy from a national archive (medium) | The full route: the archive has it, the searcher gets written permission of the rights owner, then the copy comes. It took 15 months in Canada. A group can share the transfer cost. | LMW 51358, 12607 | LAC catalogue 403; the order page redirects and I did not see its text | `techniques/contacts.md` | no |
| RF12 | Streaming services of another country (medium) | A series that is lost at home can be on Prime in the UK or in France. Search by country, and not only in the user's own country. | LMW 87323 (UK), 3510 (*Shtoing Circus*, France, 2020) | The service pages are not checked, because each service shows its list by country and to its users | `sources/video-sites.md` | no |
| RF13 | Xianyu, `goofish.com` (medium) | The Chinese second-hand market, where Chinese searchers buy tapes and files. The skill has no Chinese market. A purchase needs the user. | LMW 70568 | 2026-12-21: 200, title "闲鱼" | `regions/china-and-korea.md` | no |
| RF14 | Lost media wikis in Chinese and Japanese (medium) | `lostmedia.wikidot.com` (失传媒体中文维基) and `w.atwiki.jp/lostmediatranslation` hold local cases and discussion that the English wiki does not have. | Links in LMW 70568 and 110200 | 2026-12-21: both 200 | `sources/lost-media-community.md` | no |
| RF15 | National film heritage sites (medium) | Archives put full films online with little publicity: Arkaader (`arkaader.ee`) for Estonia, and the Projeto Nitratos of the Cinemateca Brasileira (`vivacinemateca.org.br/nitratos/`). | LMW 83628, 83524 | 2026-12-21: both 200 | `regions/europe.md`, `regions/latin-america.md` | no |
| RF16 | Old phones, and Keitai Archive (medium) | Japanese phone games survive only on a phone that still holds them. `keitaiarchive.org` collects dumps and has a launcher, so search it, and look for the correct phone model on sale. | LMW 50587; the page `keitaiarchive.org/downloads.html` | 2026-12-21: 200 | `media/games-and-web.md` | no |
| RF17 | Old game sites of Spain and Russia (medium) | `computeremuzone.com` (Spanish games), `recreativas.org` (Spanish arcade machines) and `old-games.ru` hold files, scans and forum threads on small European games. | LMW 15538, 48517 | 2026-12-21: all three 200 | `media/games-and-web.md` | no |
| RF18 | Copies for distributors (medium) | Search for the copy that went to a foreign distributor or to the press, and not only for a retail release. The incomplete copy of one country can complete that of another. | Table 34, 36 | Sources read 2026-12-21 | `sources/marketplaces.md` | no |
| RF19 | University holdings (medium) | The student newspaper archive of Villanova had strips of *Igdoof*; a research repository had the student film *Election Cycle*; a library loan gave Disney school tapes. Search the site of the university of the maker. | LMW 40086, 10347, 20317 | `aura.american.edu` gave 202 with no text; nobody opened the sites of the other two, because the wiki articles are the evidence | `sources/libraries-and-records.md` | no |
| RF20 | Credits of the composer (medium) | An unknown song with a short clip can be in the background of a cheap film, also an adult film. When a similar song has a credit, read all film credits of its writers. Adult titles need a warning to the user. | `https://en.wikipedia.org/wiki/Ulterior_Motives_(song)` | Read 2026-12-21 | `techniques/identifying-media.md` | no |
| RF21 | Stock-footage and school-film libraries (low) | They bought old collections and have no full catalogue. Historic Films (`historicfilms.com`) had a lost Ford film, and A/V Geeks had the English dub of *Sally*. | `https://en.wikipedia.org/wiki/The_Heart_of_Lincoln`; LMW 892 | 2026-12-21: `historicfilms.com` 200; `avgeeks.com` 403 | `techniques/contacts.md` | no |
| RF22 | Read the found articles of the same kind in bulk (low) | `generator=categorymembers` with `prop=revisions` gives 50 full articles in each request. An agent can read how each find of one country or medium happened, and copy the route. | The API, `https://lostmediawiki.com/w/api.php` | 2026-12-21: 1,434 articles in 29 requests | `sources/wikis.md` | no |

## What the skill has too thin or wrong

- `sources/lost-media-community.md` says that Arctic Shift gives HTTP 530 when it is down.
  On 2026-12-21, during my work, its API gave HTTP 404 for the lines of the skill, and later HTTP 500 with "Technical difficulties".
  An agent can read the 404 as a wrong address, so the trap must name these codes too.
  The skill has no second route to Reddit for such a day, other than to give the link to the user.
- `techniques/contacts.md` has no line about a person who is dead.
  In finds 19, 20 and 21 the family gave the copy or the rights, and a search of the skill for "widow", "daughter" and "estate" gives nothing.
- `media/film-and-tv.md` does not name the Library of Congress as a holder of TV and film.
  The skill names it only in `media/print.md` and `sources/wikis.md`.
- `media/music-and-audio.md` names no rights registry.
- `media/music-and-audio.md` covers airchecks of the United States only.
  British radio, where home recordings are the main source of finds, is missing.
- `sources/marketplaces.md` covers online listings only.
  Finds 33 and 36 came from a junk shop and a thrift store, which only a person can visit, so this is a step for the user.
- `sources/file-hosts-and-torrents.md` correctly says that Uloz.to is closed.
  Find 43 adds a route: a person who downloaded from Uloz.to before it closed can still have the file, so ask for it by its file name.
- `techniques/preservation-and-copyright.md` has no example of a holder who sets conditions.
  In the case of *Uncle Walt* (an article of the Lost Media Wiki), the owner of a print waited months for an agreement on a release.

## Checked and not proposed

- Apple TestFlight copies in the Wayback Machine (find 48): the article says that Apple made the archive exclude the links, so the route is closed.
- `mults.info` and `animator.ru`: they helped to find the Soviet cartoon *Heart* (LMW 81131), and both answer with 200.
  I did not check what the first one is allowed to show, so I give it only as a fact.
- The purchase history of an app store: the Hatsune Miku app of Domino's came back this way (LMW 32396), but `media/games-and-web.md` has this route.
- Museums for computers: the HomeComputerMuseum in Helmond gave the Burger King CD-i disc (LMW 38610).
  One find is thin evidence for a rule.
- Leaks: a group leak gave the *Kirby Family* sewing game, and private trackers gave some works.
  These are facts of how finds happen, with a legal risk, and I give no route.
- IRC: *What's Wrong with Ruth?*
  came from an IRC channel (LMW 64223).
  The article gives no name of the channel, so nobody can repeat it.
- An owner of a video index can have the file itself: LMW 51345.
  It is one case, and the request is a private message.

## Not found, and refusals

- Arctic Shift: HTTP 404, then 500, on 2026-12-21, so I have no find from the Found flair of r/lostmedia.
  This part of the task is not done.
- HTTP 403: `washingtontimes.com`, `doctorwho.tv`, `loc.gov` (the page of the Moving Image Research Center), `catalog.loc.gov`, `ascap.com`, `repertoire.sacem.fr`, `avgeeks.com`, `watzatsong.com`, `rusneb.ru`, and the catalogue of Library and Archives Canada.
  I did not try these addresses again through another route.
- `theregister.com` sent the reader to a payment host for robots, and I did not follow it.
- No answer or a connection error: `npr.org`, `itv.com`, `muziekweb.nl` and `redump.org`.
  So the present state of Muziekweb is not checked.
- Wikipedia refused some requests with "too many requests" after about six articles at a pause of 2 s.
- The built-in web search stopped at the shared limit of 200 searches.
  So I did not check the FIAF database of film holdings, the order rules of Library and Archives Canada, or the loan rules of Muziekweb.
- I found no documented find through the FCC or CRTC records, and none through a trademark or a patent record.
  This is not proof that there is none, because I did not search for it in detail.
- For find 41, the sources differ: Wikipedia says only that it is a copy off the air, and a search result says that it was in a box of old reels.
