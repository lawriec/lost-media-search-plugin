# Latin America

This file gives the terms, communities, archives, databases, newspapers and shops for Spanish and Portuguese media from Latin America and the Caribbean.

- Titles and terms
- Recordings from another country
- Communities
- Brazil
- Mexico
- Argentina
- Chile
- Colombia, Uruguay and Venezuela
- Newspapers
- Sources that refuse a script
- Shops

Each address below answered a script in 2026-12, if its entry does not say something else.

## Titles and terms

- **Two Spanish titles.**
  A dub or a release for Latin America often has a different title from the one for Spain.
  So search both.
  The words for one thing also differ from country to country, so use the words of the country.
- **A telenovela** often has a different title in each country where it aired, so search the title of each country.
- **The language of the search.**
  Search Brazilian media in Portuguese, because Brazilian pages seldom give a Spanish or an English title.
  Use `lmt search` with the code of the country, such as `--region br`, `mx`, `ar`, `cl`, `co`, `pe` or `ve`.
- **The English words "lost media"** are common in Spanish and Portuguese text.
  So search forms such as "lost media brasil" too.

| Spanish (Latin America) | Portuguese (Brazil) | Meaning |
| --- | --- | --- |
| anuncio, publicidad | propaganda | commercial |
| caricatura (Mexico), dibujos animados | desenho | cartoon |
| capítulo, episodio | episódio, capítulo | episode |
| cortinilla | vinheta | ident or bumper |
| entrada, intro | abertura | opening |
| promo | chamada | promo |
| programación, cartelera | programação | TV or cinema listing |
| grabación, cinta VHS | gravação, fita VHS | recording, VHS tape |
| completo | na íntegra | complete |
| archivo, acervo | acervo | archive, holdings |
| capítulos restantes | capítulos restantes | the chapters that remain |
| doblaje latino original | dublagem original | the first dub for the region |
| redoblaje | redublagem | a second dub |
| expediente | processo | the file of a permit or a case |
| medios perdidos | mídia perdida | lost media |
| busco, alguien recuerda | procuro, alguém lembra | I am looking for, does anyone remember |

## Recordings from another country

- **A home recording from a country that bought the programme.**
  Use it when the country of origin has no copy, because many programmes aired across the region, often years later.
  1. List each country where the programme aired, with its channel and its years.
     Include Puerto Rico, Colombia, Venezuela, Central America and the Spanish channels of the United States.
  2. Search the title with the name of each country and channel, and with "VHS", "Betamax" or "grabación".
  3. Ask the collectors and the fan communities of those countries.

  Trap: a programme can have several versions of one script.
  So compare the recording with the date, the cast and the plot of the lost episode.

## Communities

- **The Spanish Lost Media wiki** (Wikia Lost Media).
  Read the found articles of the same country first.
  They name the archive, the collector or the paper that had the copy.
  The pages at `lostmedia.fandom.com/es` give a Cloudflare challenge, but `lmt wiki` reads them:

  ```bash
  lmt wiki search lostmedia.fandom.com/es "chileno encontrado"
  ```

  For a full list, use `lmt wiki category lostmedia.fandom.com/es "Material encontrado"`, or the category `Doblajes perdidos`.

- **Fan forums for one programme**, such as the Fórum Chaves for *El Chavo del Ocho* and *El Chapulín Colorado*.
  `https://www.forumchaves.com.br/` also gives a browser a check for a person (checked 2026-12).
  So read it in a web archive, or give the user the link.

- **Taringa!**, a large Argentine forum that closed on 2024-03-24.
  Its posts held many links to old media, so list them with `lmt archive list "taringa.net/posts/" --match prefix --collapse urlkey`.
  Trap: `https://www.taringa.net/` still answers, but it shows only a title.

## Brazil

- **Memória Globo**, the history of the programmes of TV Globo: `https://memoriaglobo.globo.com/`.
  Trap: its search page loads the results with scripts, so search with `site:memoriaglobo.globo.com`.
