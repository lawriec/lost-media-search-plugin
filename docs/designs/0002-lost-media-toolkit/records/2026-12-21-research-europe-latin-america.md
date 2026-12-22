# 2026-12-21: research on avenues, Europe (without the UK) and Latin America

A research report for the full pass over the skill, from an agent that the build started.
The maintainer decides which candidates go into the skill.

## What I read

- The skill: `SKILL.md`, `regions/europe.md`, `regions/latin-america.md`, `regions/dubbing.md`, `techniques/foreign-language.md`, `sources/lost-media-community.md`, `sources/marketplaces.md`, and `sources/libraries-and-records.md` to the section on patents.
- The old skill: `references/foreign-language-search.md`, and a keyword search in `references/platform-directory.md`.
- Web searches in German, French, Spanish, Portuguese, Italian, Dutch, Danish and Polish, until the budget of the session was empty.
- The API of the Lost Media Wiki, with a text search and 16 full articles that name a European or Latin American source.
- The API of the Spanish wiki (`lostmedia.fandom.com/es`), with its categories, its list of found media and 11 articles.
- The Wikipedia articles "Lost media" in French, Polish, Portuguese and Romanian.
- One live request each to about 450 addresses of archives, newspapers, fan databases and shops.
- The mark of each row gives its value.
- "Live" in the table means a request with a generic client on 2026-12-21.
- "robots" means the `robots.txt` of the site.

## Candidates

### Europe

