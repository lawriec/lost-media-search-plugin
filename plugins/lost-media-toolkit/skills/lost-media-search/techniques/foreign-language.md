# Foreign-language searches

This file tells how to search in the language of the media.
It gives the forms of a title and of a term in each script, and the old spellings, years and encodings.

- Find the original title and the names
- Translate the terms
- The forms of a word in each script
- Romanization
- Old spelling rules
- Digits and years
- Characters with two codes
- Old encodings
- Unreadable text and file names
- Local titles
- Pitfalls

## Find the original title and the names

Search the original title in its own script, because it finds pages that no translation finds.
Do not translate the English title back into the language, because the original title is often different.

- **The title in each language.**
  This line gives the title of a Wikipedia article in each other language:

```bash
curl -sG -A "lost-media-toolkit" https://en.wikipedia.org/w/api.php --data-urlencode action=query --data-urlencode "titles=Spirited Away" --data-urlencode redirects=1 --data-urlencode prop=langlinks --data-urlencode lllimit=500 --data-urlencode format=json --data-urlencode formatversion=2 | jq -r '.query.pages[].langlinks[]? | "\(.lang) \(.title)"'
```

- **No article in a language.**
  Read the labels and the other names on the Wikidata item, because it can have a language with no article:

```bash
curl -sG -A "lost-media-toolkit" https://www.wikidata.org/w/api.php --data-urlencode action=wbgetentities --data-urlencode sites=enwiki --data-urlencode "titles=Spirited Away" --data-urlencode "props=labels|aliases" --data-urlencode format=json | jq -r '.entities[] | (.labels[]?, .aliases[]?[]?) | "\(.language) \(.value)"'
```

- **No article at all.**
  Look in the credits, on the box and in a TV listing of the country.
  Look also in the databases of the country.
- **The other forms of the name of a person.**
  VIAF joins the records of many national libraries, with other scripts and pen names.
  Use it before you search in the catalogue or the language of another country.
  It also has people with no Wikipedia article and no Wikidata item.
  Get the number with the first line, then the forms of the name with the second (checked 2026-12):

```bash
curl -sGL -A "lost-media-toolkit" -H "Accept: application/json" https://viaf.org/viaf/AutoSuggest --data-urlencode "query=Lotte Reiniger" | jq -r '.result[]? | "\(.viafid) \(.nametype) \(.displayForm)"'
curl -sL -A "lost-media-toolkit" -H "Accept: application/json" https://viaf.org/viaf/22177280 | jq -r '[.[] | to_entries[] | select(.key | test("mainHeadings|x400s")) | .value | .. | objects | select(.code? == "a") | .content] | unique[]'
```

  Trap: without the `Accept` header, the two addresses give an HTML page.

Record each form of the title in the known facts, with its source.
Write each query in the search log in its exact script.

## Translate the terms

- **More than the title.**
  Translate the names of the characters, the studio, the channel and the people.
  Translate the format words, such as episode, pilot, commercial and opening theme.
  Translate also the words of fans about missing media, such as unreleased, deleted and old.
- **The format words and the genre words of the market**, because fans search with them.
  In France, générique is the music of the credits, and in Italy, sceneggiato is a TV drama serial.
- **The words of native pages.**
  When you find a forum post or a page in the language, copy its exact words, and search them.
  Trap: a translation tool often gives words that native speakers do not use.
- Keep the search operators, such as quotes and `site:`, as they are.

## The forms of a word in each script

Search in the original script, also when a Latin form exists.
Then search each other form of the word, because many sites and file lists find only the exact form.

