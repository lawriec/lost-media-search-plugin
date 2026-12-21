# 2026-12-20: research on the plugin mechanics of Claude Code

A research report for PRD 0002, from an agent that the design session started.
The text is word for word, apart from the format and the name of one network.
A path under `/tmp` names a temporary folder that does not exist now.
PRD 0002 holds the decisions that are in force.

## Plugin facts from the current docs (read 2026-12-20, local Claude Code 2.1.353)

I downloaded the doc pages as raw markdown to /tmp/claude-1000/s/061605493989/scratchpad/plugin-facts/.
That folder was empty at the start, so I did not reuse anything from the earlier run.
I changed no repo files.

### 1. Components and manifest

- **What a plugin can hold:** `skills/`, `commands/` (older format), `agents/`, `hooks/hooks.json`, `.mcp.json` (also `.mcpb`/`.dxt` bundles), `.lsp.json`, `output-styles/`, `workflows/`, `themes/` and `monitors/monitors.json` (both under `experimental`), `bin/`, `channels`, mods (`modules` in hooks.json), and `experimental.evals`.
  A `CLAUDE.md` at the plugin root does not load, and `validate` warns about it.
- **Manifest fields:** `name` is the only required field.
  The others are `displayName`, `version`, `description`, `author`, `homepage`, `repository`, `license`, `keywords`, `metadata`, `defaultEnabled`, `engines` (v2.1.323+), `dependencies`, `network` (informational only), `userConfig`, `channels`, `types`, the component paths, and the directory-listing fields.
- **`userConfig`:** each option has `type` (string, number, boolean, directory or file), `title` and `description`, which are required.
  Optional keys are `required`, `default`, `options`, `multiple`, `sensitive` and `min`/`max`.
  An option is optional by default (`required` is false).
  - A sensitive value goes to the credential store.
    Other values go to `pluginConfigs` in settings.json.
  - `${user_config.KEY}` is substituted in MCP/LSP config, exec-form hook `args`, and skill/agent bodies.
    In skill and agent bodies only non-sensitive values are substituted; a sensitive value becomes a placeholder.
  - `CLAUDE_PLUGIN_OPTION_<KEY>` is exported to hook processes only.
    It is not exported to the Bash tool or to monitors.
  - The dialog opens at `/plugin` install (only when a required option has no default), at enable (when any option is unset), or with `/plugin configure`.
    `claude plugin install` never prompts; use `--config KEY=VALUE` or `claude plugin configure --values-stdin`.
- Docs: <https://code.claude.com/docs/en/plugins/manifest-reference.md>, <https://code.claude.com/docs/en/plugins/components.md>

### 2. Code at install, enable or session start

- **Install and enable:** a plugin cannot run its own code at install or enable.
  The only exception: for marketplace plugins, Claude Code installs npm/Bun dependencies that are pinned in a lockfile when it caches the plugin.
  Lifecycle scripts do not run, and the time limit is 60 s.
- **Python:** the loading page says to install Python dependencies "from a hook into the persistent data directory".
- **`SessionStart` hook:** runs on every new session, resume, clear, compact and fork.
  It supports `command` and `mcp_tool` hooks.
  The default timeout is 600 s, and your prompt waits until synchronous hooks finish.
  A hook can write `export` lines to `CLAUDE_ENV_FILE`, and those variables persist into later Bash commands.
  It can also return `reloadSkills`.
- **`Setup` hook:** runs only with `claude --init-only`, or with `-p --init` / `-p --maintenance`.
  The docs say a plugin cannot rely on it, and recommend "check on first use, install on miss".
- **Permissions and user experience:** plugin hooks, monitors and MCP/LSP servers run with full user rights, outside the sandbox, with no permission prompt.
  The user sees only a trust warning before install, plus a "Review what <plugin> can do" list.
  Calls to `bin/` executables are Bash tool calls, so the user's permission rules apply.
- **`${CLAUDE_PLUGIN_DATA}`:** this is `~/.claude/plugins/data/<id>/`.
  It is created on first reference, survives updates, and is deleted on uninstall unless the user passes `--keep-data`.
  The docs name "virtual environments, and caches" as uses.
  `${CLAUDE_PLUGIN_ROOT}` changes with each version.
- **`bin/`:** it is on the Bash tool's PATH while the plugin is enabled, after the user's own PATH entries.
- Docs: <https://code.claude.com/docs/en/hooks.md> (SessionStart, Setup, Timeouts), <https://code.claude.com/docs/en/plugins/loading.md#node-js-package-dependencies>, <https://code.claude.com/docs/en/plugins/security.md>

### 3. Path variables

