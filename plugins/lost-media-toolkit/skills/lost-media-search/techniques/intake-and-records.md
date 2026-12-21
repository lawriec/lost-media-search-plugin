# Intake and records

This file gives the questions of the intake, the brief, the files of an investigation folder and the resume order.

- The intake questions
- The brief
- The investigation folder
- `INVESTIGATION.md`
- The search log
- Dead ends, leads and findings
- Contact records
- Parallel workers
- Resume

## The intake questions

Ask the questions in rounds of three to five.
Ask first the questions whose answers change the plan most, and skip a question that the material of the user already answers.
A small detail can be worth hours of searches, for example "my aunt recorded it on the same tape as my birthday party".
When two details do not agree, ask about them, and do not select one yourself.

### The user remembers the media

Round 1, the memory:

- What do you see and hear in your memory: images, words, voices, music, colours and the order of events?
- How old were you, and in which country and region did you live?
  "As a kid" gives no date without an age and a country.
- Where did you see or hear it: which channel, station, site, game, shop or cinema, at what time of day, and what came before and after it?
- Was the broadcast local or national, and which cable or satellite service did the home have?

Round 2, the evidence and the people:

- Do you have a recording, a tape, a disc, a screenshot, a photo or a printed item from that time?
- Does the old device or the old browser still exist?
  Its history, its bookmarks or its downloads folder can hold the exact name or address.
- Who else can remember it: family, friends or classmates?
- Did you contact a person about it already, and what was the answer?

Round 3, the scope:

- Do you know of a wiki article, a forum thread or a Reddit post about it?
- Do you have special access: a library subscription, an archive in the right region, a language, or a contact in the industry?
- How much time do you want to give, and do you accept a cost for Gemini calls?
- Is there a limit: a legal concern, a sensitive subject or a date?

### The user brings the investigation of another person

- What makes the investigation important to you: a personal connection or interest?
- Do you know the person who started it, or the other searchers?
- Do you have knowledge of the medium, the region or the language?
- Do you have special access: a library subscription, an archive in the right region, or a contact in the industry?
- What do you think that the existing research missed?
- How much time do you want to give, and is there a limit: legal, sensitive or a date?

## The brief

The brief is a section of `INVESTIGATION.md`.
Give it to the user, and write the date of the approval at the top of the section.
Each part is short: the brief is for a fast decision, and the records hold the details.

```markdown
## Brief

Approved by the user on <date>.

### Target

<What the media is, its class (lost, obscure, unidentified, existence unconfirmed) and its status word.>

### Known facts

- <fact> (source: <link, document, or "the user's memory">)

### What other people tried

- <method, place and result> (<link>)

### Lenses

- Era: <era and medium>, because <reason>.
- Search maturity: <early stage or well-trodden>, because <reason>.

### Plan

1. <step>: <sources and tools>. Reads: <reference files>.

### Stop conditions

- Come back for a find that can be the media, a step that needs the user, or a plan with no more steps.
- Limits: <time>, <money>.

### Needs

- Gemini: <estimated cost, or none>.
- Large downloads, torrents and contacts that the plan expects: <list, or none>.
```

- Give each known fact its source.
  A memory is a source only for the person who has it, so mark it "the user's memory".
- A wiki or an open database such as IMDb or Discogs is not a primary source.
  Find the source that it used, and give that source.
- Name in each step of the plan the reference files that it needs.
  A resumed session then reads only those files.
- The approval covers the plan and the needs.
  A new need, such as a torrent download that the brief does not name, needs a new approval.

## The investigation folder

`lmt init "<title>"` makes the folder, with a name made from the title.
Use at most one more folder level in it, so that each file is easy to find.

```text
<name>/
  INVESTIGATION.md   the entry file
  search-log.md      one line for each search
  contacts/          one record for each contact
  posts/             drafts of public posts, for the user to post
  files/             downloads, frames, transcripts and large toolkit results
```

- Give a file in `files/` a name that starts with its source and its date, for example `wayback-20260412-studio-home.html`, because there are no deeper folders.
- `lmt` writes its large results to `files/` with such names.
- Keep each download, each frame and each archived page that a finding uses, because a link can die.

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

Update the state at each return point and at the end of each session.
The timeline often shows a gap, such as a year with no broadcast, that is a new lead.

## The search log

`search-log.md` has one line for each search, in the order of the work.
Write the line when you do the search, also when it finds nothing.

```text
- <date> | <tool or site> | <exact query or input> | <result, with counts> | <lead L<n>, dead end, or nothing new> | <path of the raw result, if any>
```

For example:

```text
- 2026-03-02 | lmt search --region jp | "ルパン三世 CM ペプシ" | 20 results, all Pepsi NEX ads from 2010 and later | dead end | files/search-20260302-lupin-pepsi.json
```

- Write the exact query, with its quotes, its operators and its language.
- Give the count of results, and what they were.
- A search that a tool rewrote, or that gave results for another query, is not the search that you wanted, so write what the tool did.

## Dead ends, leads and findings

A dead end in `INVESTIGATION.md` is the short form of one or more log lines.
Make it specific, so that nobody repeats it:

- Not specific: "Searched YouTube."
- Specific: "YouTube, `ルパン三世 CM ペプシ`, 2026-03-02: 20 results, all Pepsi NEX ads from 2010 and later, none older."

Give each lead a number, `L1`, `L2`, and so on, so that the log can name it.

```text
- L<n> | <high, medium or low> | <what the lead is> | <source> | <next action>
```

Give each finding its method chain, so that you, the user or another searcher can check it.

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

<The service that the user connected, or "the user sends it".>

## Messages

- <date> | approved by the user on <date> | <route>

  <the exact text of the message>

## Replies

- <date>: <summary of the reply>

## Next

<The next follow-up date, or "closed" with the reason.>
```

- A connected service is a tool of the harness that sends a message from an account of the user, for example a mail connector.
- Write the exact text that went out, because a follow-up must agree with it.
- The follow-up dates are one week after the first message, then two weeks after that.
  After that, stop, and close the record with the reason.

## Parallel workers

If the harness can start parallel workers, give each worker independent searches, and add this text to its task:

```text
For each finding and each dead end, give the method chain: the tool, the exact query or input, the address or record where the result appeared, and your reasoning when the connection is not obvious.
Give a confidence for each finding: high, medium or low.
Do not write to the investigation folder; return your results to me.
```

You write the log and `INVESTIGATION.md` yourself, so that the records have one form.

## Resume

When you resume an investigation, read in this order:

1. `## State`, for the next step.
2. `## Dead ends`, so that you do not repeat a failed search.
3. `## Brief`, for the plan and the reference files of the next step.
4. `## Leads` and `## Contacts`, for open actions and follow-up dates that are due.
5. The end of `search-log.md`, for the last searches.

Then give the user the state in a few lines, with the next step and each follow-up that is due.