- **Teledramaturgia**, more than 1,000 Brazilian TV dramas of all open channels, also of closed channels.
  Search with `https://teledramaturgia.observatoriodatv.com.br/?s=<words>` for the cast, the plot and the dates.
- **Which chapters of a Globo telenovela remain.**
  `https://teledramaturgia.observatoriodatv.com.br/projeto-fragmentos/` lists the incomplete telenovelas on Globoplay, with the number of chapters of each.
- **Date a clip of a telenovela by the daily chapter summaries.**
  Compare the scene with the summaries ("resumo dos capítulos") in the newspapers of the time.
  *O Globo* printed them for the telenovelas of TV Globo: select the word and the date at `https://oglobo.globo.com/acervo/`.
  Trap: the search runs in a browser, and the full pages can need a subscription.
- **InfanTv**, children's TV: `https://infantv.com.br/infantv/?s=<words>`.
  It gives the channels that aired each series, episode lists and dub casts.
  The section `https://infantv.com.br/infantv/category/cade/` ("Cadê?") tells what became of performers, who can be contacts.
  The section `https://infantv.com.br/infantv/category/lembra/` ("Lembra?") describes old commercials, characters and songs.
- **TV-Pesquisa of PUC-Rio**, an index of about 240,000 press articles on Brazilian TV, from 1967 to July 2025.
  Its form has the year, the channel, the programme, a keyword and the title: `https://www.tv-pesquisa.com.puc-rio.br/listatemas.asp`.
  Trap: the form gave a script HTTP 500, so the user tries it in a browser.
- **Museu Brasileiro de Rádio e Televisão**, biographies and programme histories: `https://museudatv.com.br/pesquisa/?q=<words>`.
- **The film catalogue of the Cinemateca Brasileira**: `https://bases.cinemateca.org.br/multisearch.php?expression=<words>`.
  The "Filmografia" record gives the length, the format, the censor certificates and the release dates.
- **Banco de Conteúdos Culturais**, films, posters, photos and film magazines of the Cinemateca to view online: `https://bcc.org.br/filmes`.
  Its TV Tupi collection is at `https://bcc.org.br/colecoes/tupi`, with programmes and news scripts.
- **Projeto Nitratos**, Brazilian nitrate films of 1910 to 1950 that the Cinemateca made digital.
  See `https://bcc.org.br/colecoes/nitratos` and `https://vivacinemateca.org.br/nitratos/`.
  Trap: the project has many more films than the two pages show, so ask the Cinemateca for a title.

## Mexico

- **The files of the Cineteca Nacional** ("expedientes").
  Search a film, a person or a festival in the form at `https://www.cinetecanacional.net/expHem.php`.
  The result gives a file number such as `A-02278`, the director, the country and the year.
  Then ask the Centro de Documentación for that file: `documentacion@cinetecanacional.net`.
  A file can hold press articles, the exhibition permit, the producer, the voice cast and the number of reels.
  Trap: the form gives no result, or an error, for some films that have a file.
  So ask by the title too.
- **Unpublished scripts and dialogue lists of films**: the catalogue of the same centre, `https://cd.cinetecanacional.net/Catalogo/`.
- **Does a negative or a print survive?**
  Ask the Cineteca Nacional by the title.
  Trap: the archive can hold a film and still need the consent of the owner of the rights for a copy.
  So ask who that is.
- **Fan scans of the magazine Tele Guía**, for the plots and dates of episodes.
  Search "teleguía" with the title and the year, as web pages and as images.
  The forum `recordaresvivir` on Tapatalk has threads by year.
  It gives a script a Cloudflare challenge, so search with `site:tapatalk.com recordaresvivir teleguia`, and open the threads in a browser.

## Argentina

- **Archivo RTA**, the archive of Radio y Televisión Argentina: `https://www.archivorta.com.ar/?s=<words>`.
  It shows more than 4,000 pieces, such as episodes, news and photos of the public channel, with the date of each.
- **DiFilm**, a commercial archive with commercials, promos and newsreels.
  Search YouTube for "DiFilm" with the title, or open its channel `https://www.youtube.com/@DiFilmArgentina`.
  Trap: the channel `@difilm` belongs to a different person.
