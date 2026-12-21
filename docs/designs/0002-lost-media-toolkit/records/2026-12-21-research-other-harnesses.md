# 2026-12-21: research on one plugin in other harnesses

A research report for PRD 0002, from an agent that the design session started.
The text is word for word, apart from the format and the name of one network.
A path under `/tmp` names a temporary folder that does not exist now.
PRD 0002 holds the decisions that are in force.

## Report: can one Claude plugin work in other products (research 2026-12-21)

### Short answer

The skill folder (`SKILL.md`, reference files and a Python package run by `uvx`) is the portable part.
The proof is a test: the same folder ran in Claude Code and in Codex CLI.
Hooks, `userConfig` and `${CLAUDE_*}` variables are Claude Code-only.
In sandboxed products, network access and a writable uv cache are the most likely points of failure.

All prototype files are in /tmp/claude-1000/s/061605493989/scratchpad/harness/ (the plugin is `proto/`, a Claude-format marketplace is `mkt/`, and the run logs are `run*.json*`, `codex*.jsonl` and `hook-log.txt`).
Most doc pages have no date.
I read each one on 2026-12-21.
Where a page showed only "Updated N days ago", the table says so.

### 1. Product table

| Product | Loads our skill? How installed | Code execution and network | uv / pip | Built-in browser | Evidence |
|---|---|---|---|---|---|
| Claude Code 2.1.353 | Yes. `claude plugin install`, `/plugin marketplace add owner/repo`, or `--plugin-dir` | Local shell, with the user's network | The user's own uv | No (Claude in Chrome or Playwright MCP are separate) | Test: runs 1–3 |
| Claude chat (claude.ai) | Skills load. Add a GitHub marketplace on the Plugins page, or **Upload plugin** (zip). A top-level `bin/` makes the plugin refused. Hooks are ignored. | Sandbox. Free/Pro/Max/Ultra: network on. Team: package managers only. Enterprise: off by default. "All domains" is an option. The package-manager list has PyPI, npm and github.com, not Hugging Face. | pip named. uv not documented. | Only through Claude Desktop or Claude in Chrome | claude.com/docs/plugins/platform-support; support.claude.com/en/articles/12111783 (no date) |
| Cowork (cloud tasks) | Skills, hooks and agents load. A GitHub marketplace (`owner/repo`) or an upload. Limits: 200 MB, 25 marketplaces. | Cloud sandbox. Settings choose None, "Standard download sites" (registries and github.com, download-only) or Any website. | pip and registries yes. uv not documented. | Built-in browser (needs Desktop open) or Claude in Chrome (works with Desktop closed) | claude.com/docs/cowork/guide/network-access, /cowork/surfaces, /cowork/guide/plugins, /cowork/built-in-browser |
| Codex CLI 0.177.3 | Yes. `.agents/skills/` in the repo, or `codex plugin marketplace add owner/repo` then `codex plugin add name@market`. It reads `.claude-plugin/marketplace.json` and `.claude-plugin/plugin.json`. | Default `workspace-write` sandbox: no network, and `~/.cache/uv` is read-only | The user's uv, if the sandbox lets it run | No (the ChatGPT desktop app has a Browser plugin) | Test: codex1, codex2, plugin add; developers.openai.com/plugins/build/plugins |
| Codex cloud | "Skills stored in your repository are available in cloud tasks." No personal skills. | Setup script has network. Agent phase: off, a package-manager preset (PyPI, GitHub, no Hugging Face) or unrestricted. VM state is kept for 7 days. | Installed by the setup script | No | learn.chatgpt.com/docs/environments/cloud-environments |
| ChatGPT app (Chat/Work) | Skills (upload, editor or shared) on Business, Enterprise and Edu. Plugins from the Plugin Directory. An admin can import a GitHub marketplace, including `.claude-plugin/marketplace.json` and `plugin.json`. A plugin with local MCP is "Desktop only". | Container. A Jan 2026 test found no general outbound network, and pip/npm through an OpenAI proxy (`UV_INDEX_URL` set). Dec 2026 status is not confirmed. | pip yes; uv not certain | Yes. **Cloud browser** (paid plans, asks per site, can take a sign-in) and a desktop built-in browser. No doc says a skill can drive it. | help.openai.com/en/articles/20001066 and /20001504 ("updated 18–20 days ago"), /20001280; openai.com/index/chatgpt-for-your-most-ambitious-work (2026-07-09, update 2026-12-14); simonwillison.net/2026/Jan/26/chatgpt-containers |
| Antigravity CLI (`agy`, replaced Gemini CLI 2026-05-19) | `agy plugin install https://github.com/owner/repo`. The older form was `gemini skills install <git> --path …`. | Local | Local | No | developers.googleblog.com (transition post); the superpowers README |
| GitHub Copilot CLI | `copilot plugin marketplace add owner/repo`, then `copilot plugin install p@m`. It reads Claude manifests. | Local | Local | No | mattpocock ADR 0002 (2026-10-07 update); the superpowers README |
| Cursor | `/add-plugin <name>` from its marketplace, or `npx skills add owner/repo -a cursor` | Local | Local | Its IDE browser (not tested) | The superpowers and mattpocock READMEs |
| opencode | Reads `.claude/skills`, `.agents/skills` and `~/.claude/skills` directly | Local | Local | No | opencode.ai/docs/skills |

