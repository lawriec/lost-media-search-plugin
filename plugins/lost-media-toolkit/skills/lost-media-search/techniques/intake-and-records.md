# Intake and records

This file gives the questions of the intake, the brief, and the form of each file in an investigation folder.

- How to ask a witness
- How to date a memory
- The intake questions
- The brief
- The investigation folder
- `INVESTIGATION.md`
- The search log
- Dead ends, leads and findings
- Contact records
- Parallel workers
- Resume

## How to ask a witness

Use these steps for the user, and for each other person who remembers the media.

1. **The free story.**
   Ask the person to go back in mind to the place, the people who were there, and the feelings.
   Then ask for all that they remember, in their own order.
   Ask for no detail before the story ends.
2. **Each detail.**
   Ask for each picture, word, voice, sound and colour.
   Ask also for partial ones, such as the first letter of a name or half of a sentence.
3. **Open questions** about each part of the story: "What did the room look like?"
4. **Another question for the same fact**, when the answer is "I do not know".
   For example, ask for the clothes of a character when the person does not remember the hat.
5. **The mark of each fact.**
   Ask the person to mark each fact as "sure", "probably" or "a guess".
   Write the mark in the known facts.

- **No leading question.**
  Ask "Which colours do you remember?", and not "Was it red?".
  Trap: a title, a picture or a thread that you show can change the memory.
  So get the full story first.
- **Two details that do not agree.**
  Ask about them, and do not select one yourself.

## How to date a memory

- **A personal landmark.**
  Ask if the memory is from before or after an event with a known date.
  For example, use a move, a school year, a birth, a holiday, or a new TV or computer.
  Two landmarks give the earliest and the latest year.
- **The years before.**
  People place old events too late, so also search some years earlier than the date that they give.
- **Other media of the same time.**
  Ask what else was on the same channel, in the shops or on the same tape, and date that.
- **The date of the media.**
  Trap: the person can have seen a rerun, an old tape or a late foreign broadcast.
  So the media can be many years older than the memory.

## The intake questions

Ask first the questions whose answers change the plan most.
Skip a question that the material of the user already answers.

### The user remembers the media

Round 1, the memory:

- What do you remember, from the start to the end?
  Use the steps in "How to ask a witness".
- How old were you, and in which country and region did you live?
  "As a kid" gives no date without an age and a country.
- Which landmark was near it?
  Use "How to date a memory".
- Where did you see or hear it: which channel, station, site, game, shop or cinema?
  At what time of day was it, and what came before and after it?
- Was the broadcast local or national, and which cable or satellite service did the home have?

Round 2, the evidence and the people:

- Do you have a recording, a tape, a disc, a screenshot, a photo or a printed item from that time?
- Does the old device or the old browser still exist?
  Its history, its bookmarks or its downloads folder can hold the exact name or address.
- Who else can remember it: family, friends or classmates?
  Ask each person alone, before they read a thread or hear the story of the user or of another witness.
- Did you contact a person about it already, and what was the answer?

Round 3, the scope:

- Do you know of a wiki article, a forum thread or a Reddit post about it?
- Do you have special access?
  It can be a library subscription, an archive in the right region, a language, or a contact in the industry.
- How much time do you want to give, and do you accept a cost for Gemini calls?
- Is there a limit: a legal concern, a sensitive subject or a date?

### The user brings the investigation of another person

- What makes the investigation important to you: a personal connection or interest?
- Do you know the person who started it, or the other searchers?
- Do you have knowledge of the medium, the region or the language?
- What do you think that the existing research missed?
- The questions of round 3 above.

## The brief

The brief is a section of `INVESTIGATION.md`.
Each part is short, because the brief is for a fast decision.
Write the date of the approval at the top.

```markdown
## Brief

Approved by the user on <date>.

### Target

<What the media is, its class (unidentified, obscure, lost or existence unconfirmed) and its status word.>

### Known facts

- <fact> (source: <link, document, or "the user's memory: sure, probably or a guess">)

### What other people tried

- <method, place and result> (<link>)

### Lenses

- Era: <era and medium>, because <reason>.
- Search maturity: <early stage or much searched>, because <reason>.

### Plan

1. <step>: <sources and tools>. Reads: <reference files>.

### Stop conditions

- Come back for a find that can be the media, a step that needs the user, or a plan with no more steps.
- Limits: <time>, <money>.

### Needs

- Gemini: <estimated cost, or none>.
- Large downloads, torrents and contacts that the plan expects: <list, or none>.
```

