# 2026-12-21: checks, conflicts and limits of the research batch

This record belongs to the [summary of the research batch](2026-12-21-research-batch-summary.md).
It tells where the records do not agree, which rows were compared with their sources, and what the batch did not do.

## Where the records do not agree

- **GDELT.**
  The film record got empty answers for two queries, and says not to trust it.
  Three other tests got clips.
  The service asks for 5 s between requests, so treat an empty answer as "not known".
- **New York film files.**
  The number of files is 71,269 in one source and about 73,000 in another.
- **"Ready 'n' Steady".**
  The music record gives a copyright registration as the route.
  The record on techniques says that the published stories do not agree on the route.
- **Retro Junk.**
  The page of its commercials gave 200 (PC8), but a link to it in a university guide was dead (ML record).
- **AcoustID.**
  The old skill recommends it for a fragment, but its own FAQ says that it cannot identify a short snippet.
  MA8 proposes it for full files, but the tools record says that it does not fit the rules, because each lookup needs a user key from 2027-01-01.
- **Deezer.**
  MA18 proposes its API, and the tools record says that its terms do not fit the rules.
- **YouTube copyright check.**
  MA6 proposes a test upload by the user, and the community record warns of a copyright strike.
- **`lostmyspace.com` and `mp3-2003.computer-legacy.com`.**
  The community record got no connection, and the music record got 200 with `http://` only.
  The probable cause is a request with `https://`.
- **GEMA and BMI.**
  One record got 403 for GEMA, and two got 200.
  One record got a script challenge from BMI, and two got 200.
- **AudioTag.**
  The community record says that it reads up to 5 minutes, and the tools record gives 15 to 45 s.
- **Live counts.**
  A count of one collection or category can differ by a few items, because the subagents read it at different times.

## The checks of the main session

The session that wrote the summary opened the source of these rows itself on 2026-12-21, and compared it with the text of the row.

| Record | Rows checked | Result |
| --- | --- | --- |
| RF | RF1, RF2, and seven finds of the table | Correct |
| CP | CP1, CP4, CP5, CP7 | Correct |
| FT | FT1, FT2, FT3 (the wiki row), FT4, FT5 (the wiki article exists), FT13, FT23, FT32 | Correct |
| MA | MA1, MA2 (the count of 146 in 546), MA3, MA4, MA12, MA13, MA15. MA17 was tested further. | Correct. One stream of MA17 was an error page. |
| GW | GW1, GW2, GW4, GW5, GW6 (the wiki article only), GW8, GW12, GW14 | Correct |
| PC | PC1, PC5, PC15, PC26, PC27 | Correct |
| RA | RA1, RA2, RA3, RA5, RA28, RA30, RA31 | Correct |
| RE | RE3, RE5, RE6, RE8, RE26 | Correct |
| RS | RS1, RS2 (*Santi-Vina*), RS8, RS10, RS17 (the wiki article), RS26, RS33, RS38 | Correct |
| RO | RO1, RO7, RO11 | Correct |
| SK | SK1, SK2, SK5 (the count), SK7, and error E4 | Correct |
| TQ | TQ01, TQ02 | Correct |
| ML | ML1, ML2, ML3, ML21, ML5 and ML6 (only that the pages answer), and error E2 | Correct |
| TL | TL1 (one platform), TL4, TL7 | Correct |
| DS | DS1, DS22, DS54, DS55, DS75, DS117, and all 120 names against the list | Correct |

"Correct" means that the source is real and says what the row says.
The other rows have the check of their subagent only.

## The checks of the review

A subagent that did not do the research opened the sources of 95 rows on 2026-12-21 and 2026-12-22.
83 were correct, 9 had a defect in one claim, and 3 could not be checked in full.
It found no source that does not exist.
The records have the corrections.
The three rows without a full check are RA32 (the page gave no text), RE27 (the row had no URL then) and TQ29 (`oscars.org` gave 403).

## Limits of the batch

- **Rows from a search result only.**
  For FT12, FT17, TQ15, TQ20, TQ22, RA12 and RO35, the subagent read the text of a search result and not the page.
  Most of these sites refused a script.
  Each row says so, and FT12 has the mark "high".
- **Titles as evidence.**
  Many rows give the title of a wiki article and not its URL.
  "LMW" with a number is the page number in the API of the Lost Media Wiki: `https://lostmediawiki.com/w/api.php?action=query&prop=info&inprop=url&pageids=<number>`.
  The page `index.php?curid=<number>` of the wiki gives a script 403.
- **Reddit.**
  The post search of Arctic Shift was down during the whole work, so no record has evidence from a search of the posts of r/lostmedia, r/Lostwave or r/DataHoarder.
  This part of the task is not done.
- **Web search.**
  The session had a budget of 200 searches, which refills slowly, and it ended several times.
  The records name the searches that did not run.
- **`lmt search`.**
  Nobody used it as a replacement, because the notice of the search tool does not permit a search engine from the shell after the budget ends.
- **Refusals.**
  Each record lists the services that refused.
  Some subagents made errors against the rules on refusals and `robots.txt`, and each one is in its record: two requests with a second client after or at the time of a refusal (`gijn.org`, Trove), a second request to other pages of three sites after a refusal, and some pages that were read before their `robots.txt`.
- **Place.**
  Some sites answer by country, so another user can get another result.
