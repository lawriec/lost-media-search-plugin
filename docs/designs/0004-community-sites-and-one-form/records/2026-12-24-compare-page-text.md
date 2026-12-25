# 2026-12-24: comparison of the ways to make the text of a page

The comparison of the code of `services/pages.py` with the libraries for this job, for PRD 0004 and issue #201.
The build session of the part `lmt text` of the package L8 did the comparison and wrote this record.
The pages, the scripts and the outputs were in a temporary folder, and they are not in the repo.
[PRD 0004](../prd.md) holds the decisions that are in force.

## The answer in short

- One library, inscriptis, gave more of the text than the code before this comparison.
  Principle 4 speaks against it, and small corrections of our code give as much, so no library comes in for this job.
- The code before this comparison kept 99.7% of the words, but only 62% of the lines of a browser.
  It broke a phrase at each `<b>` and at each line end of the HTML.
- It lost the text in `noscript`, the markup of `noframes` stayed in the text, and it lost the `alt` texts.
- The new code keeps 100.0% of the words and 99.4% of the lines, and it keeps each phrase of the list by hand.
- **The toolkit of a user had no detection of a charset.**
  Beautiful Soup detects a charset only when `chardet` or `charset-normalizer` is installed.
  In this repo, `charset-normalizer` comes with commitizen, which is a tool of the harness, so the tests passed.
  A user got no such package, and a Japanese or Russian page that names no charset was unreadable.
- `chardet` comes into the toolkit for the detection.

## The set

The command `lmt archive get "<address>" --at <year> --in wayback --out <file>` got 11 pages of the Wayback Machine.

| Page | Address | Capture | Why it is in the set |
| --- | --- | --- | --- |
| spacejam | `www.spacejam.com/cmp/lineup/lineupframes.html` | 1997-12-21 | Frames, with a text and a link in `noframes` |
| tvark | `www.tv-ark.org.uk/` | 2003-10-12 | 12 frames in four framesets, and an empty `noframes` |
| wunschliste | `www.wunschliste.de/` | 2002-03-27 | One frame, and a link in `noframes` |
| fuji | `www.fujitv.co.jp/` | 1999-01-17 | Only a refresh to another page |
| toei | `www.toei-anim.co.jp/` | 1998-12-07 | Shift_JIS that the page does not name, an image map, and headings in pictures |
| yahoo | `www.yahoo.co.jp/` | 1997-12-11 | EUC-JP that the page does not name, and lines of links |
| lib | `www.lib.ru/`, a redirect to `www.parkline.ru/Library/koi/` | 1999-02-09 | KOI8-R that the page does not name, `pre`, and broken HTML |
| mults | `www.mults.spb.ru/` | 2005-06-23 | windows-1251 in a meta element, tables for the layout, and a menu of pictures |
| inthe80s | `www.inthe80s.com/` | 2000-03-09 | Tables in tables, a menu at the side, `noscript`, and one byte of windows-1252 |
| tvparty | `www.tvparty.com/` | 1999-11-12 | Tables for the layout, headings in pictures, and elements with no end |
| youtube | `www.youtube.com/watch?v=jNQXAC9IVRw` | 2008-12-11 | Comments, videos at the side, and `noscript` |

- A 12th page is one page of a thread of the forum of the Lost Media Wiki, with posts of 2023.
  An agent of an acceptance run saved it, so it is not from the Wayback Machine.
- mults with no meta element is the test of windows-1251 that a page does not name.
- Two addresses had no capture, and the Wayback Machine excludes `www.x-entertainment.com`.
- The set has no real page of a guestbook: the comments of youtube and the posts of the thread take its place.
- The comparison used about 32 requests to `archive.org` and `web.archive.org` together.

## The measure

- **Words.**
  Chromium 161 showed each page with no script and no network, after its bytes were decoded with the correct charset.
  The reference is the text that it shows (`innerText`), with 6,172 words in all.
  In Japanese, each character counts as one word.
- **Lines.**
  The reference is each different line of that text, or each cell of a row, with 12 characters or more.
  A line counts when it is in the output with no break, which is what `grep` of a phrase needs.
- **Phrases.**
  A list by hand has 47 phrases in the title, at the side, in `noscript` and `noframes`, in an `alt` text and in the footer.
  Chromium does not show the title, `noframes` and most `alt` texts, so the first two measures do not see them.