- **The source of a fact.**
  A memory is a source only for the person who has it.
  A wiki or an open database such as IMDb or Discogs is not a primary source.
  Find the source that it used, and give that source.
- **The user reads the brief.**
  Do not put a title into it that you still hide from the witness; keep that title in the search log.
- **The approval** covers the plan and the needs.
  A new need, such as a torrent download that the brief does not name, needs a new approval.

## The investigation folder

`lmt init "<title>"` makes the folder, with a name made from the title.
Make no folder in the folders below.

```text
<name>/
  INVESTIGATION.md   the entry file
  search-log.md      one line for each search
  contacts/          one record for each contact
  posts/             drafts of public posts, for the user to post
  files/             downloads, frames, transcripts and large toolkit results
```

Give a file in `files/` a name in the form `<YYYYMMDD-HHMMSS>-<source>-<slug>.<ext>`, for example `20260412-093000-wayback-studio-home.html`.
`lmt` uses the same form, with the command as the source.
A download of yt-dlp and a file that you make with ffmpeg have only the date, with no time.

## `INVESTIGATION.md`

`lmt init` writes the headings.
Keep them, because a later session looks for them.

| Section | Content |
| --- | --- |
| `# <title>` | The name of the media that the investigation uses. |
| `## State` | The status word of the media, the state of the investigation, the date of the last session and the next step. |
| `## Brief` | The brief, with the date of the approval. |
| `## Dead ends` | Each dead end, with its exact method. |
| `## Leads` | Each open lead, with its priority and its next action. |
| `## Findings` | Each finding, with its method chain, its source and its confidence. |
| `## Contacts` | One line for each contact: its state, the next date and the path of its record. |
| `## Timeline` | The dated events of the media itself: production, broadcasts, releases, last known copies. |

The state of the investigation is one of these:

- intake: the questions and the brief are not complete;
- approved: the user approved the brief, and the work did not start;
- working: you do the plan;
- waiting for the user: a return point, with the step that the user must do;
- stopped: the work ends, with the reason.

A gap in the timeline, such as a year with no broadcast, is often a lead.

## The search log

`search-log.md` has one line for each search, in the order of the work.

```text
- <date> | <tool or site> | <exact query or input> | <result, with counts> | <lead L<n>, dead end, or nothing new> | <path of the raw result, if any>
```

For example:

```text
- 2026-03-02 | YouTube | "ルパン三世 CM ペプシ" | 20 results, all modern Pepsi NEX ads | dead end | none
```

- Write the query with its quotes, its operators and its language, and tell what the results were.
- Write the full address in each line, because "the same address" is not clear when the log grows.
- One command that gets many captures is one line, which names each capture.
- Trap: a tool can rewrite the search or give results for another query, so write what the tool did.

## Dead ends, leads and findings

A dead end in `INVESTIGATION.md` is the short form of one or more log lines.

```text
- <tool or site>, `<exact query or input>`, <date>: <count of results, and what they were>
```

Give each lead a number, `L1`, `L2`, and so on, so that the log can name it.

```text
- L<n> | <high, medium or low> | <what the lead is> | <source> | <next action>
```

This is the form of a finding:

```markdown
### F<n>: <what you found>

- Method: <tool> > <exact input> > <source address or record>
- Reasoning: <how it connects to the target, when that is not obvious>
- Confidence: <high, medium or low>
```

- High confidence needs a primary source, or two sources that do not copy each other.
- A finding that only matches a memory is low confidence until other evidence agrees.

## Contact records

Keep one file `contacts/<slug>.md` for each contact, and one line for it in `## Contacts` of `INVESTIGATION.md`.

```markdown
# <name or organisation>

<Role, and the source that ties the contact to the media.>

## Why

<What the contact can have or know.>

## Channel

<The service that the user connected, such as a mail connector, or "the user sends it".>

## Messages

- <date> | <"draft, not approved, not sent", or "approved by the user on <date>"> | <route>

  <the exact text of the message>

## Replies

- <date>: <summary of the reply>

## Next

<The next follow-up date, or "closed" with the reason.>
```

Write the exact text that went out, because a follow-up must agree with it.

## Parallel workers

Add this text to the task of each worker:

```text
For each finding and each dead end, give the method chain.
It has the tool, the exact query or input, and the address or record where the result appeared.
Add your reasoning when the connection is not obvious.
Give a confidence for each finding: high, medium or low.
Do not write to the investigation folder; return your results to me.
```

## Resume

After the sections of `INVESTIGATION.md`, read the end of `search-log.md` for the last searches.
Tell the user also each follow-up date that is due.
