# 2026-12-20: research on the current guides for skills

A research report for PRD 0002, from an agent that the design session started.
The text is word for word, apart from the format and the name of one network.
A path under `/tmp` names a temporary folder that does not exist now.
PRD 0002 holds the decisions that are in force.

## Report: skill structure guidance for the lost-media-search redesign (research date 2026-12-20)

The earlier run left nine files in `/tmp/claude-1000/s/061605493989/scratchpad/guides/dl/`.
I checked them: they were valid copies fetched today, so I reused them.
I then downloaded more sources to the same folder.
The source index is `/tmp/claude-1000/s/061605493989/scratchpad/guides/SOURCES.txt`.

### Sources (key)

| ID | Source | Date or version |
|---|---|---|
| A1 | Anthropic, "Skill authoring best practices" (platform.claude.com) | no date on the page; fetched 2026-12-20 |
| A2 | Anthropic, Agent Skills overview | fetched 2026-12-20 |
| A3 | Claude Code docs, "Extend Claude with skills" | mentions CC v2.1.309; current CC is v2.1.353 (2026-12-18) |
| A4 | Claude Code docs, "Test plugins with evals" | needs CC ≥ v2.1.269 |
| A5 | claude.com/docs: skills how-to, plugin build, plugin platform support | fetched 2026-12-20 |
| A6 | anthropics/skills `skill-creator/SKILL.md` (485 lines, the same as the marketplace copy) | last commit 2026-03-06. The newer copy synced from claude.ai has 517 lines and uses the `claude plugin eval` case-folder format |
| A7 | Engineering blog, "Equipping agents for the real world with Agent Skills" | 2025-10-16, updated 2025-12-18 |
| A8 | "The Complete Guide to Building Skills for Claude" (PDF) | 2026-01-26 |
| S1 | agentskills.io: specification, best practices, descriptions, evals, scripts, client guide | spec git 2026-08-04; best practices git 2026-04-19; standard donated to AAIF/Linux Foundation 2026-11-04 |
| O1/O2/O3 | OpenAI: Codex "Build skills", plugin "Build skills", openai/skills `skill-creator` | Codex CLI 0.180-alpha (2026-12-18); skill-creator 2026-02-09 |
| M1 | Matt Pocock `writing-for-agents` plus SKILL-MECHANICS.md | mattpocock-skills 1.3.1 |

### 1. Size and depth

- **Size, facts.**
  A1, A3, S1, O3 and A5 all say to keep `SKILL.md` under 500 lines.
  S1 and A2 also give "<5000 tokens".
  A8 gives "under 5,000 words".
  No source sets a limit on the number of files.
  On claude.ai, one plugin can hold up to 5,000 files and 200 MB (A5).
- **One level deep, fact.**
  A1: "Claude might partially read files when they're referenced from other referenced files … might use commands such as `head -100`".
  The S1 spec and O3 give the same rule.
- **Softer sources, fact.**
  A6: "if you're approaching this limit, add an additional layer of hierarchy along with clear pointers".
  A7 calls linked files "the third level (and beyond)" and says bundled context is "effectively unbounded".
- **Tables of contents, fact.**
  A1 and O3 say to add one to a reference over 100 lines.
  A6 says over 300 lines.
  O3 says to add grep patterns for files over 10k words.
- **Current models, fact and judgement.**
  No source tests the "partial read" reason again with current models.
  In this Claude Code session, the Read tool returns up to 25k tokens per call, so the risk is lower in Claude Code.
  S1 says other harnesses can cut tool output at 10–30K characters.
- **My reading (judgement).**
  The rule limits chains of pointers.
  It does not limit folders.
  `references/media/tv.md` is one hop if `SKILL.md` names it.

### 2. One skill or several

- **Facts.**
  - S1: "too narrowly force multiple skills to load … conflicting instructions. … too broadly become hard to activate precisely."
  - O2: "Split workflows when they have different triggers, inputs, or success criteria."
  - A5: "Several focused skills combine better than one large skill."
  - M1: split off a model-invoked skill only for "a distinct leading word that should trigger it on its own … or another skill must reach it".
  - A8: check whether you have "more than 20–50 skills enabled simultaneously", and use skill "packs".
- **Listing budgets, facts.**
  - Claude Code (A3): `description` plus `when_to_use` is cut at 1,536 characters.
    The whole listing is about 1% of the context window.
    When the listing is too long, Claude Code removes the descriptions of the skills used least, but it keeps every name.
  - Spec: description ≤1,024 characters.
  - Codex (O1): names and locations use 2% of the window.
    **From CLI 0.176 Codex does not show descriptions by default**, so the skill name must carry the trigger.
- **Links between skills, facts.**
  M1 uses "call the Skill tool with 'codebase-design'".
  A model-invoked skill can hold reference that other skills share.
- **Shared files, facts.**
  - Claude Code gives `${CLAUDE_PLUGIN_ROOT}` for "resources shared between the plugin's skills" (A3).
  - In claude.ai chat, only "the skill's whole folder" goes into the sandbox (A5).
  - Anthropic's own docx, pptx and xlsx skills each carry a copy of `scripts/office/`.
  - Judgement: shared plugin-level files work only in Claude Code.