| ID | Avenue | What it gives that the skill does not | Evidence | Live check | Fits | Old skill |
| --- | --- | --- | --- | --- | --- | --- |
| RE1 | Foreign preview and magazine programmes (Belgium, all of Europe) (high) | A weekly preview programme shows clips of foreign series. It was on film, and film was not wiped. The searcher found the broadcast date in Delpher, read the contents lists of the programme, and sent the broadcaster one exact request. | `nos.nl/l/2400011` (three songs of *Ja zuster, nee zuster*); `vrt.be/vrtnws/nl/2021/05/20/sherlock-holmes-verloren-beelden/` (the BBC *Sherlock Holmes* of 1968) | 200, both read in full | `techniques/foreign-language.md` or `media/film-and-tv.md` | - |
| RE2 | hetarchief.be, Flanders (high) | A catalogue of 2.7 million items of more than 160 organisations, VRT too. It describes tapes that nobody can watch online. It gave the lead to the *Sherlock Holmes* clip of RE1. | The VRT article of RE1 | 200. The result count needs JavaScript. robots refuses ClaudeBot and anthropic-ai, so give the link to the user. | `regions/europe.md` | no |
| RE3 | DR-arkivet, Denmark (high) | The Royal Danish Library opens the DR broadcasts to all, now from 1950 to 2024. The search reads title, channel, time and description, and takes `?` and `*`. | `kb.dk/en/find-materials/systems-and-services/dr-arkivet` | 200, page read | `regions/europe.md` | no |
| RE4 | Danish broadcast schedules and tape orders (medium) | Mediestream lists broadcasts from 2006. For older ones, the library has printed schedules (DR1 from 1964, TV2 and TV3 from 1988). A registered user orders one TV programme by channel, title, date and hour, and the library puts it in Mediestream. | `kb.dk/en/find-materials/guides/how-find-danish-radio-and-tv-programmes` | 200, page read | `regions/europe.md` | no |
| RE5 | Radiocorriere TV, Italy (high) | Each issue of the weekly RAI magazine from 1925 to 1995, with all the schedules, a search and a PDF for each issue. It dates an Italian broadcast or dub. | `http://www.radiocorriere.teche.rai.it/` | 200 with `http` only; `https` gives no answer. One issue of 1979 is a PDF of 21 MB (header only). | `regions/europe.md` | no |
| RE6 | The API of the National Library of Norway (high) | Full-text search in Norwegian newspapers with no key. Norwegian papers name programmes of Swedish TV too: "Trazan Apansson" gives 3,300 hits. The field `accessInfo` tells who can read the page. | `https://api.nb.no/catalog/v1/items?q=%22Trazan%20Apansson%22&filter=mediatype:aviser&size=3` | 200, JSON; three hits had the access value EVERYWHERE | `regions/europe.md` | no |
| RE7 | Svensk mediedatabas also lists a copy that survives (medium) | The skill uses SMDB for the date only. SVT erased *Trazan Apansson: Julens konung*. The one known copy, of the second of nine episodes, is a private Betamax recording by the wiki article, which cites an SMDB record. The record gives the archive number and the digital format, but it does not say that the source is a home recording. | Lost Media Wiki, article "Trazan Apansson - Julens konung"; `smdb.kb.se/catalog/id/001428150` | 200, record read. robots allows only `/catalog/id/` and `/catalog/info/`, so the user does the search. | `regions/europe.md` | no |
| RE8 | The estate of a technician or a writer (high) | In 2024, Beeld & Geluid found four lost episodes of *Hamelen* in the archive of a technician. The tapes were home recordings of the writer, on the Akai VT100 format. A copy to VHS in the 1980s had left out four episodes. | `nos.nl/l/2519740` | 200, read | `techniques/contacts.md` | - |
| RE9 | Broadcaster copy services, and their end (high) | A private person could buy a copy of a programme. WDR has a page that sells copies, back to the 1950s. ZDF announced the end of its service in October 2025, and BR, SWR, SR, NDR and hr stopped before it. So do not plan with an old address. | `wdr-mediagroup.com/en/business-segments/recordings-and-archive-service/recording-service-for-private-use`; `wunschliste.de/tvnews/914333` (from a search result only) | WDR 200, read. Wunschliste gives an empty answer (202). | `techniques/contacts.md` | no |
| RE10 | Local markets that answer a plain client (high) | The skill names mostly the markets that refuse. These gave real VHS listings with titles: the table after this one gives the search addresses. | The table "Markets" | 200, listings read | `sources/marketplaces.md` | no |
| RE11 | Dubbingpedia, Poland (high) | The Polish dub database, which `regions/dubbing.md` does not have: more than 20,000 articles with cast, studio, director and TV station. It is a MediaWiki, so its API works: `https://dubbingpedia.pl/w/api.php`. | The statistics of the API | 200, JSON; robots allows all | `regions/dubbing.md` | no |
| RE12 | ISzDb and Magyarszinkron, Hungary (medium) | The Hungarian dub database `iszdb.hu` has voices, crew, studios and roles. It shows only cinema films at this time, and says that series come later. `magyarszinkron.hu` is a second site. | `iszdb.hu` | 200. robots of `iszdb.hu` refuses all except Google, so give the link to the user. | `regions/dubbing.md` | no |
| RE13 | Full TV schedules of Germany, typed by fans (medium) | `retro-media-tv.de/tvp/` has complete schedules of selected days from 1952 to 1999, with ARD, ZDF, the third channels, DDR 1 and 2, ORF and Swiss TV. It stopped in 2015. It has two systems, so search two times. | `http://retro-media-tv.de/tvp/main.php` | 200, one day of 1999 read | `regions/europe.md` | no |
| RE14 | Zeichentrickserien.de, Germany (medium) | More than 650 episode guides and title lists of cartoon series on German TV, VHS and DVD. It answers a plain client, and Fernsehserien.de does not. | `zeichentrickserien.de` | 200, read | `regions/dubbing.md` | no |
| RE15 | ARD Hörspieldatenbank (medium) | Content, production and broadcast data of German radio plays, with the collections of the Weimar and GDR radio, and notes on surviving recordings. A filter shows only the plays that a person can hear. | `hoerspiele.dra.de` | 200, read | `media/music-and-audio.md` | no |
| RE16 | Italia Taglia, Italy (medium) | The database of Italian film censorship: about 30,000 titles from 1913 to 1943, and a second part from 1944 to 2000. It includes foreign films, shorts, newsreels and advertisements. It proves an Italian release. | `italiataglia.it/bancadati` | 200, read | `regions/europe.md` | no |
| RE17 | ICAA film database, Spain (medium) | The official list of films rated in Spain, with a search for the title, the director and the company. It proves a Spanish release of a foreign film. | `sede.mcu.gob.es/CatalogoICAA/` | 200, search form read | `regions/europe.md` | no |
| RE18 | Brinca Brincando, Portugal (medium) | Portuguese TV, mostly for children: national and foreign series, magazines, a chronology and a press section, with a VHS channel as partner. | `brincabrincando.com` | 200, read | `regions/europe.md` | no |
| RE19 | Diário de Lisboa, Portugal, 1921 to 1990 (medium) | A national newspaper, complete online, at the Casa Comum. I did not confirm its TV listings. | `http://casacomum.org/cc/diario_de_lisboa/` | 200, year list read. robots names AI agents, Claude-User too, so give the link to the user. | `regions/europe.md` | no |
| RE20 | Swiss and Luxembourg papers for the TV of the neighbours (medium) | `letempsarchives.ch` has three papers of French Switzerland. `eluxemburgensia.lu` has the Luxembourg papers, and the library gives an API and open data. That they list French and German channels is probable, but not checked. | `letempsarchives.ch`; `data.bnl.lu/data/historical-newspapers/` | 200. robots of `letempsarchives.ch` refuses all pages but the home page. | `regions/europe.md` | no |
| RE21 | INAthèque episode names (medium) | The INA catalogue gave episode names of the lost series *Kartapus*, and *Le Monde* gave the working title. The skill has the catalogue, but not this use. | Lost Media Wiki, article "Kartapus" | `inatheque.ina.fr` 200 | `regions/europe.md` | no |
| RE22 | Télé 70, France (medium) | A closed blog that stays online, with first broadcast date, channel, cast and story of French TV plays and series of 1970 to 1979. | `tele70.com` | 200, read | `regions/europe.md` | no |
| RE23 | NAVA, Hungary (medium) | The national audiovisual archive: free programmes for each channel, news of 1988 to 1997 and 2001 to 2005, and an advanced search. Other programmes need a "NAVA-pont". | `nava.hu` | 200, menu read | `regions/europe.md` | no |
| RE24 | Archive sections of more broadcasters and film archives (medium) | ERT (Greece, `archive.ert.gr`), RTÉ (`rte.ie/archives`), IFI (`ifiarchiveplayer.ie`), STVR (Slovakia, `stvr.sk/televizia/archiv`), LRT (Lithuania, `lrt.lt/mediateka`), RTS (`rts.ch/archives`), RSI (`rsi.ch/archivi`), ORF (`on.orf.at/archiv`), Sonuma (Belgium in French), ARD Retro. | The pages themselves | 200 for each | `regions/europe.md` | no |
| RE25 | The Eurovision appeal of the EBU (medium) | In April 2026, the EBU asked the public for the contests of 1956 and 1964, and home recordings too. Yle in Finland had a clip of 1964 that the host did not have. An appeal is a contact that wants material. | `eurovision.com/newsroom/release/ebu-launches-hunt-for-missing-eurovision-song-contests/` (from a search result only) | `ebu.ch` gives a Cloudflare challenge | `techniques/contacts.md` | no |

