# Knowledge Graph

The investigations directory includes a knowledge graph (via the memory-graph MCP server) that
persists across sessions. Use it to connect people, organizations, leads, and media items
so that findings from one investigation can surface in another.

---

## Schema

**Nodes:**

| Type | What it represents | Key properties |
|------|--------------------|----------------|
| **MediaItem** | The lost media itself | title, type, year, region, status |
| **Person** | Creators, crew, contacts, community members | name, role, contact info |
| **Organization** | Studios, networks, distributors, archives | name, type, region |
| **Platform** | Where to search | name, URL, region, media types |
| **Lead** | A specific clue or avenue | description, URL, date found, status |
| **Source** | Where info came from | type (forum post, wiki article, email), URL, date |
| **SearchAttempt** | What was tried, when, and the result | query/method, date, platform, outcome |

**Edges:**

| Edge | Direction | Meaning |
|------|-----------|---------|
| CREATED_BY | MediaItem → Person | Who made it |
| PRODUCED_BY | MediaItem → Organization | Studio or production company |
| AIRED_ON | MediaItem → Organization | Network or distributor |
| FOUND_ON | Lead → Platform | Where a clue was discovered |
| REPORTED_BY | Lead → Source | Where the info came from |
| TRIED | SearchAttempt → Platform | Which platform was searched |
| DEAD_END | SearchAttempt → Lead | A lead that didn't pan out |
| RELATED_TO | MediaItem → MediaItem | Connection between media items |
| CONTACTED | Person → SearchAttempt | Outreach attempt to a person |

## When to Query the Graph

- **Starting a new investigation.** Before planning, query for the media title, related
  people, and organizations. A previous investigation may have already mapped the studio,
  contacted a key person, or ruled out a platform.
- **Before contacting someone.** Check whether they've already been contacted in a prior
  search, and what the outcome was. Don't burn a lead by asking the same question twice.
- **When a search layer fails.** Query for SearchAttempt nodes on that platform to see
  whether past investigations found the same dead end — or found a workaround.
- **When you find a new lead.** Check whether the person, organization, or platform already
  exists in the graph. Link the new lead to existing nodes rather than creating duplicates.

## When to Update the Graph

- **After classifying the media** (Step 1) — create the MediaItem node with known properties.
- **After establishing traits** (Step 2) — add Person, Organization, and Platform nodes for
  known creators, studios, and likely search targets.
- **During search** (Step 3) — log SearchAttempt nodes as you work through layers. Record
  the platform, query, date, and outcome. Mark dead ends explicitly.
- **After making contact** (Step 4) — record who was contacted, how, when, and the response.
- **After assessing results** (Step 5) — update the MediaItem status, mark dead-end leads,
  and link any findings so future investigations benefit.

Keep entries concise. The graph is a lookup tool, not a narrative — put the narrative in
`search-log.md` and `leads.md`.