- **Skill body:** `${CLAUDE_SKILL_DIR}` (the skill's own folder), `${CLAUDE_PLUGIN_ROOT}`, `${CLAUDE_PLUGIN_DATA}`, `${CLAUDE_PROJECT_DIR}`, `${CLAUDE_SESSION_ID}`, `${CLAUDE_EFFORT}`, and `$ARGUMENTS`/`$N`/`$name`.
  They are substituted in the SKILL.md markdown and in Bash rules in `allowed-tools`.
  Use the same path in both places to get no permission prompt.
- **Hooks:** `${...}` is substituted in `command`/`args`, and the variables are also exported to the process.
  In shell form, put the variable in double quotes.
- **Bash tool:** the variables are not in its environment.
- **Shared top-level `scripts/`:** yes.
  The skills page says `${CLAUDE_PLUGIN_ROOT}` is for "resources shared between the plugin's skills", so write `uv run "${CLAUDE_PLUGIN_ROOT}/scripts/x.py"` in the SKILL.md body.
- Docs: <https://code.claude.com/docs/en/skills.md#available-string-substitutions>, <https://code.claude.com/docs/en/plugins/manifest-reference.md#environment-variables>

### 4. Skills

- **Frontmatter:** `name`, `description`, `when_to_use`, `argument-hint`, `arguments`, `disable-model-invocation`, `user-invocable`, `allowed-tools`, `disallowed-tools`, `model`, `effort`, `context: fork`, `agent`, `background`, `hooks`, `paths`, `shell`, `metadata`, `license`, `compatibility`.
- **Uploads:** a claude.ai upload or the Skills API accepts only `name`, `description`, `license`, `compatibility`, `metadata` and `allowed-tools`.
  Any other key is a hard error.
- **Length limits:** in Claude Code, `description` + `when_to_use` is cut at 1,536 characters (`skillListingMaxDescChars`).
  The claude.com upload rules are `name` ≤64 characters (lowercase and hyphens, must match the folder) and `description` ≤1,024.
- **Listing budget:** 1% of the context window (`skillListingBudgetFraction`, or `SLASH_COMMAND_TOOL_CHAR_BUDGET`).
  When the listing is over budget, the least-used skills lose their descriptions first; names always stay.
  `skillOverrides` with `"name-only"` frees budget.
- **Namespacing:** `/lost-media-search:<dir-or-name>`.
  The bare `/name` also works if no other command has that name.
- Docs: <https://code.claude.com/docs/en/skills.md>, <https://claude.com/docs/skills/how-to.md>

### 5. Plugin subagents

- **Supported fields:** `name`, `description`, `model`, `effort`, `maxTurns`, `autoCompactWindow`, `tools`, `disallowedTools`, `skills`, `memory`, `background`, `omitClaudeMd`, `isolation: worktree`, `color`.
- **Ignored fields:** `permissionMode`, `hooks`, `mcpServers` and `initialPrompt`.
  Ship hooks and MCP servers at the plugin level instead.
- **Names:** `lost-media-search:<name>`, and subfolders add segments.
- **Delegation:** Claude can dispatch an agent by its namespaced name.
  The eval page confirms that `Agent` calls work with `my-plugin:code-reviewer`.
- Docs: <https://code.claude.com/docs/en/plugins/components.md#agents>, <https://code.claude.com/docs/en/sub-agents.md>

### 6. Evals and checks

- **`claude plugin eval`:** needs v2.1.269+.
  Each case is `evals/<case>/prompt.md` plus `graders/*.md`.
  Grader types are `regex`, `tool_used` (to check that a skill fired, use `tool: Skill`), `tool_order`, `file_exists`, `llm` and `baseline`.
  `claude plugin eval init` interviews you and writes the suite.
- **How a run works:** each case runs 3× with the plugin and 3× without it (baseline).
  Each run is a fresh isolated `claude -p` with its own temporary HOME and config.
- **Cost:** runs use your normal credentials and count against your plan or API bill.
  The summary shows a list-price estimate, and `--max-cost-usd` caps it.
  `--ablation none` halves the cost.
- **Bash grants:** granting Bash requires the OS sandbox (on Linux, `bubblewrap` + `socat`).
  Network is limited to the domains you grant with `--allow-tools "WebFetch(domain:…)"`.
- **Local use:** it runs locally on demand.
  CI is optional.
- **Output:** `evals/results/<ts>/report.html` and `aggregate-result.json`.
- **`/skill-doctor`:** a usage and context-cost report per skill (v2.1.252+).
- **Other checks:**
  - `claude plugin validate [--strict] [--json] [--profile directory]`: checks plugins, marketplaces, or a directory of skills/agents.
  - `claude plugin details`: component inventory and token cost.
  - `claude plugin tag`: checks the release tag.
  - `/doctor`.
  - The `skills-ref` tool, for the Agent Skills spec.
- Docs: <https://code.claude.com/docs/en/plugin-evals.md>, <https://code.claude.com/docs/en/skills.md#find-unused-skills>

### 7. Desktop and Cowork

- **Desktop Code tab:** this is Claude Code, so every component works there.
- **Cowork / chat:** they install from the Plugins page (Discover, a Git-repo marketplace, or a zip upload).
- **Component support:**
  - Skills: load in chat, Cowork and Claude Code.
  - Agents and hooks: load in Cowork.
    Chat ignores them, except in the unified experience.
  - Local MCP servers: load only when the Cowork session runs on your computer.
  - MCP servers that use `${user_config.*}`: ignored when the option has no default.
    Cowork does not prompt for values.
  - LSP, output styles, themes, `settings`: ignored.
  - A top-level `bin/`: makes claude.ai and Cowork refuse the whole plugin.
- **Where code runs:** Cowork tasks now run in the cloud, in an isolated, temporary environment per session that cannot reach your home or company network.
  Tasks on your computer are "Legacy" and run in a local VM.
- **Network for the local VM:** set in Settings > Capabilities.
  The levels are none / an added-domain list / "Standard download sites only" (common registries and github.com, download-only) / any website.
  On Team and Enterprise the admin sets it.
- **Skill paths there:** Cowork substitutes `${CLAUDE_SKILL_DIR}`.
  In chat, only the skill folder is copied into the code-execution sandbox, so keep relative paths.
- **Limits:** 200 MB uncompressed per plugin.
  The file limit is 20,000 on the Cowork page but 5,000 on the platform-support page; the two pages disagree.
- Docs: <https://claude.com/docs/plugins/platform-support.md>, <https://claude.com/docs/cowork/safety.md>, <https://claude.com/docs/cowork/guide/network-access.md>, <https://claude.com/docs/cowork/guide/plugins.md>

### 8. Release

- **Version:** the version order is: manifest `version`, then the marketplace entry `version`, then the commit SHA (12 characters) for git sources.
  With a pinned `version`, users stay on the cached copy until you change it.
- **No version:** users track commits.
  In that case, drop `--strict`, because a missing version is a warning.
- **Channels:** two marketplaces pointing at different refs (`stable` / `latest`), or users add `repo#ref`.
- **Pre-release:** pre-release versions are skipped only in dependency tag resolution.
  There is no pre-release channel.
- **claude.ai-hosted marketplaces:** claude.ai's own recorded version is used there.
- Docs: <https://code.claude.com/docs/en/plugins/loading.md#versions-and-updates>, <https://code.claude.com/docs/en/plugins/host-marketplace.md#run-release-channels>, <https://code.claude.com/docs/en/plugins/publish.md>

### 9. Other harnesses

- Skills follow the open Agent Skills spec (agentskills.io), which "works across multiple AI tools".
  Only the six spec fields are portable; body features such as `!` injection are Claude Code-only.
- The docs name Codex, Gemini CLI and Cursor only for `/import`, which brings their config into Claude Code.
- Docs: <https://code.claude.com/docs/en/skills.md>, <https://claude.com/docs/skills/overview.md>, <https://code.claude.com/docs/en/commands.md>

### What the docs do not say

- What `${user_config.X}` becomes in a skill body when an optional value is unset.
- How a Bash-run script gets a sensitive value.
  The docs give no direct way.
  A SessionStart hook could copy `CLAUDE_PLUGIN_OPTION_X` into `CLAUDE_ENV_FILE`; I inferred this pattern and did not test it.
- Whether `${CLAUDE_SKILL_DIR}` / `${CLAUDE_PLUGIN_ROOT}` are substituted in reference files that the model reads later.
  The docs name only the SKILL.md body and `allowed-tools`.
- Whether `${CLAUDE_PLUGIN_ROOT}`, `${CLAUDE_PLUGIN_DATA}` or `userConfig` work in Cowork, and whether a shared top-level `scripts/` is available in chat.
- Whether the `agent:` field (with `context: fork`) accepts a plugin-scoped agent name.
  The docs list only built-ins and `.claude/agents/`.
- Whether one skill can formally load another skill.
- Whether plugin `skills/` is scanned recursively for nested folders.
  `agents/` is.
- What Cowork cloud has preinstalled (Python, `uv`), whether PyPI counts as a "common package registry", whether the network allowlist also applies to cloud tasks, and whether model downloads are allowed.
- Any Claude Code-side length limit on skill `name`.
- That `${CLAUDE_PLUGIN_DATA}` is fresh in each eval run.
  I inferred this from the temporary HOME, so a uv venv would be rebuilt on each run.
- Whether Codex CLI, Gemini CLI or other tools read a Claude Code plugin. agentskills.io has a client list, but the page renders with JavaScript and I could not read it.
- What the `settings` component in the platform-support table holds.
- Which eval version to trust: the docs say v2.1.269+, but my offline reference says 2.1.198+.
  Your 2.1.353 meets both.
