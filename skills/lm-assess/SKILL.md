---
name: lm-assess
description: >
  Run a final assessment on the current lost media investigation. Reviews all findings, updates
  the knowledge graph, generates a status report, and recommends next steps the user can take
  independently.
---

# Assess and Report

Run the Step 5 assessment for the current investigation — synthesize everything, update
records, and give the user a clear picture of where things stand.

## 1. Read All Investigation Files

- `search-log.md` — full record of what was tried
- `leads.md` — active and exhausted leads
- `dead-ends.md` — confirmed dead ends
- `contact-strategy.md` (if exists) — outreach status
- `forum-post-draft.md` (if exists) — community engagement status
- `evidence/` — what artifacts have been collected

## 2. Determine Final Status

Classify the current state:

| Status | Criteria |
|--------|----------|
| **Found** | The media itself has been located and is accessible |
| **Partially found** | More than 50% has surfaced |
| **Partially lost** | Less than 50% has surfaced |
| **Lost** | No copy of the media located, but existence confirmed |
| **Existence unconfirmed** | May never have existed |
| **Obscure** | Available but not well-known — redirect, not a lost media case |

## 3. Generate the Report

Present a structured assessment:

### Summary
One paragraph: what the media is, what was found, current status.

### Evidence Collected
Table of all artifacts in `evidence/` with descriptions and significance.

### Search Coverage
Which layers were completed, which were partial, which were skipped and why.

### Active Leads
Any leads still worth pursuing, ranked by promise. For each: what it is, why it matters,
what the next action is.

### Confirmed Dead Ends
Major dead ends worth highlighting so future searchers don't repeat them.

### Contacts
Status of all outreach — who responded, who didn't, who hasn't been contacted yet.

### Recommended Next Steps (For the User)
Concrete actions the user can take independently:

- People to contact (with draft messages from contact-strategy.md)
- Physical archives to visit (Paley Center, university collections, libraries)
- Communities to post in (with drafts from forum-post-draft.md)
- Auction sites to monitor
- Searches to re-run periodically (with specific queries)

Be honest about difficulty and realistic about chances. If the search has been thorough
and nothing turned up, say so — don't manufacture false hope.

## 4. Update the Knowledge Graph

- Set the **MediaItem status** to the assessed value
- Mark dead-end leads with **DEAD_END** edges and brief reasons
- Add **RELATED_TO** edges for any connections to other investigations
- Update **CONTACTED** edges with final outcomes
- Log any platform-specific findings on SearchAttempt nodes

## 5. Consider a Wiki Article

If the media doesn't already have a Lost Media Wiki article and the investigation produced
substantial research, suggest the user create one. The research in the investigation folder
is exactly the kind of documentation the LMW community values — confirmed facts, dead ends,
leads, and evidence. This ensures future searchers benefit from the work done here.