- Each candidate got the same decoded text, so the charset has no effect here.

The limits of the measure:

- The new code got its corrections on the same pages and phrases, so its numbers are not an independent result.
- Eight pages give the words and the lines.
  The three pages with frames show no text of their own, and fuji has only a refresh.
- Two pages have a large part of the numbers: lib has 291 of the 620 lines, and the thread has 2,237 of the 6,172 words.

## The result

The runs were on Python 3.13.15, with the newest version of each library on 2026-12-24.

| Candidate | Words | Lines | Title | Side | `noscript` | `noframes` | `alt` | Other phrases |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| The code before, Beautiful Soup with `html.parser` | 99.7% | 61.9% | 11/11 | 6/6 | 0/2 | 1/2 | 1/9 | 12/17 |
| Beautiful Soup with `lxml` | 99.7% | 61.9% | 11/11 | 6/6 | 0/2 | 1/2 | 1/9 | 12/17 |
| Beautiful Soup with `html5lib` | 99.7% | 61.9% | 11/11 | 6/6 | 0/2 | 1/2 | 1/9 | 12/17 |
| trafilatura 2.4.0, `extract` with recall | 56.7% | 57.1% | 2/11 | 3/6 | 0/2 | 1/2 | 1/9 | 9/17 |
| trafilatura 2.4.0, `html2txt` | 98.7% | 97.1% | 2/11 | 6/6 | 1/2 | 0/2 | 1/9 | 17/17 |
| readability-lxml 0.9 | 42.9% | 33.7% | 4/11 | 1/6 | 0/2 | 1/2 | 1/9 | 5/17 |
| html2text 2025.4.15 | 99.5% | 95.2% | 4/11 | 6/6 | 2/2 | 1/2 | 9/9 | 15/17 |
| inscriptis 2.9.0 | 100.0% | 98.9% | 3/11 | 6/6 | 2/2 | 0/2 | 9/9 | 17/17 |
| jusText 5.1.1, all paragraphs | 98.3% | 84.5% | 3/11 | 6/6 | 0/2 | 1/2 | 1/9 | 14/17 |
| jusText 5.1.1, good paragraphs | 16.8% | 3.9% | 0/11 | 0/6 | 0/2 | 0/2 | 0/9 | 0/17 |
| pandoc, with pypandoc-binary 1.17 | 98.6% | 97.7% | 4/11 | 4/6 | 2/2 | 2/2 | 9/9 | 17/17 |
| The new code, Beautiful Soup with `html.parser` | 100.0% | 99.4% | 11/11 | 6/6 | 2/2 | 2/2 | 9/9 | 17/17 |

What each one loses:

- **`extract` of trafilatura, readability-lxml and the good paragraphs of jusText** keep only the main article.
  They lost most of the words of inthe80s, youtube and the thread.
  `html2txt` of trafilatura keeps the words, but it gives the full page as one line.
- **html2text and inscriptis** lose the title and the text of `noframes`.
  html2text writes Markdown, so a `-` becomes `\-`, and a search for a phrase with it fails: 23 of the 24 lines of yahoo.
- **pandoc** loses the title, and two phrases at the side of the thread.
  It is a program of more than 30 MB.
- **lxml and html5lib** give the same words as `html.parser` on these pages, also on the broken ones, so another parser adds nothing.
- The reading order is the order of the HTML for each candidate.
  In a table for the layout, the menu comes first and then the text.

The three errors of the code before were clear in the output:

- `クリスマス特集 - ボーナスPC増強計画 - 友達はどこ?` was five lines.
  The page of yahoo had 240 lines, and Chromium shows it in 26.
- `Produced by your pal` was three lines, because the HTML has line ends there.
- `Views: 493,129` was two lines, because the number is in a `span`.

## The charset

The pages that name no charset, with the packages that a user gets:

| Page | The code before | Correct characters | The new code | Correct characters |
| --- | --- | --- | --- | --- |
| toei | `utf-8` | 0% | `cp932` | 100% |
| yahoo | `windows-1252` | 0% | `euc_jis_2004` | 100% |
| lib | `windows-1252` | 0% | `koi8-r` | 100% |
| mults with no meta element | `windows-1252` | 0% | `windows-1251` | 100% |
| inthe80s | `windows-1252` | 100% | `windows-1252` | 100% |