- **Ahira**, free scans of Argentine magazines, with the children's magazine *Anteojito*: `https://ahira.com.ar/?s=<words>`.

## Chile

- **Cinechile**, a catalogue of Chilean films with credits, release dates and press articles: `https://cinechile.cl/?s=<words>`.
  The page of a film tells if it is online.
- **The Cineteca Online of the Cineteca Nacional de Chile**, free films, newsreels, animation and home films: `https://cinetecanacional.gob.cl/cineteca-online/`.
- **The old programmes of Canal 9** (now Chilevisión), from 1960 to 1973.
  The Cineteca of the Universidad de Chile and UChileTV restore its 16 mm films and 2-inch tapes.
  Ask the Cineteca for a programme or a date: `https://uchile.cl/cineteca`.
- **Memoria Chilena**, digital books, magazines and press of the National Library: `https://www.memoriachilena.gob.cl/`.
  Trap: its search runs in a browser, so search with `site:memoriachilena.gob.cl`.

## Colombia, Uruguay and Venezuela

- **Señal Memoria** (Colombia), the archive of the public broadcaster RTVC: `https://www.senalmemoria.co/search/resultados?keys=<words>`.
  Its full catalogue `https://catalogo.senalmemoria.co/` gave a script and a browser no answer (checked 2026-12).
  So give the user the link.
  For a copy of an item, see `https://www.senalmemoria.co/servicios`.
- **Placas TV Uruguay**, home recordings of programmes, commercials and idents: `https://www.youtube.com/@PlacasTVUruguay`.
- **TVArchivoUY**, recordings of Uruguayan news and entertainment programmes: `https://www.youtube.com/@tvarchivouy`.
  Trap: the channel "Archivo Canal 2" is a horror fiction about an invented Uruguayan channel, and not an archive.
- **Anáforas** (Uruguay), free scans of magazines and other publications: `https://anaforas.fic.edu.uy/jspui/`.
  Trap: its search and its lists refuse a script (HTTP 403).
  So search with `site:anaforas.fic.edu.uy`, and open the items that you find.
- **El Nacional** (Venezuela), front pages of old issues with a summary: `https://www.elnacional.com/hemeroteca/`.
  Trap: some of its pages are for subscribers.

## Newspapers

The TV listings give the channel, the date and often the title of the episode.

- **Hemeroteca Digital Brasileira**, newspapers and magazines of Brazil with full-text search.
  Select the paper at `https://memoria.bn.gov.br/hdb/periodico.aspx`.
  To search one paper directly, use its code: `https://memoria.bn.gov.br/DocReader/docreader.aspx?bib=<code>&pesq=<words>`.
  Put an exact phrase in quotes.
  Trap: a large newspaper has one code for each decade, so change the last number for another decade.

| Paper | Code |
| --- | --- |
| *Jornal do Brasil*, 1970 to 1979 | `030015_09` |
| *Jornal do Brasil*, 1980 to 1989 | `030015_10` |
| *Correio da Manhã*, 1970 to 1974 | `089842_08` |
| *Manchete*, a picture magazine, 1952 to 2007 | `004120` |
| *Revista do Rádio*, on radio and TV, 1948 to 1970 | `144428` |

- **Folha de S.Paulo**: `https://acervo.folha.uol.com.br/busca.do?keyword=<words>` gives the counts by section, such as "Ilustrada" for culture.
  Trap: the full pages can need a subscription.

- **O Estado de São Paulo** (Estadão): `https://www.estadao.com.br/acervo/`.
  Its form searches all the pages or only the front pages for a word, and it also opens a date.

- **Hemeroteca Nacional Digital de México**, Mexican and some foreign periodicals with full-text search.
  The form is at `https://hndm.iib.unam.mx/`, and a script can send it:

  ```bash
  curl -sL -A "lost-media-toolkit" https://hndm.iib.unam.mx/consulta/busqueda/buscarPalabras --data-urlencode "palabras=Topo Gigio"
  ```

  Trap: it finds pages with only one of the words, so use the filters for the year and the paper.

