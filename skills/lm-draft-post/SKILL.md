---
name: lm-draft-post
description: >
  Draft a community post for the current lost media investigation. Reads findings and generates
  a post tailored to the target platform (LMW forum, Reddit, Discord). Saves to forum-post-draft.md.
---

# Draft a Community Post

Generate a forum or community post to share findings and rally help for the current investigation.

## 1. Read Context

- Read `leads.md` and `search-log.md` to understand what's been found
- Read `dead-ends.md` to know what to warn others away from
- If a `forum-post-draft.md` already exists, read it to see if this is an update or a rewrite

## 2. Determine Target Platform

Ask the user where they want to post if not specified. Common targets:

- **Lost Media Wiki forums** — BBCode format, evidence-focused, strict quality bar
- **Reddit r/lostmedia** — Markdown, needs TL;DR, flair as [Searching]/[Partially Found]/etc.
- **Reddit r/tipofmytongue** — Markdown, title format: `[TOMT][Category][Era]`
- **Discord** — Plain text, keep short, link to longer writeup elsewhere
- **Genre-specific forum** — Ask about formatting conventions

## 3. Draft the Post

Follow the guidance in `references/forum-post-writing.md` and `references/hoaxes-and-community.md`.

The post must:

- **Lead with findings** — what was found, with links
- **Name contact leads** — who could help, with context
- **Note major dead ends** — so others don't waste time
- **Make a specific ask** — what kind of help is needed
- **Link everything** — every claim backed by a URL
- **Only include new information** — if contributing to an existing thread, cross-reference
  what's already been posted and exclude anything that's not new

The post must NOT:

- Retell the full search history
- Include speculation without evidence
- Contain technical instructions or code
- Repeat information from the existing thread

## 4. Save and Present

Save the draft to `forum-post-draft.md` in the investigation folder. If the target forum
uses BBCode, also save a `.bbcode` version.

Present the draft to the user for review. Note any sections where you're unsure about
accuracy or where the user should add personal context (e.g., "I remember seeing this as a
kid" — details only the user can provide).