| Language | Forms to search |
| --- | --- |
| Arabic | With and without the hamza (أ, إ, آ and ا); ة and ه, or ى and ي, at the end of a word. Loan words change: كرتون and كارتون. A foreign p is ب or پ, and a foreign v is ف or ڤ. A foreign g is ج, غ, ق or ك, by country. |
| Persian | The Persian letters ی and ک, and the Arabic letters ي and ك that many uploaders type: کارتون and كارتون. Parts of a word with a space, with no space, or with the invisible sign U+200C between them. |
| Urdu | The letters ی, ک and ہ, and the Arabic ي, ك and ه. Search the word also in Devanagari and in Latin letters. |
| Hebrew | The full spelling, with more ו and י, and the short spelling. A sign after a letter for a foreign sound (ג׳, ז׳, צ׳), as ׳, as an apostrophe, or absent. Trap: the mark " in an abbreviation ends a search in quotes, so leave the quotes out. |
| Hindi | With and without the dot below (ज़ and ज, फ़ and फ), and two forms of the nasal sound (हिन्दी and हिंदी). Search also in Latin letters, because many uploaders write Hindi titles that way. |
| Thai | Short words, because Thai puts no space between words, and a long phrase finds little. Loan words have more than one spelling. |
| Chinese | Simplified characters (mainland China, Singapore) and traditional ones (Taiwan, Hong Kong, Macau). Trap: one simplified character can have two traditional ones, such as 发 for 發 and 髮. So check a conversion against a native page. Traditional text also has variants, such as 台 and 臺. |
| Japanese | Kanji, hiragana, katakana and Latin letters. ヴァ and バ for a foreign v. With and without the mark ・ or a space between the parts of a name. Old characters, such as 國 for 国. On old pages, half-width katakana (ｶﾀｶﾅ) and full-width letters and numbers (ＴＶ２). |
| Korean | With and without the spaces between words, and each spelling of a loan word, such as 텔레비전 and 텔레비젼. |
| Russian | ё and е: most people type е. Trap: some sellers and uploaders put a similar Latin letter into a Cyrillic word. So also search a different word of the title. |
| Ukrainian | і, ї, є and ґ, which a Russian page changes, and the apostrophe as ' or ’ or absent. |
| Serbian | Cyrillic and Latin letters. |
| Greek | With and without the accents, and in capitals, which have no accents. Old forums also write Greek in Latin letters. |
| Vietnamese | With and without the tone marks, and d for đ. |
| German | ä, ö, ü as ae, oe, ue or a, o, u, and ß as ss: Müller, Mueller and Muller. |
| Danish, Norwegian | ø as oe or o, and å as aa or a. |
| Polish | ł as l, and the other letters without their marks. |
| Romanian | ș and ț with a comma, ş and ţ with a cedilla on old pages, and s and t. |
| Turkish | ı as i, ş as s, ğ as g, ç as c. Trap: a tool that changes the case makes a wrong word, because the capital of i is İ, and the capital of ı is I. |

For each other language with marks on its letters, search with and without the marks.

## Romanization

A name in a script that is not Latin has many Latin spellings, and each source selects its own.
Search each usual form, and use the forms of the language in which the media could appear.

| Script | What changes |
| --- | --- |
| Arabic | The vowels (Muhammad, Mohamed); the article al-, el- or ul-, with a hyphen, a space or no space; j, g (Egypt) or dj for ج. In North Africa and Lebanon, the French forms ch for sh and ou for u. In chat text, 2, 3, 5 and 7 for ء, ع, خ and ح. |
| Persian | v or w, gh or q, and the end -e, -eh or -a. |
| Hebrew | ch, h or kh for ח, tz, ts or z for צ, and v or b for ב. |
| Scripts of India | aa or a, ee or i, oo or u, v or w, ph or f; the last a, which Hindi drops (Ramayana, Ramayan). |
| Thai | The official form has no vowel lengths, and people and companies keep their own spelling. |
| Japanese | Tōkyō (Hepburn), Tôkyô (Kunrei), Tokyo, Toukyou, Tookyoo and Tohkyoh. The syllables si or shi, and tu or tsu. The particles は and を as wa or ha, and as o or wo. |
| Korean | Busan (the system of 2000) and Pusan (McCune–Reischauer). A family name keeps older forms: 이 is Lee, Yi or Rhee. |
| Chinese | Pinyin in mainland China, Wade–Giles in older texts and in Taiwan (Taibei and Taipei), and Cantonese forms in Hong Kong. |
| Cyrillic | The form follows the language of the text: Чехов is Chekhov in English, Tchekhov in French, Tschechow in German and Čechov in Czech. |
| Greek | v or b for β, i, e or h for η, ch, h or x for χ, and y, i or u for υ. |

