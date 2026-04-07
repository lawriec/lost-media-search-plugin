# LMW Forum Analysis Loop

You are running a recurring analysis of Lost Media Wiki forum threads to find research techniques the community uses that aren't yet covered by this plugin's skill definition or reference files. Follow these phases exactly.

## Environment

This runs as a scheduled task (local, cloud, or GitHub Actions). The agent starts in the repository root.

**Important: MCP tools are NOT available in this environment.** The plugin defines MCP servers in `.mcp.json` (wayback-machine, internet-archive, common-crawl, tavily, selenium, etc.) that provide tools during interactive use, but they are not loaded in CI runs. This means:

- You **cannot** call or verify MCP tools during this run.
- You **must not** assume a tool doesn't exist just because you can't see it in your current session. Always check `.mcp.json` and the tool documentation before concluding a tool is phantom or nonexistent.
- If a reference file mentions a tool name you don't recognize, check `.mcp.json` first — it may be a real tool that simply isn't loaded in CI.
- When reviewing tool references, verify against `.mcp.json` and the npm packages it references, not against your own available tool list.

## Phase 1 — Discover & Scrape Threads

Run the discovery script to find and randomly select 10 threads:

```bash
uv run skills/lost-media-search/scripts/discover_lmw_threads.py --select 10
```

Parse the JSON output. For each selected thread, scrape it:

```bash
uv run skills/lost-media-search/scripts/scrape_lmw_thread.py \
  "<thread_url>" \
  --output-dir lmw-scan/ \
  --no-images \
  --max-pages 10
```

Read each generated `thread.md` file. If a thread fails to scrape, skip it and continue.

### Reddit Threads

Run the Reddit discovery script to fetch and randomly select 10 threads from r/lostmedia:

```bash
uv run skills/lost-media-search/scripts/discover_reddit_threads.py \
  --subreddit lostmedia \
  --sort new \
  --limit 25 \
  --select 10 \
  --with-comments \
  --output-dir reddit-scan/
```

Read each generated markdown file in `reddit-scan/`. The script fetches posts with full comment trees via Reddit's API (no browser needed). If the script fails (e.g. rate limited), skip Reddit threads and continue with LMW threads only.

## Phase 2 — Parallel Analysis

Launch two subagents in parallel:

### Agent A — Forum Thread Analysis

Give this agent all scraped thread content (from both `lmw-scan/` and `reddit-scan/`) and ask it to analyze against the current skill. It should use the `/skill-creator` skill (installed as a project plugin) to guide any proposed changes. It should read:

- `skills/lost-media-search/SKILL.md`
- All files in `skills/lost-media-search/references/`
- `TODO.md`

For each scraped thread, look for:

1. **Search strategies** — What search engines, operators, or query patterns are people using? Are any approaches not covered in SKILL.md's 8-layer strategy or the searxng-cheatsheet reference?

2. **Tools and platforms** — What websites, apps, databases, or services are people referencing? Are any missing from platform-directory.md, tool-guide.md, or open-apis.md?

3. **Creative approaches** — Are people doing anything clever (e.g., contacting specific types of people, using unconventional archives, cross-referencing unusual data sources, using AI tools in novel ways)?

4. **Common frustrations** — Are people hitting walls that better documentation or tooling could address? Could new tooling help? (See "When to build tooling" below.)

5. **Corrections** — Does the community's experience contradict or refine any advice in SKILL.md or the reference files?

Be specific. Note the exact thread and post where you found each technique. Only flag things that are genuinely not covered. Don't flag niche one-offs — look for techniques that would be broadly useful across multiple searches.

The agent should return a structured list of findings with evidence. Empty lists are fine — not every batch of threads will contain novel techniques.

### Agent B — Holistic Skill Review

Give this agent no thread content — it reviews the skill independently. It should use the `/skill-creator` skill (installed as a project plugin) to guide its evaluation. It should read:

- `skills/lost-media-search/SKILL.md`
- All files in `skills/lost-media-search/references/`
- `TODO.md`

This agent should both improve and maintain the skill. Consider:

