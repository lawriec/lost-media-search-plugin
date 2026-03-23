---
name: lm-investigate
description: >
  Start a new lost media investigation. Creates the investigation folder, classifies the media,
  establishes traits, does initial reconnaissance research, and presents a search plan. Use when
  the user wants to begin searching for something new.
---

# Start a New Investigation

**First, read the core skill file `skills/lost-media-search/SKILL.md`** — it contains the
full research methodology (classification, trait analysis, 8-layer search strategy, contact
methodology, assessment) and all available tools. You need that context to do this well.

You are starting a new lost media investigation.

**If the user has already provided a link or description:** execute steps 1–4 autonomously
without pausing for user input. Do all the groundwork — scraping, reading, researching,
classifying — and then present a complete plan for the user to review. Only stop to ask if
you are genuinely blocked.

**If the user has NOT provided a link or description:** ask them what they're looking for.
You need at minimum: what the media is, what they remember about it, and any links to
existing research (forum threads, wiki articles, Reddit posts). Once they respond, proceed
through steps 1–4 autonomously.

## 1. Ingest the Source Material

If the user provides a link, **read it immediately before doing anything else.**

- **For LMW forum threads** (`forums.lostmediawiki.com`): The forums block standard
  scrapers, so WebFetch and tavily_extract will fail. Use the LMW scraper script:
  ```
  uv run "$(find ~ -path '*/lm-investigate/scripts/scrape_lmw_thread.py' -type f 2>/dev/null | head -1)" \
    "<forum_url>" --output-dir "<investigation>/evidence/"
  ```
  If you don't know the investigation folder path yet, use a temp directory
  (e.g., `/tmp/lmw-scrape/`) and move the files later.
  This scrapes all pages, downloads images, and writes a `thread.md` to the output
  directory. **Read that file thoroughly** to extract every fact, lead, dead end, and
  detail mentioned by the community.
- **For other URLs** (Reddit, wiki articles, etc.): Use WebFetch, tavily_extract, or
  browser automation to read the full content. Read **every page** of multi-page threads.

If the user provided a description instead of a link, extract every detail they gave: title
(if known), medium, year/era, country/region, what they remember, any fragments or evidence,
and what they've already tried.

**Extract and note:** confirmed facts, unconfirmed claims, names/dates/details, leads that
haven't been followed up, and dead ends to avoid.

## 2. Do Internet Research

**Don't plan in a vacuum.** Do quick high-level research to orient yourself:

- **Search the Lost Media Wiki** (`site:lostmediawiki.com`) — if you find LMW forum threads,
  scrape them with the LMW scraper script (see Step 1)
- **Search the Lost Media Archive** (`site:lostmediaarchive.fandom.com`)
- **Search Reddit** r/lostmedia and r/tipofmytongue
- **Run broad web searches** to understand the landscape — what comes up, what doesn't
- **Look up key names, studios, and distributors** mentioned in the source material

This initial research shapes the plan. You can't prioritize search layers without first
understanding the terrain.

## 3. Classify and Establish Traits

Based on everything gathered so far:

- Follow the main lost-media-search skill's **Step 1** (classify: lost, partially lost,
  obscure, unidentified, existence unconfirmed) and **Step 2** (establish traits: medium,
  age, region).
- Determine the difficulty profile (recent + digital + domestic = easier; old + foreign +
  physical = harder).

## 4. Enter Plan Mode

**Use plan mode** (EnterPlanMode) to draft the research strategy. The plan should cover:

1. **What do we know?** — Every fact, clue, and lead gathered from the source material
   and your initial research. Be specific — names, dates, URLs, confirmed details.
2. **Classification** — Lost, unidentified, obscure, or existence unconfirmed, with reasoning.
3. **Difficulty profile** — Based on medium, age, and region.
4. **Prioritized search layers** — Which of the 8 layers are most promising for *this
   specific case* and why. Not every search needs all 8 layers. Order them by expected
   value, not by number.
5. **What's already been tried** — From the source material, forum threads, and your
   research. Be thorough — this prevents wasting effort on dead ends.
6. **Backup plan** — What to try if online searching fails (physical archives, contacting
   people, community posts).
7. **Questions for the user** — Tailor these based on context. The user may be the person
   who remembers the media, or they may be a researcher who found a forum thread. Ask
   accordingly.

   **If the user has personal memory of the media:**
   - Details not in their initial description (what channel, time of day, what was on
     before/after, who else was watching)
   - Whether they have any physical media, recordings, screenshots, or photos
   - Whether they know anyone who might also remember it (family, friends, classmates)
   - Whether they've contacted anyone already and what the response was
   - Regional details (where they lived, cable provider, local vs. national broadcast)
   - Anything contradictory or unclear — ask for clarification rather than guessing

   **If the user is researching someone else's search (e.g., a forum link):**
   - What drew them to this case — do they have a personal connection or just interest?
   - Whether they have any expertise relevant to the media type or region
   - Whether they're in contact with the original poster or other searchers
   - Whether they have access to resources others might not (library subscriptions,
     physical archives in the right region, language skills, industry contacts)
   - How much time/effort they want to invest — casual assist or deep dive?

   **Always ask** (regardless of context):
   - Are there any constraints on the search (legal concerns, sensitivity, time pressure)?
   - Is there anything they've noticed that the existing research seems to have missed?

   These human-in-the-loop questions often unlock the most productive search angles.
   A detail like "my aunt recorded it on the same VHS as my birthday party" or "I actually
   work at a TV station and can check the archive" can be worth more than hours of searching.
8. **Investigation folder setup** — Ask the user where their investigations repo is (if
   not already known) so you can create the case folder after the plan is approved.

The user will review the plan and answer your questions before you begin executing searches.
Their answers may significantly change the search strategy — be ready to adjust.

## After Plan Approval

Once the user approves the plan:

1. **Set up the investigation folder** in the user's investigations repo. Create a subfolder
   named after the subject (lowercase, hyphens, no spaces). Inside it create:
   - **`search-log.md`** — Initialize with header and findings from your initial research
   - **`leads.md`** — Populate with leads discovered during research
   - **`dead-ends.md`** — Populate with dead ends from the source material and your research
   - **`evidence/`** — Move any scraped content (thread.md, images) here if not already
2. **Create the knowledge graph entry** — MediaItem node with known properties, linked to
   Person, Organization, and Platform nodes for known entities.
3. **Begin executing the search plan.**