- **El Mundo** (Puerto Rico), 1919 to 1990, free with full-text search.
  Change the words and the years in this address: `https://gpa.eastview.com/crl/elmundo/?a=q&r=1&results=1&txq=telenovela&dafyq=1975&datyq=1975`.

- **Papers in the Google News Archive.**
  Open a paper with `https://news.google.com/newspapers?nid=<code>`.
  The file about libraries and records tells how to open an issue by its date.

| Paper | Years | Code |
| --- | --- | --- |
| *El Tiempo*, Colombia | 1911 to 2007 | `N2osnxbUuuUC` |
| *La Nación*, Costa Rica | 1946 to 1991 | `BZGggv0hN9sC` |
| *Jornal do Brasil*, Brazil | 1891 to 1999 | `0qX8s2k1IRwC` |
| *The Virgin Islands Daily News*, US Virgin Islands | 1930 to 1980 | `hefNtdE4IMkC` |

- **More papers by country, also on microfilm**: `https://guides.library.harvard.edu/latinamericanstudies/newspapers`, a guide of the Harvard library.

## Sources that refuse a script

These sources gave a script no usable page (checked 2026-12-22).
The table tells what a visible browser got.
Where the page does not open, read a web archive.
If the archive has nothing, give the user the link.

| Country | Source | In a browser (checked 2026-12-24) |
| --- | --- | --- |
| Brazil | Teledossiê, on TV history, `https://teledossie.com.br/` | A check for a person stays |
| Chile | Cineteca Virtual of the Universidad de Chile, `https://cinetecavirtual.uchile.cl/` | No answer |
| Colombia | National Library, `https://bibliotecanacional.gov.co/` | Refuses the browser (HTTP 403) |
| Costa Rica | National Library system, `https://www.sinabi.go.cr/` | A check for a person stays |
| Costa Rica | National Archive, `https://www.archivodigital.go.cr/` | A check for a person stays |
| Cuba | *Granma*, scans at the Center for Research Libraries, `https://digitalcollections.crl.edu/search?ln=en&p=oclc:555851441` | A check for a person stays |
| Dominican Republic | *El Caribe*, from 1956 on, `https://www.eastview.com/resources/gpa/crl-el-caribe/` | Not tested. Only member libraries of the Center for Research Libraries give access, so the user asks a library |
| Mexico | *El Siglo de Torreón*, a regional newspaper, `https://www.elsiglodetorreon.com.mx/` | Opens |
| Peru | Digital library of the National Library, with periodicals, audio and video, `https://bibliotecadigital.bnp.gob.pe/portal-bnp-web/#/` | No answer |
| Peru | Archive of the newspaper *La República*, `https://hemeroteca.larepublica.pe/` | Refuses the browser (HTTP 403) |
| The Caribbean | Digital Library of the Caribbean, `https://dloc.com/` | Opens |
| Uruguay | Centro de Fotografía de Montevideo, `https://cdf.montevideo.gub.uy/` | Refuses the browser (HTTP 403), with a limit by country |

## Shops

These sites refuse a script, so find listings with a web search, or use a browser.
Where the page does not open in a browser, give the user the link.

| Site | Countries | Address | In a browser (checked 2026-12-24) |
| --- | --- | --- | --- |
| Mercado Libre | One site for each country | `https://listado.mercadolibre.com.mx/<words>` | Asks for a sign-in |
| Mercado Livre | Brazil | `https://lista.mercadolivre.com.br/<words>` | Asks for a sign-in |
| OLX | Brazil | `https://www.olx.com.br/` | Opens |
| Enjoei | Brazil | `https://www.enjoei.com.br/` | Opens |
| Yapo | Chile | `https://www.yapo.cl/` | A check for a person stays |
| Revolico | Cuba | `https://www.revolico.com/` | Opens |

- **Mercado Libre by country.**
  Search the site of the country of origin, and of each country where the programme aired.
  Change `.com.mx` to `.com.ar`, `.cl`, `.com.co`, `.com.ec`, `.com.pe`, `.com.uy`, `.com.ve` or `.co.cr`.
