---
name: lm-contact-plan
description: >
  Generate or update a contact strategy for the current lost media investigation. Identifies
  people connected to the media, finds contact info, and drafts outreach messages. Saves to
  contact-strategy.md.
---

# Build a Contact Strategy

Generate or update the contact plan for the current investigation. This is Step 4 of the
search methodology — contacting people connected to the media.

## 1. Read Context

- Read `leads.md` and `search-log.md` for known people, studios, and organizations
- Read `dead-ends.md` to check if anyone has already been contacted without success
- If `contact-strategy.md` already exists, read it — this is an update, not a fresh start
- Query the knowledge graph for Person nodes linked to this MediaItem, and check for
  CONTACTED edges from prior investigations

## 2. Identify Contact Targets

Read `references/making-contact.md` for the full methodology. Targets fall into two categories:

### People

- Start with **credits** — focus on accessible departments (art, VFX, music, lower-level crew)
  rather than directors or executives who are harder to reach
- Search for people via LinkedIn, personal websites, archived resumes (Wayback Machine)
- Check if anyone involved is active on social media or has spoken publicly about related work
- Look for **adjacent contacts** — people who worked at the same studio/network in the same era,
  even if not on this specific project

### Archives, Libraries, and Institutions

Refer to the "Contacting Archives, Libraries, and Institutions" section in
`references/making-contact.md`. In summary:

- Identify archives likely to hold this type of media (the reference has a table by media type)
- Check their online catalogs first — don't waste their time asking about items you could
  have found yourself
- Consider interlibrary loan (ILL) for physical items found via WorldCat
- Local libraries near the media's origin are often overlooked but may hold unique material
  (community cable recordings, local broadcast tapes, newspaper microfilm)

## 3. Research Each Contact

For each person identified:

- Find current contact info (LinkedIn, personal site, studio affiliation)
- Understand their connection to the media (what role, when, how certain)
- Check if they've been contacted before (knowledge graph CONTACTED edges, dead-ends.md)
- Assess approachability (public social media presence, history of engaging with fans)

## 4. Draft Outreach Messages

For each contact, draft a message following the making-contact reference guidelines:

- **Present as an individual fan**, not a community representative
- **Mention a specific detail** that shows you did your homework
- **Keep it short** — 3-4 sentences max for initial contact
- **Make the ask clear** — what specifically do you want to know?
- **Provide context** on why it matters without being dramatic

Draft separate messages for each contact method (email vs. LinkedIn vs. social media — tone
differs).

## 5. Prioritize and Save

Create or update `contact-strategy.md` with contacts in priority order.

**For people:**

| Field | Content |
|-------|---------|
| **Name** | Full name and any aliases |
| **Role** | Their connection to the media |
| **Why contact** | What they might know or have |
| **Contact info** | LinkedIn, email, social media, website |
| **Approach** | How to frame the ask (present as fan, mention specific detail) |
| **Draft message** | Ready-to-send message |
| **Status** | Not contacted / Contacted [date] / Responded / No response / Dead end |

**For institutions:**

| Field | Content |
|-------|---------|
| **Institution** | Name and type (archive, library, film institute, etc.) |
| **Why contact** | What they likely hold and why it's relevant |
| **Online catalog checked?** | Yes/No — what was found or not found |
| **Contact method** | Email, web form, phone, ILL request |
| **Draft inquiry** | Specific, detailed request following the archive inquiry guidelines |
| **ILL possible?** | Whether the item could be requested via interlibrary loan |
| **Status** | Not contacted / Inquiry sent [date] / Responded / No holdings / Dead end |

Update the knowledge graph with Person and Organization nodes and planned CONTACTED edges.

Present the strategy to the user for review before any outreach happens — **the user sends
the messages and submits the requests, not you.**
