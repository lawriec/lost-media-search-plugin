# Changelog

## v3.0.0 (2026-12-24)

Version 3.0.0 gives the agent a paid search, one command for the web archives, and a method for a long investigation that it does alone.

### The new key

- `KAGI_API_KEY`, from <https://kagi.com/api/keys>, for `lmt search`.
  One search costs 0.012 USD, and there is no free part.
  With no key, `lmt search` stops with the code `no_key`, and the agent uses the web search of its harness.
- `GEMINI_API_KEY` does not change.
- One cost limit for each investigation, 5 USD by default, stops a paid call before it goes to the service.

### Commands and options that changed from version 2.0.0

| Command | State | What changed |
| --- | --- | --- |
| `lmt search` | changed | Kagi, with a key. New: `--kind web\|images\|videos\|podcasts\|news`, `--sites wikis\|forums\|old-hosts`, `--investigation`. `--region` takes each code of two letters, and `--page` takes 1 to 10. Gone: `--category`, `--engines`, `--time-range`, `--limit`, `--stop` |
| `lmt wayback` | gone | `lmt archive list`, and `lmt archive get` in place of `--get` |
| `lmt commoncrawl` | gone | `lmt archive list --in commoncrawl`, and `lmt archive get` |
| `lmt archive list\|get\|summary\|changes\|crawls` | new | The Wayback Machine and Common Crawl in one command, with `--in`, `--match`, `--from`, `--to`, `--at`, `--status`, `--mime`, `--ext`, `--word`, `--language`, `--crawl`, `--max-crawls`, `--limit`, `--resume` |
| `lmt wiki search\|page\|history\|log\|category\|item` | new | A wiki through its API, and Wikidata |
| `lmt torrent search` | new | Five torrent indexes, with `--index`. It needs no extra |
| `lmt torrent info`, `lmt torrent get` | same options | |
| `lmt browser` | new | One page in a visible Chromium, with the extra `browser`: `--wait`, `--screenshot`, `--full-page`, `--out`. An address with a password stops |
| `lmt find-clip` | new | Finds a clip in long recordings: `--places`, `--speeds` |
| `lmt game-names` | new | The file names and the addresses in a Flash or Shockwave file |
| `lmt cost limit`, `lmt cost total` | new | The cost limit of an investigation, and its total |
| `lmt check-stop` | new | Names what in `INVESTIGATION.md` does not agree with a stop. It changes no file and sends no request |
| `lmt ask`, `lmt transcribe` | changed | New: `--investigation`. `--dry-run` also gives `estimated_usd`. A paid call needs an investigation folder, and stops at the cost limit |
| `lmt doctor` | changed | New: `--only NAME`. New checks for the Kagi key, the wikis, the torrent indexes and the browser |
| `lmt init` | same options | The template of `INVESTIGATION.md` has new headings: the brief, the avenues, and the list for the user |
| `lmt frame`, `lmt captions` | same options | |
| each command | changed | With `--json`, an option error also gives the envelope, with the code `usage`. A path of `--out` that cannot be written stops with `not_writable` before the first request |

The environment variables `LMT_PROXY_<REGION>` and `LMT_CONTACT` are gone.
The base install has two more packages: `defusedxml` and `numpy`.

### The method of the skill

- The agent starts with a scout, and then agrees one brief with you: the target, the avenues, the depth, the cost limit and the approvals.
- After your approval of the brief, the agent works alone until a reason of the stop rule.
- The skill names the blind spots: the places that the agent cannot see.

### Steps for a user of version 2

1. Before the update, run `lmt search --stop`.
   The new version cannot stop the old search service.
2. Update the plugin.
3. Delete the folder `searxng/` in the state folder.
   `lmt doctor --local` gives the path.
4. To use `lmt search`, set `KAGI_API_KEY`, and set a spending cap in the account at Kagi.
5. Remove `LMT_PROXY_<REGION>` and `LMT_CONTACT` from the environment.
6. In your own scripts, replace `lmt wayback` and `lmt commoncrawl` with `lmt archive`.
7. An investigation folder of version 2 stays readable.
   A paid call in it starts a new `ledger.jsonl`.

### Known limits

- In three test runs in Claude Code, the agent stopped a long run while it could still work alone.
  A new session with "Continue the investigation in this folder" continued the work each time.
- In two of these runs, the agent used more download volume than the approved limit.
  This version has corrections for the two points, and no run tested the last corrections.
- The long run in Codex CLI is not complete.
- The README of the plugin gives the result of each acceptance scenario.

### BREAKING CHANGE

- `lmt search` needs `KAGI_API_KEY`, and the local SearXNG service is gone.
  `lmt archive` replaces `lmt wayback` and `lmt commoncrawl`.
  A paid call needs an investigation folder.

### Feat

- add paid search, the archive command and long investigations (#167)

### Fix

- take the release notes from the changelog, because the tag does not exist yet (#154)

## v2.0.0 (2026-12-22)

### BREAKING CHANGE

- the plugin and the marketplace have the new name lost-media-toolkit, and the skill files and the scripts of version 1.2.1 are replaced.

### Feat

- replace the plugin with the Lost Media Toolkit (#59)
- start the plugin again from a clean base, and add the development harness (#48)

## v1.2.1 (2026-06-21)

The last full version of the old plugin, with MCP servers and one large skill.
The tag `v1.2.1` holds it.