## Old spelling rules

Old credits, listings and catalogues use the spelling of their time, so search the old form for an old work.

| Language | Old form and present form |
| --- | --- |
| Indonesian, before 1972 | tj is now c, dj is j, j is y, nj is ny, sj is sy and ch is kh. Before 1947, oe is now u. Names often keep the old form: Soekarno, Sukarno. |
| German, before the reform of 1996 | ß is now ss after a short vowel: daß, dass. |
| Portuguese, before the agreement that started in 2009 | Portugal wrote silent letters: acção is now ação. Brazil wrote more marks: idéia is now ideia, and lingüiça is now linguiça. |
| Romanian, 1953 to 1993 | î is now â in the middle of a word: sînt is now sunt, and pîine is now pâine. |
| Russian, before 1918 | ѣ, і and ъ at the end of a word. |
| Azerbaijani, Uzbek and Turkmen | Cyrillic letters in the Soviet time, and Latin letters after it. |
| Turkish, before 1928 | Arabic letters. |

## Digits and years

- **Local digits.**
  A title with a year or an episode number can have the digits of its script, so search both forms.
  The digits from 0 to 9 are: Arabic ٠١٢٣٤٥٦٧٨٩, Persian and Urdu ۰۱۲۳۴۵۶۷۸۹, Hindi ०१२३४५६७८९, Bengali ০১২৩৪৫৬৭৮৯, Thai ๐๑๒๓๔๕๖๗๘๙.
- **Local years.**
  Uploads, listings and credits can give the year of the local calendar.

| Calendar | How to get the common year | Example |
| --- | --- | --- |
| Thailand, Buddhist | Subtract 543 | ปี 2533 is 1990 |
| Iran, solar | Add 621, or 622 for the last three months | 1392 is 2013 |
| Islamic, lunar | Multiply by 0.97, and add 622 | 1400 is 1979 to 1980 |
| Taiwan, Republic | Add 1911 | 民國75年 is 1986 |
| Israel, Hebrew | Subtract 3760, or 3761 for the first months | 5750 is 1989 to 1990 |
| Bengali | Add 593, or 594 for the last months | 1400 is 1993 to 1994 |
| Nepal | Subtract 57, or 56 for the last months | 2047 is 1990 to 1991 |
| Ethiopia | Add 7, or 8 for the later months | 1980 is 1987 to 1988 |

## Characters with two codes

Two texts that look the same can have different codes, and an exact search or `grep` then finds nothing.
This occurs with Korean, the Japanese marks ゛ and ゜, Vietnamese, and accents.
It is frequent in file names from macOS.
Search the two forms of the word, which this line gives for a web address:

```bash
uv run --no-project python -c "import sys, unicodedata as n, urllib.parse as u; [print(f, u.quote(n.normalize(f, sys.argv[1]))) for f in ('NFC', 'NFD')]" 'が'
```

Trap: for the dot below of Hindi and Bengali, the line gives the same form two times.
The other form is one character: U+0958 to U+095F in Hindi, and U+09DC, U+09DD and U+09DF in Bengali.
Search it too.

Before you search in a file list, change the list and the term to one form with `NFKC`.
This also changes half-width and full-width letters to the normal ones.

## Old encodings

The search form or the CGI address of an old site often takes the term in the encoding of the site.
A term in UTF-8 then finds nothing.
The names in this table are for Python:

| Language | Web pages | Mail, Usenet, DOS files and ZIP names |
| --- | --- | --- |
| Japanese | `cp932` (Shift_JIS), `euc-jp` | `iso-2022-jp`, `cp932` |
| Korean | `cp949` (EUC-KR) | `iso-2022-kr`, `cp949` |
| Chinese, simplified | `gb18030` (GB2312, GBK) | `hz`, `gb18030` |
| Chinese, traditional | `big5`, `big5hkscs` for Hong Kong | `big5` |
| Russian | `windows-1251`, `koi8-r` | `koi8-r`, `cp866` |
| Ukrainian | `windows-1251`, `koi8-u` | `koi8-u`, `cp866` |
| Central Europe, with Romania | `windows-1250`, `iso-8859-2` | `cp852` |
| Baltic countries | `windows-1257` | `cp775` |
| Greek | `windows-1253`, `iso-8859-7` | `cp737` |
| Turkish | `windows-1254`, `iso-8859-9` | `cp857` |
| Arabic | `windows-1256`, `iso-8859-6` | `cp720` |
| Persian, Urdu | `windows-1256` | |
| Hebrew | `windows-1255`, `iso-8859-8` | `cp862` |
| Thai | `cp874`, `tis-620` | `tis-620` |
| Vietnamese | `windows-1258` | |