### 2. Does a Claude plugin work elsewhere? Yes, for skills, with small edits

- **mattpocock/skills** (local copy 1.3.1).
  It claims Claude Code (official marketplace), Codex, Copilot CLI/VS Code, Gemini CLI, and cursor/opencode/others through `npx skills`.
  - For portability it uses one `.claude-plugin/plugin.json` with an explicit `skills` array, and the repo is its own marketplace.
  - ADR 0002, 2026-10-07 update: Codex now accepts the array and falls back to `.claude-plugin/`.
    "Codex still drops symlinks."
    Copilot "Installed 27 skills" from the same manifests.
  - Each skill has an `agents/openai.yaml` beside `SKILL.md`, with Codex UI metadata and an invocation policy that pairs with `disable-model-invocation`.
  - Skills call other skills by name ("Call the Skill tool with …"), not with a `/` command or a `../` path.
  - None of its skills ship a Python toolkit.
- **obra/superpowers** (341k stars, pushed 2026-12-18).
  It claims about 15 harnesses: Claude Code, Codex app/CLI (in the official openai/plugins marketplace), Cursor, Antigravity, Gemini, Copilot, opencode, Pi, Kimi, Grok and others.
  - It has one manifest folder per harness (`.codex-plugin`, `.cursor-plugin`, `gemini-extension.json`, …).
  - `skills/using-superpowers/references/<harness>-tools.md` maps tool names for each harness.
  - Its 2026-05 "platform-neutral prose" specs replace "Claude" with "the agent" and tool names with action words.
  - It also notes that OpenAI's vendored rewrite of the pack was wrong in places.
- **anthropics/skills** (pushed 2026-12-17).
  It claims only Claude Code (`/plugin marketplace add anthropics/skills`), claude.ai and the API.
  - Its scripts use plain relative paths such as `python scripts/office/…`.
    That is the agentskills.io convention: paths are relative to the skill root, and the client gives the skill's base folder.
- None of the three claims ChatGPT chat or Cowork as a tested surface for bundled code.

### 3. Prototype results

**B1: ways to run the CLI** (uv 0.14.0, `toolkit/` with click and a `[speech]` extra, tomli-w)