### Markets for RE10

Each address gave listings with "VHS" in the title on 2026-12-21.

| Country | Search address | Note |
| --- | --- | --- |
| Poland | `https://www.olx.pl/oferty/q-kaseta-vhs-bajka/` | The skill has only Allegro, which refuses. |
| Portugal | `https://www.olx.pt/ads/q-vhs/`, `https://www.custojusto.pt/portugal/q/vhs` | |
| Netherlands | `https://www.marktplaats.nl/q/vhs+tekenfilm/` | |
| Sweden | `https://www.tradera.com/search?q=vhs%20barn` | |
| Finland | `https://www.tori.fi/recommerce/forsale/search?q=vhs%20lasten`, `https://www.huuto.net/haku?words=vhs+lasten` | |
| Romania | `https://www.okazii.ro/cautare/caseta+vhs.html` | |
| Bulgaria | `https://bazar.bg/obiavi?q=vhs` | Mixed results. |
| Norway | `https://www.finn.no/recommerce/forsale/search?q=vhs%20barne` | robots has rules for AI crawlers. |
| Denmark | `https://www.dba.dk/recommerce/forsale/search?q=vhs%20tegnefilm` | robots has rules for AI crawlers. |
| Czechia | `https://aukro.cz/vysledky-vyhledavani?text=vhs%20poh%C3%A1dky` | robots refuses ClaudeBot, so give the link to the user. |

- `todocoleccion.net` (Spain) and `bazos.cz` (Czechia) answer, but their robots refuses the search address, so give the link to the user.
- `ricardo.ch`, `kupujemprodajem.com`, `osta.ee`, `vatera.hu` and `adverts.ie` refused (HTTP 403).