1. **Staleness** — Are any platforms, tools, URLs, or techniques outdated or defunct? Propose removals or updates.

2. **Redundancy** — Is the same advice given in multiple places? Are there sections that could be consolidated? As the skill grows over time, look for content that has become repetitive or that duplicates what's said better elsewhere.

3. **Clarity** — Is SKILL.md clear and easy to follow? Are any sections confusing or poorly organized? Would a new user understand the workflow?

4. **Consistency** — Do the reference files align with SKILL.md? Are there contradictions between files?

5. **Bloat** — Are any sections growing long relative to their importance? Are there bullet points that are too niche to be useful to most researchers? Propose trimming where the detail isn't earning its space.

The agent should return a structured list of findings. Removals and consolidations are just as valuable as additions.

## Phase 3 — Combine & Create PR

Collect the findings from both agents. Deduplicate — if multiple agents flagged the same issue, keep the one with better evidence. Use the `/skill-creator` skill to guide your edits to skill files.

**If no actionable findings were identified**, stop here. Not every run will produce changes — that's expected.

**If findings exist**, propose changes:

1. To create a new PR:
   - Create a branch: `claude/forum-analysis-YYYYMMDD-HHMMSS` (use current date/time)
   - Make targeted, minimal edits to the relevant files. Each edit should:
     - Be well-justified with a citation to the source (forum thread or skill review)
     - Fit naturally into the existing document structure
     - Not reorganize or rewrite surrounding content
   - Possible changes include:
     - Adding a technique or tip to SKILL.md
     - Adding a platform/service to a reference file
     - Adding a new script or MCP server (see "When to build tooling" below)
     - Creating a new reference file (only if the topic is substantial enough)
   - Commit with a descriptive message
   - Push the branch
   - Create a PR with this body format:

```
## Forum Analysis — [date]

### Threads Analyzed
- [Thread title](url) — brief summary

### Proposed Changes (Forum-Sourced)
- **[file]**: description of change and why

### Proposed Changes (Skill Review)
- **[file]**: description of change and why

### Evidence
For each proposed change, quote or summarize the source.
```

## Cleanup

Remove the `lmw-scan/` and `reddit-scan/` directories after each run. Use `rm -rf lmw-scan/ reddit-scan/` on Linux/macOS or `rmdir /s /q lmw-scan reddit-scan` on Windows.

## When to build tooling

When you identify a capability gap, choose the right form:

- **Script** (`skills/lost-media-search/scripts/`) — for static chains: a fixed sequence of API calls, parsing, and output. Example: query an API, parse XML, format results. Run via `uv run`. This is the default choice.
- **MCP server** (`mcps/<name>/`) — only when the agent needs to dynamically compose multiple operations, or when authentication/API keys make direct REST calls impractical. Signs an MCP is needed: the agent would need to make decisions between API calls, fan out based on intermediate results, or manage session state.
- **Neither** — if a platform has a simple REST API with no auth, just document it in the references. The agent can call it directly via `fetch`.

When building either a script or MCP, write it, test it, and include it in the PR. MCP servers go in `mcps/<name>/` as a subfolder (these can later be extracted to their own repos). Scripts go in `skills/lost-media-search/scripts/`.

## Important Notes

- **Quality over quantity.** Propose additions that would be useful across multiple searches, not niche one-offs. A good addition is something like "production companies embed Vimeo reels on their sites — check the Wayback Machine" (broadly applicable technique). A bad addition is "one user found a specific video on a specific obscure site" (not transferable).
- **Keep it lean.** The skill should grow slowly and stay focused. Every run should consider whether anything can be removed or consolidated, not just what can be added. Empty runs are normal and expected.
- **Respect the existing structure.** SKILL.md follows a specific methodology from *The Lost Media and Research Handbook*. Don't reorganize it — add to it where appropriate.
- **Don't duplicate.** If a technique is already covered somewhere in the skill or references, don't propose adding it again just because forum users mention it.
- **Fix errors confidently.** Factual corrections (wrong tool names, defunct platforms, incorrect attributions) should always be proposed — these aren't discretionary.