| Form | Cold | Warm | Extra | Read-only skill folder | Code change |
|---|---|---|---|---|---|
| `uvx --from <skill>/toolkit demo-kit info` | 1.16 s | 0.08 s | `uvx --from "<path>[speech]"` 0.49 s, then 0.08 s | **Works**, writes nothing to the folder | **Stale** at the same version. A version bump rebuilds (0.42 s). The fix is `[tool.uv] cache-keys = [{file="pyproject.toml"},{file="src/**/*.py"}]` (tested) or `--refresh-package demo-kit`. |
| `uv run --project <path> demo-kit info` | 2.31 s | 0.13 s | `--extra speech` works, but the extra stays installed after (inexact sync) | **Fails**: it writes `.venv` and `uv.lock` into the skill folder (Permission denied) | Editable, so changes show at once |
| `uv tool install <path>` then `demo-kit` | 0.93 s | 0.11 s | `"<path>[speech]"` re-resolves without `--force` | n/a | A version bump, an extra change and a code-only change all reinstalled with no flag in uv 0.14 |
| PEP 723 `uv run info.py` | 0.53 s | 0.09 s | n/a | Works | n/a |

About `uv tool install`: the default bin folder is `~/.local/bin`.
It is on this user's PATH, but not on the PATH of a clean login shell (`env -i bash -l`). uv warns about it and gives the `export PATH` or `update-shell` hint.
It also needs a writable `~/.local/share/uv/tools`.

**B2: Claude Code** (`claude -p … --plugin-dir proto --model sonnet`, started from an empty temp folder)

- `${CLAUDE_SKILL_DIR}` in the body **was substituted** with the absolute skill path.
- The Skill tool loaded with no flag.
- With no permission flags, the Bash call was denied (`permission_denials` lists it) and the agent stopped.
- With `--allowedTools "Bash(uvx *)"`, the agent ran `uvx --from "/…/skills/demo-toolkit/toolkit" demo-kit info` and reported the JSON.
  Cost was about $0.08 and 4 turns.
- Run 3 used the neutral wording with no variable.
  The agent called the Skill tool and resolved `<skill folder>` correctly.

### B3: `userConfig`

- No real settings were changed.
  - The non-sensitive value came from `--settings flag.json` with `{"pluginConfigs":{"demo-plugin@inline":{"options":{…}}}}`.
    Flag settings worked, even though the docs say "User or managed".
    The hook received `CLAUDE_PLUGIN_OPTION_DEMO_REGION` and wrote it to `CLAUDE_ENV_FILE`.
    The CLI run by the Bash tool printed `demo_region:"from-flag-settings"`.
  - The sensitive value used a temporary `CLAUDE_CONFIG_DIR`: `claude --plugin-dir proto plugin configure demo-plugin@inline --values-stdin`.
    The value went to `cfgdir/.credentials.json`; the non-sensitive one went to `settings.json`.
- That temporary folder has no login, so no model run was possible there.
  I did not copy your credentials, because a copied OAuth token can break the real login.
- The SessionStart hook still ran before the auth error.
  It received `CLAUDE_PLUGIN_OPTION_DEMO_TOKEN` and wrote `export DEMO_TOKEN=…` to the env file.
  The env-file-to-Bash link is proven by B3's non-sensitive run, so the whole chain works.
- **Problem 1:** that env file is mode 664, so the secret sits on disk where other users can read it.
  The hook must set `umask 077`.
- **Problem 2:** a `default` in `userConfig` was **not** exported when the user set no value (run 1).
  The script must apply its own defaults.
- The plain route works: `DEMO_PLAIN=plain-ok claude -p …` reached the Bash tool (`plain_var:"plain-ok"`).

### B4: Codex

- `.agents/skills/demo-toolkit/` in a temp folder, run with `codex exec --ephemeral --ignore-user-config --skip-git-repo-check -s workspace-write … < /dev/null`.
  Without `</dev/null` it waits for stdin.
- Codex found the skill and read `SKILL.md`.
  `${CLAUDE_SKILL_DIR}` **stayed literal**, and the agent quoted it as is.
  The agent still built the correct absolute path from the prose "the folder that holds this SKILL.md".
- uvx failed in the default sandbox: DNS failure to PyPI and a read-only `~/.cache/uv`.
  The agent then spent many steps copying your uv cache into `/tmp` to run offline, and it succeeded.
  I deleted those `/tmp` folders.