### 3. "Mode switch" against "handbook"

- **Facts.**
  - A3 names two content types: "Reference content" and "Task content".
  - A1 Pattern 2, "Domain-specific organization": `reference/finance.md` and similar files, a navigation list in `SKILL.md`, and grep commands.
  - A6: "organize by variant … `references/aws.md`".
  - O3: "keep only the core workflow and selection guidance in SKILL.md".
  - A1: "Bundle comprehensive resources … no context penalty until accessed."
  - S1: "Aim for moderate detail … Overly comprehensive skills can hurt."
  - A3: the body "stays in context across turns".
    After compaction it keeps only "the first 5,000 tokens".
- **Judgement.**
  The sources do not make you choose between the two.
  They support a slim `SKILL.md` (method, routing, gotchas) that sits above a large handbook in files the agent reads when needed.

### 4. Descriptions and triggering

- **Wording, facts.**
  - A1: "Always write in third person."
  - S1: "Use imperative phrasing … 'Use this skill when…'", and "Err on the side of being pushy".
  - A6: make descriptions "a little bit 'pushy'".
  - O1: say "when to use the skill and when to skip it".
  - A8: add negative triggers.
  - M1: front-load the leading word, and use one trigger per branch.
- **Who invokes, facts.**
  - Claude Code (A3): `disable-model-invocation: true` removes the description from context.
    `user-invocable: false` hides the skill from the `/` menu.
  - Codex: `agents/openai.yaml` `policy.allow_implicit_invocation: false`.
  - opencode and Cursor/Grok also read `disable-model-invocation`.
  - Gemini CLI asks the user to consent before a skill loads.

### 5. Style for strong models

- **Facts.**
  - A6: "explain … why … in lieu of heavy-handed musty MUSTs".
  - S1: "Reasoning-based instructions … work better than … ALWAYS/NEVER", "Provide defaults, not menus", "Gotchas sections", checklists, validation loops, "Favor procedures over declarations".
  - A1: degrees of freedom, consistent terminology, no time-sensitive information.
  - M1: "Prompt the positive"; negation makes the banned behaviour more available.
- **Conflicts with ASD-STE100 (judgement).**
  - M1 "leading words" (*relentless*, *tracer bullets*) are not STE-approved words.
  - STE WARNING and CAUTION headings are like the shouted rules that A6 tells you to avoid.
  - "Explain the why" fits STE descriptive sentences if each reason is in its own short sentence.
  - STE's consistent terms and imperative procedures match A1.

### 6. Scripts

- **When, facts.**
  - A1: "Prefer scripts for deterministic operations"; "Solve, don't defer".
  - S1: add a script when the agent writes the same logic again and again.
  - O2: "Do not add a script when instructions and existing tools can complete the task reliably."
- **Paths, facts.**
  - S1 says use relative paths because "the agent runs commands from there".
    This is not true in Claude Code.
  - A3 and A5: Claude Code and Cowork replace `${CLAUDE_SKILL_DIR}`.
    In claude.ai chat, "also keep the path readable relative to SKILL.md".
  - `${CLAUDE_PLUGIN_ROOT}` works only in plugin skills in Claude Code.
- **Dependencies, facts.**
  - S1: PEP 723 inline metadata with `uv run scripts/x.py`, plus `compatibility: Requires Python 3.14+ and uv`.
  - A1: "List required packages in your SKILL.md."
  - Network: the Claude API has none, claude.ai varies, Claude Code has full access (A2).
  - Script design (S1): no interactive prompts, `--help`, diagnostics to stderr, output of a predictable size.

### 7. Evaluation

- **Facts.**
  - A1: "Build evaluations first", "At least three evaluations", "Tested with Haiku, Sonnet, and Opus".
  - S1: `evals/evals.json`, start with 2–3 cases, compare with the skill and without it.
    For triggers, use about 20 queries run 3 times each, with a 0.5 threshold.
  - A4: `claude plugin eval` runs each case 3 times against a no-plugin baseline.
    Graders are `regex`, `tool_used`, `file_exists` and `llm`.
    It can gate CI, but it needs a key and every run costs money.
- **For a plugin with no AI in CI (judgement).**
  - In CI, check without a model: `claude plugin validate`, frontmatter rules from the spec, line count ≤500, every reference linked from `SKILL.md`, a table of contents over 100 lines, unit tests for the scripts, PEP 723 headers.
  - Keep `evals/` case folders in the repo.
    The maintainer runs `claude plugin eval` before each release and records the result in the pull request.

### 8. Portability

