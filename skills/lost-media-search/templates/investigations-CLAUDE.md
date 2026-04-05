# Lost Media Investigations

This is your working directory for lost media investigations. Each investigation gets its own
subfolder. This directory was set up by the `lost-media-search` Claude Code plugin.

## Folder Structure

Each investigation gets a subfolder named after the subject (lowercase, hyphens, no spaces):

```
investigation-name/
├── search-log.md           # every query, platform, result (the audit trail)
├── leads.md                # active leads with status and priority
├── dead-ends.md            # what NOT to repeat, with specific reasons
├── contact-strategy.md     # who to contact, draft messages (Step 4)
├── forum-post-draft.md     # community post draft (when ready)
└── evidence/               # downloaded files, screenshots, archived HTML
```

See `_example-investigation/` for templates showing the expected format for each file.

## Standard Files

| File | When to create | Purpose |
|------|---------------|---------|
| search-log.md | Always (first) | Every search attempt — platform, query, result. Read this first when resuming. |
| leads.md | Always | Active leads with HIGH/MEDIUM/LOW priority, evidence table, timeline. |
| dead-ends.md | Always | What failed and why. Prevents wasted effort across sessions. |
| contact-strategy.md | Step 4 | Who to contact, why, draft messages, approach context. |
| forum-post-draft.md | When ready | Draft post for community engagement. |
| evidence/ | Always | All downloaded artifacts. Subdirectories as needed. |

## Knowledge Graph

The `knowledge-graph/` directory stores a persistent graph database (via the memory-graph MCP
server) that connects people, organizations, leads, and media items across investigations.
Findings from one investigation can surface in another.

The database files (*.db) are gitignored due to size. Each user maintains their own local copy.

## Starting a New Investigation

1. Create a folder: `mkdir investigation-name`
2. Create `search-log.md`, `leads.md`, `dead-ends.md`, and `evidence/`
3. The skill will guide you through the research methodology from there

## Permissions

No tool permissions are pre-approved. As you work, Claude will ask to approve tools as
needed — approve them and they accumulate in `.claude/settings.local.json` (gitignored,
user-specific). You can also add shared permissions to `.claude/settings.json` if you want
them committed to version control.