The two libraries for the detection had 32 pairs of a language and a charset, in 28 languages, each one as a short text, a sentence and a long text.
89 of these had a character outside ASCII.
The session wrote these texts, and the long text is the sentence eight times, so the 89 cases are not independent of each other.

| Library | All characters correct | Its errors |
| --- | --- | --- |
| charset-normalizer 3.5.3 | 67 of 89 | 22 errors in 13 languages. Most are languages of Western Europe in windows-1252, as `windows-1250`, `cp852`, `mac_iceland` or `Big5` |
| charset-normalizer 3.5.3, with only the charsets of the web | 70 of 89 | Errors of the same kind |
| chardet 7.8.0, with all its charsets | 89 of 89 | None here |
| chardet 7.8.0, with only the charsets of the web | 88 of 89 | A short Icelandic text, as `windows-1254` |

- The toolkit uses `chardet` with only the charsets of the web.
  With all its charsets, some French words gave `maccyrillic`, which no web page of the set has.
- **The cost.**
  A very short page with some accents can be wrong now, where the fallback to `windows-1252` was correct before.
  For example, `Été à la plage` alone gives `windows-1251`, and `Naïve` gives `windows-1250`.
  A review found this in 5 of 60 such texts, and in none of 30 with a paragraph of English around the text.
- A page often names `iso-8859-1`, `shift_jis`, `euc-kr` or `gb2312`, and uses characters of the larger charset that holds it.
  The code before gave invisible control characters for the quotation marks of windows-1252 in a page that names `iso-8859-1`.
  For a user, it decoded a page that names `euc-kr` and has one such character as `windows-1252`.

## Who maintains each library

The numbers are of 2026-12-24, from GitHub and PyPI.

| Library | Stars | Contributors | Share of the first contributor | Newest version |
| --- | --- | --- | --- | --- |
| trafilatura | 7,377 | 100 or more | 43% | 2026-11-23 |
| readability-lxml | 2,890 | 41 | 61% | 2026-08-27 |
| html2text | 2,180 | 70 | 40% | 2025-04-15 |
| inscriptis | 345 | 17 | 90% | 2026-12-14 |
| jusText | 836 | 10 | 90% | 2026-12-21 |
| html5lib | 1,223 | 56 | 28% | 2020-06-22 |
| pandoc | 47,375 | 100 or more | 82% | 2026-03-14, for pypandoc-binary |
| charset-normalizer | 814 | 38 | 64% | 2026-11-23, with 1,628 million downloads in a month |
| chardet | 2,692 | 82 | 83% | 2026-12-24, with 184 million downloads in a month |

- inscriptis is the nearest to the new code, but it is the project of one institute with one main author, so principle 4 speaks against it.
- `chardet` agrees with principle 4 as a library with a very large community: 82 contributors and 184 million downloads in a month.
  It is also the first library that Beautiful Soup itself looks for.
  Its main author has 83% of the commits, so this is a judgement, and the maintainer gets it as a point to know.
  Its licence is 0BSD since version 7, which is a new program.
  The issues #327 and #340 of its repo dispute the right to this change from the LGPL, and they are closed.
  The toolkit does not copy its code: `uvx` gets it from PyPI.
  The other choice is charset-normalizer, with the licence MIT and more errors.

## The decision

1. `lmt text` is a small command that uses Beautiful Soup, as the PRD expects.
2. The one code for `lmt archive get --text`, `lmt archive changes` and `lmt text` gets these corrections:
   - The lines of a browser, with a tab between two cells of a table.
   - The text of `noscript` and `noframes`, with its links.
   - The `alt` text of a picture in brackets, when it has a letter or a digit.
   - The page of a refresh as a link.
3. `chardet` comes into the toolkit, and a page that names a small charset can use the larger one.
   After the review, the code always uses the larger charset, because Python reads some usual characters differently in the two.
   So the names `cp932` and `windows-1252` come also for a page that uses no more than the smaller one.

The two recorded captures of a page of gnu.org show the effect on `lmt archive changes`.
Before, the difference had 9 new lines and 4 old ones, with the lines `[`, `]` and `|`.
Now it has 5 of each, and each one is a full sentence or a full line.
The links are the same.
