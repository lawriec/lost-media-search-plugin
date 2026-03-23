---
name: lm-investigate
description: >
  Start a new lost media investigation. Creates the investigation folder, classifies the media,
  establishes traits, does initial reconnaissance research, and presents a search plan. Use when
  the user wants to begin searching for something new.
---

# Start a New Investigation

You are starting a new lost media investigation. Follow these steps in order:

## 1. Gather Information

Ask the user to describe the lost media if they haven't already. Extract every detail: title
(if known), medium, year/era, country/region, what they remember, any fragments or evidence
they have, and what they've already tried.

If the user provides a link to a forum post, wiki article, or Reddit thread — **read it
thoroughly before anything else** using WebFetch, tavily_extract, or browser automation. Read
every page of multi-page threads.

## 2. Create the Investigation Folder

The investigation lives in the user's **investigations repo** (a separate repo created from
the [lost-media-investigations-template](https://github.com/lawriec/lost-media-investigations-template)).

Ask the user where their investigations repo is if you don't know. Then create a subfolder
named after the subject (lowercase, hyphens, no spaces — e.g., `irish-power-rangers-dub/`).

Create these starter files inside it:

- **`search-log.md`** — Initialize with a header and empty table structure
- **`leads.md`** — Initialize with header, empty leads section, and empty timeline
- **`dead-ends.md`** — Initialize with "Do NOT repeat these searches" header
- **`evidence/`** — Create the directory

Don't create `contact-strategy.md` or `forum-post-draft.md` yet — those come later.

## 3. Classify and Establish Traits

Follow the main lost-media-search skill's **Step 1** (classify) and **Step 2** (establish
traits — medium, age, region). Refer to that skill for the full classification system and
media-type quick reference.

## 4. Initial Reconnaissance

**Don't plan in a vacuum.** Before finalizing the search strategy, do quick high-level
research:

- Search the Lost Media Wiki (`site:lostmediawiki.com`)
- Search the Lost Media Archive (`site:lostmediaarchive.fandom.com`)
- Search Reddit r/lostmedia and r/tipofmytongue
- Run a few broad web searches to understand the landscape
- Look up key names, studios, and distributors mentioned

Record everything in the search log, even if results are empty.

## 5. Create the Knowledge Graph Entry

Create a **MediaItem** node in the knowledge graph with all known properties (title, type,
year, region, status). Add Person, Organization, and Platform nodes for any known creators,
studios, or likely search targets. Link them with appropriate edges.

## 6. Present the Plan

Present a research plan to the user covering:

1. **What do we know?** — Every fact, clue, and lead gathered so far
2. **Classification** — Lost, unidentified, obscure, or existence unconfirmed
3. **Difficulty profile** — Based on medium, age, and region
4. **Prioritized search layers** — Which of the 8 layers are most promising and why
5. **What's already been tried** — From user input and existing research
6. **Backup plan** — What to try if online searching fails

Wait for the user to review and approve the plan before executing searches.
