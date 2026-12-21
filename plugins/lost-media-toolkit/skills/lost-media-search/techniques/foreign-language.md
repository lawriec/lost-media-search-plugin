# Foreign-language searches

This file tells how to search in the language of the media: the original title, the terms, the scripts, romanization, diacritics and local titles.

- Find the original title first
- Translate the terms
- Scripts and character forms
- Old encodings
- Romanization
- Diacritics
- Local titles
- Pitfalls

## Find the original title first

The original title finds pages that no translation finds.

1. Open the other language versions of the Wikipedia article, and read the labels of its Wikidata item.
   They give the title in each language.
2. If there is no article, look in the credits, on the box, in a TV listing of the country and in the databases of the country.
3. Search the original title in its own script.
   Do not translate the English title back into the language, because the original title is often different.

- Record each form of the title in the known facts, with its source.
- Record each query in the search log in its exact script.

## Translate the terms

- Translate more than the title.
  Translate the names of the characters, the studio, the channel and the people.
  Also translate the words for the format, such as episode, pilot, commercial and opening theme.
- Each market has its own format words.
  For example, Japanese uses CM for a TV commercial, and French uses générique for the music of the opening or closing credits.
- Translate the words that fans use about missing media, such as unreleased, deleted and old.
  For example, Japanese fans write 未DVD化 ("not released on DVD") and 幻の ("phantom") for media that is hard to see.
- Take the terms from native pages.
  When you find a forum post or a page in the language, copy its exact words, and search them.
  A translation tool often gives words that native speakers do not use.
- Use the local genre word, because fans search with it.
  For example, Japanese tokusatsu (特撮) for live-action special-effects drama, Italian sceneggiato for a TV drama serial, and Russian мультфильм for an animated film.
- Keep the search operators, such as quotes and `site:`, as they are.

## Scripts and character forms

- Search in the original script, also when a Latin form exists.
  Regional search engines and forums index the native script.
- A Japanese title can mix kanji, hiragana, katakana and Latin letters, and one word can appear in more than one of them.
  Search each form that you find in a source.
- Chinese has simplified characters (mainland China, Singapore) and traditional characters (Taiwan, Hong Kong, Macau).
  A page uses one of the two, so search both.
- A conversion from simplified to traditional can have more than one result for one character.
  For example, 发 is 發 in some words and 髮 in others, so check your conversion against a native page.
- Serbian uses Cyrillic and Latin letters, and a page can use either.
- Old Japanese pages often use half-width katakana (ｶﾀｶﾅ) and full-width Latin letters and numbers (ＴＶ２).
  Some search engines treat these as different characters, so also search these forms.

## Old encodings

Old pages often use an encoding from before Unicode:

| Language | Usual old encodings |
| --- | --- |
| Japanese | Shift_JIS, EUC-JP |
| Korean | EUC-KR |
| Chinese | GB2312 (simplified), Big5 (traditional) |
| Russian | Windows-1251, KOI8-R |

- An archived copy can show unreadable text when the reader uses the wrong encoding.
  The text is still there.
  Read the page again with the encoding that its meta tag or its HTTP header gives.
- The search form or the CGI address of an old site often takes the term in its old encoding.
  A term in UTF-8 in such an address finds nothing.
  Make the percent-encoded form of a term in the old encoding, and use it in the address:

```bash
uv run --no-project python -c "import urllib.parse; print(urllib.parse.quote('魔女の宅急便'.encode('shift_jis')))"
```

- The result for this example is `%96%82%8F%97%82%CC%91%EE%8B%7D%95%D6`.
  Change the term and the encoding for each site.
- File names on old FTP servers and in old archives can also be in an old encoding, so a file list can show them unreadable.

## Romanization

A name in a script that is not Latin has many Latin spellings.
Search each usual form, because each source selects its own.

- Japanese: Hepburn writes Tōkyō, Kunrei writes Tôkyô, and people also type Tokyo, Toukyou, Tookyoo and Tohkyoh.
  The particles は and を appear as wa or ha, and as o or wo.
- Korean: the Revised Romanization of 2000 and McCune–Reischauer give different spellings, such as Busan and Pusan.
  Personal names keep older spellings: the family name 이 appears as Lee, Yi and Rhee.
- Chinese: Hanyu Pinyin is the system of mainland China.
  Older texts and Taiwan often use Wade–Giles, so the city that Pinyin writes Taibei is usually Taipei.
  Names from Hong Kong often use a Cantonese romanization.
- Cyrillic: the Latin form follows the language of the text.
  Чехов is Chekhov in English, Tchekhov in French, Tschechow in German and Čechov in Czech.
  So search the form of each language in which the media could appear.

## Diacritics

- Some search engines ignore diacritics, and some do not.
  Site searches and file lists often need the exact form.
  So search with and without the diacritics.
- Many letters have a replacement form, which old systems and file names often use:

| Letter | Replacement forms |
| --- | --- |
| German ä, ö, ü, ß | The vowel with an e after it, ss, or the letter without the marks |
| Danish and Norwegian ø, å | oe or o, aa |
| Polish ł | l |
| Turkish ı | i |

- For example, search Müller, Mueller and Muller, and Größe, Groesse and Grosse.
- Old forums and file names often give Vietnamese with no tone marks, so search that form too.

## Local titles

- A work often has a different title in each market.
  The title can also change between the first broadcast, the home video and the re-runs.
- A local title is often not a translation of the original title.
  For example, 千と千尋の神隠し (Sen to Chihiro no Kamikakushi) is Spirited Away in English, and Die Hard is Stirb langsam in German.
- One local title can name two different works, so check the year and the credits of each result.
- A title can be an English word written in the local script, such as katakana.
  Search that form, and also the English word.
- Episode titles change too.
  Use the episode number and the broadcast date of the country to connect a local episode title to the original.

## Pitfalls

- A machine translation of a title gives a literal title that nobody used.
  Find the local title in a source.
- A word-for-word translation of a description misses the words that fans use.
- Some pages in another language keep the English title, so also search the English title on the search engines of the region.
- Translate each result page before you reject it.
  A dead end is valid only when you read each result.
- A search engine that handles a script badly gives few results.
  Few results do not prove that no page exists, so also try a search engine of the region.