Trap: `cp866` does not have the Ukrainian letters і and ґ, so a term with one of them gives an error.
Then try `cp1125`, which has them.

This line gives the term for the address of the site, and then the unreadable form of the term:

```bash
uv run --no-project python -c "import sys, urllib.parse as u; b = sys.argv[1].encode(sys.argv[2]); print(u.quote(b), b.decode('cp1252', 'ignore'))" '魔女の宅急便' cp932
```

For this example, the first part is `%96%82%8F%97%82%CC%91%EE%8B%7D%95%D6`.

- **Arabic.**
  Trap: `cp864` holds the shaped forms of the letters, so you cannot write a normal term in it.
  Use it only to read a text, and change the result with `NFKC`.
- **Persian.**
  Trap: `windows-1256` has no Persian ی, so old pages have the Arabic ي.
  Write the term with it.
- **Romanian.**
  Trap: `windows-1250` has only ş and ţ with a cedilla.
- **Hebrew.**
  Trap: a page in `iso-8859-8` can hold each line in reverse order.
  So also search the word with its letters reversed: סרט and טרס.
- **Vietnamese.**
  Trap: `windows-1258` has ê but not ế.
  Write such a letter as ê and then the tone mark as a separate character.
  Older pages use VISCII, TCVN or VNI, and Python has no name for them, but `iconv` on Linux knows `VISCII` and `TCVN`.
- **Languages of India.**
  Many old pages and PDF files use a font that shows Latin codes as local letters, such as Kruti Dev for Hindi.
  A search in the local script finds nothing there.
  Search the Latin letters that such a page holds, or read a picture of the page.
  Tamil has the encoding TSCII, which `iconv` on Linux knows as `TSCII`.

## Unreadable text and file names

- **An archived page that is unreadable.**
  The text is still there.
  Read the page with the encoding of its meta tag or its HTTP header.
  If that fails, try each encoding of the language.
- **A line of unreadable text**, for example in a file list or a tag of a music file.
  This line gives `мультфильм`.
  If it gives an error, change `latin-1` to `cp1252`, and for a DOS or a ZIP name to `cp437`:

```bash
uv run --no-project python -c "import sys; print(sys.argv[1].encode('latin-1').decode(sys.argv[2]))" 'ìóëüòôèëüì' windows-1251
```

- **The unreadable form as a search term.**
  A page, a file name or a video title that was read in the wrong encoding is in a list in its unreadable form.
  So search the second output of the line in "Old encodings", for example `ìóëüòôèëüì`.
  Trap: some bytes have no letter, so search the longest part of the result.
- **The names in an old ZIP file.**
  This line lists them with the correct letters:

```bash
uv run --no-project --python 3.13 python -m zipfile --metadata-encoding cp932 -l "<file.zip>"
```

## Local titles

- A work often has a different title in each market, and another one for the home video or the reruns.
  It is often not a translation: 千と千尋の神隠し is Spirited Away in English, and Die Hard is Stirb langsam in German.
- One local title can name two different works, so check the year and the credits of each result.
- A title can be an English word in the local script, such as katakana.
  Search that form, and also the English word.
- Episode titles change too.
  Use the episode number and the broadcast date of the country to connect a local episode title to the original.

## Pitfalls

- A machine translation of a title gives a literal title that nobody used.
  So find the local title in a source.
- Some pages in another language keep the English title.
  So also search the English title on the search engines of the region.
- Translate each result page before you reject it.
  A dead end is valid only when you read each result.
- Few results do not prove that no page exists, because a search engine can handle a script badly.
  Also try a search engine of the region.
