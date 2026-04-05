# LMW Forum Analysis Loop

You are running a recurring analysis of Lost Media Wiki forum threads to find research techniques the community uses that aren't yet covered by this plugin's skill definition or reference files. Follow these phases exactly.

## Environment

This loop is designed to run as a **cloud scheduled task** via `/schedule`. The scheduled trigger should use `scripts/setup-cloud-env.sh` as its setup script (installs Chromium for Selenium). The agent starts in the repository root.

## Setup

Before starting, install the skill-creator plugin for guidance on skill authoring best practices:

```
/plugin install skill-creator
```

Use its guidelines when editing SKILL.md or reference files in Phase 5.

## Phase 1 — Discover & Select Threads

Run the discovery script to find and randomly select 5 unscanned threads:

```bash
uv run skills/lost-media-search/scripts/discover_lmw_threads.py \
  --select 5 \
  --history skills/lost-media-search/scripts/.scan-history.json
```

Parse the JSON output. If the output is an empty array (`[]`), all discovered threads have been scanned — log this and stop. Do not create a PR.

## Phase 2 — Scrape Selected Threads

For each selected thread, run the existing scraper:

```bash
uv run skills/lost-media-search/scripts/scrape_lmw_thread.py \
  "<thread_url>" \
  --output-dir /tmp/lmw-scan/ \
  --no-images \
  --max-pages 10
```

Read each generated `thread.md` file. If a thread fails to scrape, skip it and continue.

## Phase 3 — Analyze for Techniques

Read the current state of these files:
- `skills/lost-media-search/SKILL.md`
- All files in `skills/lost-media-search/references/`
- `TODO.md`

For each scraped thread, look for:

1. **Search strategies** — What search engines, operators, or query patterns are people using? Are any approaches not covered in SKILL.md's 8-layer strategy or the google-cheatsheet reference?

2. **Tools and platforms** — What websites, apps, databases, or services are people referencing? Are any missing from platform-directory.md, tool-guide.md, or open-apis.md?

3. **Creative approaches** — Are people doing anything clever (e.g., contacting specific types of people, using unconventional archives, cross-referencing unusual data sources, using AI tools in novel ways)?

4. **Common frustrations** — Are people hitting walls that better documentation or tooling could address? Could a new MCP server help?

5. **Corrections** — Does the community's experience contradict or refine any advice in SKILL.md or the reference files?

Be specific. Note the exact thread and post where you found each technique. Only flag things that are genuinely not covered — do not flag things that are already well-documented in the skill.

## Phase 3b — Holistic Skill Review

After analyzing the forum threads, step back and review the overall state of the lost media skill. Consider:

1. **Clarity** — Is SKILL.md clear and easy to follow? Are any sections confusing, redundant, or poorly organized? Would a new user understand the workflow?

2. **Completeness** — Given what you've now seen from the community, are there obvious gaps in the methodology? Are any of the 8 search layers underexplained compared to their real-world importance?

3. **Staleness** — Are any platforms, tools, URLs, or techniques mentioned in the skill or reference files outdated or defunct? Has anything changed since the files were last updated?

4. **Consistency** — Do the reference files align with SKILL.md? Are there contradictions between files, or places where one file gives better advice than another on the same topic?

5. **Missing reference files** — Based on the forum threads and your own assessment, are there topics substantial enough to warrant a new dedicated reference file that doesn't exist yet?

Include any findings from this review alongside the forum-sourced findings in Phase 5. Label them clearly as "skill review" findings (vs. "forum-sourced" findings) in the PR.

## Phase 4 — Update Scan History

Read the current history file (or create it if missing):

```
skills/lost-media-search/scripts/.scan-history.json
```

Add each scanned thread to `scanned_threads` with:
- `title`: thread title
- `first_scanned`: current ISO timestamp
- `last_scanned`: current ISO timestamp
- `techniques_found`: list of brief labels for any techniques identified

Write the updated history back to the file.

## Phase 5 — Create PR (Conditional)

**If no actionable findings were identified**, stop here. Not every run will produce changes — that's expected.

**If findings exist**, propose changes:

1. Check the history file for `open_pr`. If there is an open PR number, check if it's still open. If it is, add your findings as a comment on that PR instead of creating a new one. If it's been merged or closed, clear the field and proceed to create a new PR.

2. To create a new PR:
   - Create a branch: `claude/forum-analysis-YYYYMMDD-HHMMSS` (use current date/time)
   - Make targeted, minimal edits to the relevant files. Each edit should:
     - Be well-justified with a citation to the forum thread(s) that motivated it
     - Fit naturally into the existing document structure
     - Not reorganize or rewrite surrounding content
   - Possible changes include:
     - Adding a technique or tip to SKILL.md
     - Adding a platform/service to a reference file
     - Adding a new MCP candidate to TODO.md
     - Creating a new reference file (only if the topic is substantial enough)
   - Commit with a descriptive message
   - Push the branch
   - Create a PR with this body format:

```
## Forum Analysis — [date]

### Threads Analyzed
- [Thread title](url) — brief summary

### Proposed Changes
- **[file]**: description of change and why

### Evidence
For each proposed change, quote or summarize the relevant forum discussion.
```

3. Store the PR number/URL in `.scan-history.json` under `open_pr`.

## Cleanup

Remove the `/tmp/lmw-scan/` directory contents after each run:

```bash
rm -rf /tmp/lmw-scan/
```

## Important Notes

- **Be conservative.** Only propose changes backed by clear evidence from the forums. Quality over quantity.
- **Respect the existing structure.** SKILL.md follows a specific methodology from *The Lost Media and Research Handbook*. Don't reorganize it — add to it where appropriate.
- **Don't duplicate.** If a technique is already covered somewhere in the skill or references, don't propose adding it again just because forum users mention it.
- **Empty runs are fine.** If the community is using well-known techniques, that's a sign the skill is comprehensive. No need to force changes.