- With `-c sandbox_workspace_write.network_access=true --add-dir ~/.cache/uv`, it still needed `UV_TOOL_DIR="$(mktemp -d)"`, then succeeded.
- **Plugin route, with a temporary `CODEX_HOME`:** `codex plugin marketplace add <local repo with .claude-plugin/marketplace.json>`, then `codex plugin add demo-plugin@demo-market`.
  This installed to `codexhome/plugins/cache/demo-market/demo-plugin/0.1.0`.
  `codex debug prompt-input` then listed `demo-plugin:demo-toolkit` in the skill catalog, so Codex reads a pure Claude-format plugin with no Codex manifest.

### B5: `claude plugin validate`

- It passes.
  It says nothing about the Python package in the skill folder.
  It lists "Provides: hooks, skills" and "Hosts not declared: `network.hosts`".
  That field is information only (CC ≥ 2.1.328).
- With `--strict`, the directory profile needs README, LICENSE and author; an icon is a warning.

### 4. Recommendation

- **Path wording:** do not use `${CLAUDE_SKILL_DIR}` in the body.
  Write: "The skill folder is the folder that holds this SKILL.md.
  All paths are relative to it.
  Give tools the absolute path."
  This worked in both harnesses and follows agentskills.io.
- **How to start the toolkit:** `uvx --from "<skill folder>/toolkit[extra]" lost-media <cmd>`.
  - It writes nothing to the skill folder, so it is safe in read-only plugin caches.
  - Add `cache-keys` in pyproject.
  - Do not use `uv run --project` (writes into the plugin) or `uv tool install` (PATH and state).
- **Fallback text in `SKILL.md`:**
  - If `uvx` is missing, install it with `pip install uv`.
  - If uv cannot write its cache, set `UV_CACHE_DIR` and `UV_TOOL_DIR` to a folder under the working directory.
  - If PyPI cannot be reached, tell the user what network setting to turn on (Cowork "Standard download sites", Codex `network_access`).
- **Secrets:** read plain environment variables only.
  Keep `userConfig` and the hook as an optional Claude Code convenience, with `umask 077` and defaults applied in code.
- **Packaging:**
  - No top-level `bin/`.
  - Keep the package inside the skill folder, because chat copies only that folder.
  - Optionally add `agents/openai.yaml`.
- **Allow rule:** for Claude Code, add an `allowed-tools: Bash(uvx *)` style rule only if it fits the upload frontmatter limit.

### 5. Hand tests for you, and what I could not verify

1. claude.ai chat: **Upload plugin** (zip of the plugin folder).
   Ask for the demo info.
   Check that uvx is present or that `pip install uv` works, and that PyPI is reachable on your plan.
2. Cowork: **Add marketplace** `owner/repo`.
   Run one task with "Standard download sites", then one with "Any website".
   Check that the hook runs and whether `CLAUDE_PLUGIN_OPTION_*` is set (Cowork does not prompt for values).
3. Cowork: ask Claude to open a page in the built-in browser, then process a download with the toolkit.
4. ChatGPT (Business/Edu or the desktop app): upload the skill folder, run uvx, and check pip/uv and outbound HTTP.
   Ask an admin to import the GitHub marketplace.
5. Codex cloud: put the skill in the repo, use the package-manager preset, and run the CLI.

I could not verify:

- ChatGPT container network and uv as of Dec 2026 (the only test report is from Jan 2026).
- Whether Cowork's cloud sandbox has uv preinstalled.
- A model run with the sensitive value (blocked by auth).
- Codex hooks from a Claude plugin.
- Antigravity, Copilot and Cursor (docs and READMEs only).

Side effects:

- Your `~/.claude/session-env` got normal session files from the test runs.
  I removed `~/.claude/plugins/data/demo-plugin-inline`.
- Codex wrote to `/tmp` during the tests; I deleted those folders.
- 3 `claude -p` runs and 2 `codex exec` runs in total.