| Harness | Skill paths | Plugin format |
|---|---|---|
| Claude Code | `~/.claude/skills`, `.claude/skills`, plugin `skills/` | native |
| claude.ai chat / Cowork | account; plugin upload or marketplace | same `.claude-plugin` format. Skills load everywhere. Agents and hooks load only in Cowork. A top-level `bin/` blocks the install (A5) |
| Codex / ChatGPT | `.agents/skills` (cwd up to repo root), `~/.agents/skills` | its own `plugin.json` (Agent Plugins schema). It reads a "legacy-compatible" `.claude-plugin/marketplace.json` |
| Copilot | `.github`, `.claude`, `.agents` skills; `~/.copilot/skills` | `copilot plugin marketplace add` (from Pocock's README) |
| opencode | `.opencode`, `.claude`, `.agents` skills | not stated |
| Amp | `.claude/skills`, `~/.claude/plugins/cache/` | reads the Claude plugin cache, but the page does not say how |
| Gemini CLI | `.gemini/skills`, `.agents/skills` | extensions. **Replaced by Antigravity CLI on 2026-06-18** |
| Cursor | `.agents`, `.cursor`, `.claude`, `.codex` skills | `.cursor-plugin`. cursor.com docs now redirect to "Grok Build" |

- **Frontmatter, facts.**
  The standard fields are `name`, `description`, `license`, `compatibility`, `metadata` and `allowed-tools`.
  Fields such as `when_to_use`, `disable-model-invocation`, `context` and `paths` are Claude Code extensions.
  A claude.ai skill upload gives a hard error on fields that are not in the spec (A3).
- **Things to avoid (from the facts above).**
  Claude-only tool names (Read, Skill, Agent, AskUserQuestion), `${CLAUDE_*}` variables, `!` injection, `$ARGUMENTS`, and `$` before a digit (A5).

### 9. How much process a skill holds

- **Facts.**
  - S1: leave most edge cases to "the agent's own judgment".
  - A6: "always be flexible"; "Keep the prompt lean".
  - A1: Opus should "avoid over-explaining".
  - A3: put a rule that must always hold in a hook, and write guidance as standing instructions.
  - A8: a skill should "not assume it's the only capability available".
  - S1 client guide: subagents are "optional … only supported by some clients".
  - Pocock removed a skill because it was "no longer needed", and his README warns against tools that "own the process".
  - No source gives a file layout for working notes.
    Claude Code has `${CLAUDE_PLUGIN_DATA}` for data that must stay across updates.
- **Judgement.**
  Write any subagent or planning step with a condition, for example "if you can start parallel workers…".

### Candidate structures (all judgement)

| | A: one skill, routed handbook | B: 3–6 skills by phase or input | C: many small skills (15–30) |
|---|---|---|---|
| Triggering | one description and one name, and the name works in Codex | separate triggers: identify, find, analyse a file I have, preserve | many descriptions. Claude Code drops descriptions; Codex shows names only; A8 warns at 20–50 skills |
| Portability | the skill is self-contained, so it works in chat, Codex and all others | shared scripts need `${CLAUDE_PLUGIN_ROOT}` (Claude Code only), or a copy in each skill | as B, but worse |
| Fit to the guides | A1 Pattern 2, A6 domain organisation, M1 branching test | O2 and A5 "different triggers/inputs" | goes against S1 "too narrowly" |
| Risk | the router is always loaded; the description is limited to 1,024 characters | overlap and conflicting instructions; links between skills depend on the harness | the rigid cut the maintainer fears |

**Recommendation: structure A.**

- Use one model-invoked `lost-media-search` skill.
  `SKILL.md` stays at or under about 300 lines and holds intake, the core search loop, gotchas, and a routing table from situation to reference file.
- Put a flat or one-folder-deep `references/` under it.
  Name every file in `SKILL.md`, with a "when to read" line for each and a table of contents over 100 lines.
- Put PEP 723 scripts in `scripts/`.
- Do not cut the folders on three rigid axes.
  Media type, source and engine are branches inside one task, not separate triggers (M1).
  The routing table is the part that adapts, so it should route by the user's situation.
- Split off one or two self-contained satellite skills (for example, "analyse a media file that I have") only when trigger evals show a separate trigger or input.

### Where the sources disagree

- Depth: one level (A1, S1, O3) against "add an additional layer" (A6) and "third level and beyond" (A7).
- Table of contents: from 100 lines (A1, O3) against 300 lines (A6).
- Size: 500 lines or 5,000 tokens against 5,000 words (A8).
- Emphasis: A8 recommends "CRITICAL:" and "Repeat key points"; A6 and S1 say to avoid shouted rules.
- Reasons: S1 and A6 say "explain the why"; A3 says "State what to do rather than narrating how or why".
- Description voice: third person (A1) against imperative "Use this skill when" (S1).
- Script paths: relative paths (S1) against `${CLAUDE_SKILL_DIR}` (A3, A5).
- Split: "several focused skills combine better" (A5) against "too narrowly" (S1).
- Evals: A1 says "no built-in way to run" them, but A4 now provides `claude plugin eval`.

### What I could not verify

- Whether a claude.ai plugin upload refuses Claude Code-only frontmatter inside plugin skills.
  A3 says this only for skill uploads.
- Whether Cowork replaces `${CLAUDE_PLUGIN_ROOT}`.
- Whether Codex installs Claude-format plugins directly.
- How Copilot, Goose and Antigravity handle plugins and project paths.
- Why the Cursor docs redirect to Grok Build.
- Dates for the platform.claude.com pages.
- Any test of the "one level deep" reason with current models.