### Latin America

| ID | Avenue | What it gives that the skill does not | Evidence | Live check | Fits | Old skill |
| --- | --- | --- | --- | --- | --- | --- |
| RE26 | Clips inside interviews in another country (Venezuela) (high) | In October 2026, fans found a scene of a lost *El Chavo* episode in a 1984 interview of an actor on RCTV. Clothes, hair, furniture and a paint mark on a sofa gave the probable date. Televisa did not confirm it. | `record.com.mx/historia/descubren-capitulo-perdido-de-el-chavo-del-8-despues-de-50-anos-gracias-a-una-entrevista-de-quico-2026102016525071276` | 200, read | `media/film-and-tv.md` | - |
| RE27 | Collectors in a third country (Puerto Rico, Colombia) (high) | A collector in Puerto Rico had the Cancún episode of *El Chavo* on VHS (January 2026, about 19 minutes, the start is missing). With the find in Colombia that the skill has, this shows a pattern. | `https://www.elfinanciero.com.mx/entretenimiento/2026/01/07/el-episodio-perdido-de-el-chavo-del-8-en-cancun-esta-es-la-historia-detras-del-fragmento-inedito/` | 200, read | `regions/latin-america.md` | - |
| RE28 | Latin American recordings of European series (high) | The German *Der Hund Bohumil* came back in part from Brazilian VHS recordings of the TV Cultura programme "Glub Glub", and from Israeli recordings. *Peter und Faul* survives online only as TV Cultura recordings. | Lost Media Wiki, articles "Der Hund Bohumil" and "Peter und Faul" | API, both read | `regions/dubbing.md` | - |
| RE29 | The Spanish wiki as a method source (high) | The wiki has 2,886 articles, 353 of them in "Material encontrado" and 359 in "Doblajes perdidos". Read the found articles of the same country first. | `https://lostmedia.fandom.com/es/api.php` | 200, categories read | `regions/latin-america.md` | no |
| RE30 | The censorship file of the Cineteca Nacional, Mexico (high) | The file of the exhibition permit ("expediente") of *Roy del espacio* gave the producer, the voice cast and the number of reels. In 2021, searchers confirmed that the Cineteca keeps the negatives, and a disc came out in September 2026. | The Spanish wiki, article "Roy del espacio" | API, read; `cinetecanacional.net` 200 | `regions/latin-america.md` | no |
| RE31 | El Mundo, Puerto Rico, 1919 to 1990 (high) | A free full-text archive of 24,159 issues, which covers the TV era to 1990. | `gpa.eastview.com/crl/elmundo/` | 200, read. robots refuses all, so give the link to the user. | `regions/latin-america.md` | no |
| RE32 | Teledramaturgia, Brazil (high) | More than 1,000 Brazilian TV dramas of all open channels, closed ones too. Its page on "Projeto Fragmentos" lists 30 incomplete Globo telenovelas on Globoplay (2024 to 2026) with the number of chapters that remain. | `teledramaturgia.observatoriodatv.com.br/projeto-fragmentos/` | 200, read | `regions/latin-america.md` | no |
| RE33 | TV-Pesquisa, PUC-Rio, Brazil (medium) | A free index of 239,773 press articles about Brazilian TV, from 1967 to July 2025. Its form has fields for the year, the channel, the programme, a keyword and the title. | `tv-pesquisa.com.puc-rio.br/principal.asp` | 200, count and form read. The search gave HTTP 500 to three form requests of a script, so the user tries it in a browser. | `regions/latin-america.md` | no |
| RE34 | Chapter summaries in O Globo (medium) | TV Globo wiped *O Amor é Nosso* (1981). The daily summaries in the newspaper identified a fan recording as chapter 69 of 1981-07-15. The recordings came from fans of one singer in the cast. | Lost Media Wiki, article "O Amor é Nosso" | API, read; `oglobo.globo.com/acervo/` 200 | `regions/latin-america.md` | no |
| RE35 | Cinechile and Cineteca Nacional de Chile (medium) | Cinechile is a catalogue of Chilean film with transcribed press articles, and the Cineteca shows films free. A private collector in Santiago had the 1921 cartoon *La transmisión del mando supremo*, found in 2023. | The Spanish wiki, article on that film; `cinechile.cl/archivos-de-prensa/` | 200 for both sites | `regions/latin-america.md` | no |
| RE36 | InfanTv, Brazil (medium) | Children's TV in Brazil: the channels that aired each series, episode lists and dub casts, and the sections "Cadê?" and "Lembra?". | `infantv.com.br/infantv/` | 200, read | `regions/latin-america.md` | no |
| RE37 | Banco de Conteúdos Culturais, Brazil (medium) | Films, posters, photos and film magazines of the Cinemateca Brasileira to view online, with a TV Tupi collection. The skill has only its catalogue. | `bcc.org.br` | 200, read | `regions/latin-america.md` | no |
| RE38 | DiFilm, Argentina (medium) | A commercial Argentine archive. Two wiki articles use its YouTube uploads: a TV promo of 1996 and a newsreel of 1972. | Lost Media Wiki, articles "Cybersix" and "1972 NASCAR Winston Cup Series" | `difilm-argentina.com` 200; on the day of the check, its page had links about a crypto wallet, so use the YouTube uploads. The handle `@archivodifilm` is a different person. | `regions/latin-america.md` | no |
| RE39 | Fan-made TV guide scans, Mexico (medium) | Pages of the *Plaza Sésamo* issue of Tele Guía gave the stories of episodes 85 to 90. Search "teleguía" with the title. | The Spanish wiki, article "Plaza Sésamo" | API, read | `regions/latin-america.md` | no |
| RE40 | Ahira and Anáforas (low) | Free scans of magazines from Argentina (`ahira.com.ar`, with the children's magazine Anteojito) and of publications from Uruguay (`anaforas.fic.edu.uy`). | The sites themselves | 200 for both | `media/print.md` | no |
| RE41 | The archive of Canal 9, Universidad de Chile (medium) | UChileTV, Chilevisión and the Cineteca of the university restore the film of the old university channel: 53 boxes and 30 more boxes of 16 mm film, and 64 cases of 2-inch tape. The first stage covers about 20 hours from 1960 to 1973. It is a contact for Chilean TV, where the skill has no source. | `https://uchile.cl/noticias/242202/uchiletv-y-cineteca-rescatan-el-archivo-historico-de-canal-9` | 200, read | `regions/latin-america.md` | no |

### Terms that the skill does not have

| Language | Term | Source |
| --- | --- | --- |
| French | médias perdus, film perdu | French Wikipedia |
| German | verschollen, Verschollener Film, Mitschnitt (a copy from the air) | German Wikipedia title; WDR and ZDF service names |
| Dutch | verloren gewaand (thought lost), teruggevonden, gewist | NOS and VRT articles |
| Polish | utracone media, zaginiony | Polish Wikipedia; Dubbingpedia titles |
| Italian | Film perduto, palinsesto (schedule), nulla osta (film permit) | Italian Wikipedia title; Radiocorriere; Italia Taglia |
| Hungarian | Elveszett film, szinkron (dub), műsorújság (TV guide) | Hungarian Wikipedia title; ISzDb; NAVA |
| Swedish, Finnish | Förlorad media, Kadonnut media | Wikipedia titles |
| Portuguese (Brazil) | na íntegra (complete), acervo (archive), capítulos restantes | Teledramaturgia |
| Spanish | expediente (permit file), doblaje latino original, redoblaje (a second dub) | The Spanish wiki |

## What the skill has too thin or wrong

- `regions/europe.md` has no Denmark, Norway, Iceland, Ireland, Greece, Hungary, Slovakia, Romania, Bulgaria, Baltic countries or former Yugoslavia.
  Austria has one line and Luxembourg none.
- `regions/latin-america.md` has no source for Chile, Peru, Uruguay, Venezuela, Ecuador, Central America or the Caribbean, and none in the section on newspapers but Brazil and Mexico.
- "A European archive often shows a programme only in its building" is correct.
  But the skill does not say that a person can order a copy or a digitisation (RE4, RE9).
- `regions/europe.md` uses Svensk mediedatabas "to confirm that a broadcast existed".
  It also finds copies (RE7).
- The rule "ask where the programme aired outside its country" needs two more forms: preview programmes (RE1) and interviews with clips (RE26).
- `regions/dubbing.md` has no Polish or Hungarian database (RE11, RE12).
- Both region files give mostly shops that refuse automated readers.
  Ten countries have shops that answer (RE10).
- `sources/wikis.md` gives a title search for the Lost Media Wiki.
  It must also say that this API searches only titles by default.
  Without `srwhat=text`, 11 of my first 12 searches gave 0 results.
- `lmt`: not used, so I report no defect.
  The search limit of the session came first, and its notice forbids a search engine from the shell.

## Checked and not proposed

- No French, German, Italian, Polish, Dutch, Hungarian or Portuguese version of `lostmedia.fandom.com` exists (HTTP 404 for each language that I tried).
- A keyword scan of the Google News Archive list showed almost no Spanish paper of the TV era: *La Opinión* and *El Diario* are from the United States.
  So it probably does not close the gap for Latin America.
- The Digital Library of the Caribbean (`dloc.com`) answers, but I saw only a start page with no content.
- Arcanum (`adt.arcanum.com`, Hungary) refused, so I have no evidence for a row.
- DR Bonanza closed on 2024-03-15.
  Gensyn on DRTV and DR-arkivet replace it.
- `segundamano.mx` closed.
  `teledetodos.es` and `storiaradiotv.it` now show casino text.
  `tvprogramme.net` only points to RE13.
- I read `letempsarchives.ch`, `gpa.eastview.com`, `iszdb.hu`, `hetarchief.be`, `casacomum.org` and `aukro.cz` with a few requests each before I read their `robots.txt`.
  After that, I sent them no more requests.
- `wiki.beeldengeluid.nl` has 21,346 articles on Dutch media and an open API, but its robots refuses all other readers.
  I sent it three API requests before I read that file.
- Yugopapir, Europeana, EUscreen, Filmportal, Danskefilm, Retina Latina and the Museu da TV answer, but one search finds them, or I have no find that used them.

## Later searches

The session that started this research ran three more searches.

- Argentina, Peru and Chile: the result was RE41, and no find on Betamax.
  An article of *La Nación* of 2026-01-10 says that fires damaged the archives of Canal 11 and Canal 13.
  It also says that the last dictatorship ordered the destruction of material (`https://www.lanacion.com.ar/opinion/la-television-argentina-pierde-la-memoria-nid10012026/`, 200, read).
- Italy: no result told of a collector who returned episodes of a RAI drama.
- Germany: fans made a missing episode of *Och Joh* again from VHS copies of the broadcast (`fernsehserien.de/och-joh/community`).
  This is from a search result only, because the page gave a script an empty answer.
- The searches on lost dubs in Poland, Hungary and the former Yugoslavia are not done.

## Not found, and refusals

- Not found: a national lost media wiki outside Spanish, a documented find from Greece, Romania, Bulgaria, the Baltic countries or the former Yugoslavia, and a TV listing archive for Argentina, Peru, Colombia or Venezuela.
- Cloudflare or bot check (403): `e-newspaperarchives.ch`, `timarit.is`, `dea.digar.ee`, `arhiiv.err.ee`, `digitalna.nsk.hr`, `filmovyprehled.cz`, `fdb.cz`, `dabingforum.cz`, `cinemagia.ro`, `svenskfilmdatabas.se`, `hemerotecadigital.cm-lisboa.pt`, `elsiglodetorreon.com.mx`, `sinabi.go.cr`, `bibliotecanacional.gov.co`, `teledossie.com.br`, `bndigital.bn.gov.br`, `yapo.cl`, `revolico.com`, `enjoei.com.br`.
- Other 403: `hemerotecadigital.bne.es`, `prensahistorica.mcu.es`, `adt.arcanum.com`, `hemeroteca.larepublica.pe`, `cdf.montevideo.gub.uy`.
- Empty answer (202): `wunschliste.de`, `kavi.fi`, `ace-film.eu`.
  HTTP 429: `teleprogramma.org`, and the Wikipedia API after about 14 fast requests.
- No answer at the address that I tried, which can be a wrong address: `archiviolastampa.it`, `bibliotecadigital.bnp.gob.pe`, `filmarkivet.se`, `rtva.kavi.fi`, `cubacine.cult.cu`, `efimeris.nlg.gr`, `zefys.staatsbibliothek-berlin.de`.
- Arctic Shift gave "Technical difficulties" for each request, so I read no Reddit community of these regions.
- The web search budget of the session ended two times, so the national communities are the thinnest part of this report.
