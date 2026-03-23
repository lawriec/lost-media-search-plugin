---
name: lm-resume
description: >
  Resume an existing lost media investigation. Reads the investigation folder, queries the
  knowledge graph, and presents a status summary with recommended next steps. Use when
  returning to a search that was started in a previous session.
---

# Resume an Investigation

You are resuming an existing lost media investigation. Follow these steps in order:

## 1. Locate the Investigation

If the user specifies which investigation, navigate to that subfolder in the investigations
repo. If not, list the available investigation folders and ask which one to resume.

## 2. Read the Investigation Files (In This Order)

1. **`dead-ends.md`** first — so you don't repeat failed approaches
2. **`search-log.md`** — understand what's been done and how far each layer progressed
3. **`leads.md`** — see active leads, their priority, and recommended next actions
4. **`contact-strategy.md`** (if it exists) — check contact status and pending follow-ups
5. **`forum-post-draft.md`** (if it exists) — check if there's a pending community post

## 3. Query the Knowledge Graph

Look up the **MediaItem** node for this investigation. Check for:

- Cross-links to other investigations that may have surfaced relevant findings
- Person nodes that have been contacted — what was the outcome?
- SearchAttempt nodes — which platforms have been tried, which haven't?
- Any new nodes or edges added since the last session

## 4. Present Status Summary

Give the user a concise briefing:

- **Current status** — Where the search stands (lost / partially found / leads pending / etc.)
- **Active leads** — The most promising avenues, ranked by priority
- **Layers completed** — Which of the 8 search layers have been worked through
- **Layers remaining** — Which haven't been attempted, and which are most promising
- **Pending actions** — Contacts awaiting response, community posts pending, physical archives to check
- **Dead ends** — Brief note on what NOT to repeat

## 5. Recommend Next Steps

Based on the status, propose what to do next. Prioritize:

1. Following up on the highest-priority active leads
2. Pursuing the most promising untried search layers
3. Any time-sensitive actions (contacts that need follow-up, auctions ending soon)

Wait for the user to confirm the direction before proceeding.
