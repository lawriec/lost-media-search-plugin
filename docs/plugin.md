# The plugin

The plugin and the marketplace have the name `lost-media-toolkit`.
The plugin is in `plugins/lost-media-toolkit/`, and its skill `lost-media-search` holds the toolkit in `skills/lost-media-search/toolkit/`.
`docs/toolkit.md` tells how the toolkit works.

The plugin folder holds `.claude-plugin/`, `.codex-plugin/`, `assets/`, `skills/` and `README.md`.
It can also hold `scripts/`, and no other entry.
`harness plugin-contents` checks this, and it also stops an `AGENTS.md` or a `CLAUDE.md` at any depth.
The plugin has no MCP server, no hooks and no folder `bin/`: Claude chat and Cowork refuse a plugin with a top-level `bin/`.

## How a user gets the plugin

- `README.md` is for a person: what the product is, what an agent needs, the set-up for Claude Code, and the choices of the user.
  It names Claude Code and tells little about each other app, because the toolkit is a skill with a command-line tool, and the facts of an app change quickly.
- `INSTALL.md` is for an agent that installs the plugin: the steps for each harness, the check with `lmt doctor`, the two keys, the optional settings and the permission mode.
- `plugins/lost-media-toolkit/README.md` ships with the plugin.
  It is for a user who has the plugin: how to start, what the skill does, the toolkit and the keys.
  The results of the acceptance tests are in `acceptance/README.md`, because they are for a contributor.
- The address of the repository is in `README.md` and one time in `INSTALL.md`, and in no other live file.

## The manifests and the icon

The plugin has one manifest for each product, and the paths of the pictures in the two files start at the plugin folder:

| Manifest | Who reads it | Its fields for the display |
| --- | --- | --- |
| `.claude-plugin/plugin.json` | Claude Code | `displayName` and `icon` ([documentation](https://code.claude.com/docs/en/plugins-reference)) |
| `.codex-plugin/plugin.json` | Codex | `displayName`, `shortDescription`, `developerName`, `brandColor`, `composerIcon` and `logo`, in the object `interface` ([documentation](https://developers.openai.com/plugins/deploy/submission)) |

- Codex also accepts a `plugin.json` at the top of the plugin folder, and its [documentation](https://developers.openai.com/plugins/build/plugins) recommends that place for a new plugin.
  This plugin uses `.codex-plugin/`, so that each manifest is in the folder of its product.
  The documentation names this place a fallback that stays supported.
- The Codex manifest has the fields that Codex uses for the display, and not each field that a submission to the plugin directory of OpenAI needs.
- When the two manifests disagree, Codex CLI uses the version of `.codex-plugin/plugin.json`.
- The display name is "Lost Media Toolkit", and the brand colour is `#0F3F3D`, which is the background of the icon.
- The icon is a magnifying glass with a film reel as its lens and a strip of film as its handle.
  `assets/icon.svg` is the source.
  `assets/icon.png` is the same picture with 512 by 512 pixels and a transparent outside, so make it again after each change of the source.
- The title of `README.md` is a banner, with the picture of the icon and the name.
  The file is `docs/assets/banner.svg`, outside the plugin, because a user of the plugin does not need it.
- Claude Code does not use `icon` when it loads the plugin: the field is for the plugin directory of Anthropic.

A test on 2026-12-26 with Claude Code 2.1.358 and Codex CLI 0.180.0 installed the plugin from a local marketplace in each one:

- Each one loaded the skill, and showed the display name in its plugin menu.
- Codex CLI resolved the brand colour and the two pictures, and its menu shows no picture.
- No test shows where the desktop apps and the cloud apps show the icon.

## The harnesses

The skill folder is complete by itself, so a harness that copies only this folder also gets the toolkit.
These facts are from the documentation of each product, or from a test where the text says so (checked 2026-12-22).

| Harness | How it gets the skill | Where commands run |
| --- | --- | --- |
| Claude Code | `claude plugin marketplace add` and `claude plugin install` ([documentation](https://code.claude.com/docs/en/plugins/install)) | The computer of the user |
| Claude desktop app, Code tab | The plugins that the user installed in Claude Code, for local sessions ([documentation](https://code.claude.com/docs/en/desktop)) | The computer of the user |
| Claude chat and Cowork | At `https://claude.ai/customize/plugins`: a marketplace from GitHub, or an upload ([documentation](https://claude.com/docs/plugins/overview)) | A cloud computer. Older tasks, and some sessions on a Team or Enterprise plan, run in a virtual machine on the computer of the user ([documentation](https://claude.com/docs/cowork/surfaces)) |
| Codex CLI | `codex plugin marketplace add` and `codex plugin add`, or a folder in `~/.agents/skills/` ([documentation](https://learn.chatgpt.com/docs/build-skills)) | The computer of the user, in a sandbox |
| ChatGPT desktop app | The plugin that the user installed in Codex CLI, from `~/.codex/plugins/` (a test on 2026-12-24). Also a marketplace file of an open repo ([documentation](https://developers.openai.com/plugins/build/plugins)), or a folder in `~/.agents/skills/` ([documentation](https://learn.chatgpt.com/docs/build-skills)) | The computer of the user for a local chat, in the same sandbox |
| ChatGPT on the web | A ZIP file, or an import of the marketplace by an administrator of a workspace ([documentation](https://help.openai.com/en/articles/20001256)) | A cloud computer |

Claude Code and Codex CLI read the same marketplace file, `.claude-plugin/marketplace.json`, and each one reads its own manifest of the plugin.

A test with Claude Code 2.1.355 and Codex CLI 0.177.3 installed the plugin from GitHub in each one.

**The network.**

- Only Claude Code gives a command the network of the user with no setting.
  In a test by hand on 2026-12-24, the toolkit reached no wiki in Codex CLI, in the ChatGPT desktop app and in Cowork before the user permitted it.
- The sandbox of Codex stops the network by default ([documentation](https://learn.chatgpt.com/docs/agent-approvals-security)), and the cache of uv was read-only there in a test.
  `INSTALL.md` gives the lines of the configuration.
- Claude chat and Cowork have levels ([documentation](https://claude.com/docs/cowork/guide/network-access)).
  The level for package sites reaches package registries and github.com, and not the sites that a search needs.
  The open level has the name "Any website", or "All domains" on a Team or Enterprise plan, and with it the toolkit reached the Lost Media Wiki in the test.
  By default, the network is on for package sites on a Free, Pro, Max, Ultra or Team plan, and off on an Enterprise plan ([documentation](https://support.claude.com/en/articles/12111783)).
- ChatGPT Work in the cloud has the setting "Work network access" ([documentation](https://learn.chatgpt.com/docs/sandboxing)).

**The key.**

- In Claude Code, `env` in `~/.claude/settings.json` reaches each command, also in the Code tab of the desktop app.
  A line in the profile of the shell needs a new start of the harness.
- Codex gives a command each variable of the shell, also one with `KEY` in its name.
  A test of version 0.177.3 with an invented value showed this.
  With `ignore_default_excludes = false` in its configuration, Codex removes such a variable.
- Claude Code, Codex CLI and a local chat of the ChatGPT desktop app read the `.env` file of the toolkit in a test on 2026-12-24, also in the sandbox of Codex.
- The documentation of Claude chat, of Cowork and of ChatGPT Work gives no place for a variable of the user, and their cloud computer does not have the home folder of the user.
  A new Cowork task of a Pro, Max or Ultra plan always starts in the cloud ([documentation](https://claude.com/docs/cowork/surfaces)).
- The setting `userConfig` of a plugin does not give a key to `lmt`: Claude Code gives a secret value only to hooks and servers ([documentation](https://code.claude.com/docs/en/plugins-reference)).

**The skill in the context.**

- Codex gives the model only the name and the place of each skill at the start, and not the description.
  So the name `lost-media-search` must tell the task, and a user can also name the skill.
- Codex loads a new plugin only in a new session, and Claude Code also loads it with `/reload-plugins`.
- In the scenarios of `acceptance/`, the agent of each harness selected the skill from the words of the user, with no name of the skill.

**Permissions.**

- In Claude Code, a rule for `uvx` permits a start command that has the full path of the skill folder.
  Claude Code asks the user again for a command that sets a variable, or that joins `lmt` with another command, such as `cd`.
  It also asks before the agent reads a reference file of the skill, which is outside the folder of the user.
- In a session with nobody to answer, such a command stops, and the agent then runs single commands.
- The permission modes in which a model checks each action, from the documentation of each product (2026-12-23), or from a test where the text says so:
  - Claude Code: auto mode, which a new session in a terminal has by default since version 2.1.283.
    The Code tab of the Claude desktop app has "Auto" in its mode selector.
    In a run with `claude -p` on 2026-12-23, auto mode refused no command.
  - Codex CLI: "Approve for me" in the menu of `/permissions`, or `approvals_reviewer = "auto_review"`, with `approval_policy = "on-request"`.
    These keys work for a new session and for one that continues.
    `codex`, `codex resume` and `codex exec` have the option `--approve-for-me`, and `codex exec resume` refuses it (version 0.177.3).
    `codex exec` ran the toolkit with these keys on 2026-12-23, in two runs.
    The command `/approve` is different: it permits one more try of an action that the review refused.
  - ChatGPT desktop app: "Approve for me" is the default.
  - Cowork: "Auto" is the usual start on a Pro, Max, Ultra or Team plan, and not on an Enterprise plan.
  - The documentation of ChatGPT on the web and of Claude chat gives no such mode.
  - No test shows if one of these modes permits the start command of the toolkit each time.

**The browser.**

- Claude Code in a terminal uses the Claude in Chrome extension, on a paid plan.
  It is the real browser of the user, with all of its sign-ins.
- The Code tab of the Claude desktop app and the ChatGPT desktop app have a built-in browser.
  It has a separate profile, which keeps the sign-ins that the user makes there.
  The ChatGPT extension uses the real browser of the user.
- Codex CLI has no browser, but it has a web search, and the agent opens a page with `lmt browser`.
- Claude chat and Cowork have the built-in browser of the desktop app, or Claude in Chrome.
- ChatGPT on the web has a cloud browser, with a session in which the user can sign in.
- The browsers of Claude refuse Reddit (2026-12-23).

**A temporary configuration folder.**

- `CLAUDE_CONFIG_DIR` and `CODEX_HOME` select one, and an install there does not change the configuration of the user.
  It has no sign-in, so a session cannot run from it before the user signs in.
- `acceptance/README.md` gives the commands for a session that loads the plugin from such an install, and not the settings, the skills and the other plugins of the user.
  For Codex, these commands use the folder `.agents/skills/`, so the acceptance runs do not test the plugin from `codex plugin add`.
  The test by hand on 2026-12-24 used the install from the marketplace.
  Codex also reads the `AGENTS.md` in the usual `CODEX_HOME`, and no option of version 0.177.3 that we tested leaves it out.

**Sound and video.**

- The documentation of Claude names text and images as the input of [the models](https://platform.claude.com/docs/en/about-claude/models/overview).
- GPT-6.3 Astra understands [video](https://help.openai.com/en/articles/20001708) in ChatGPT Work and in Codex, on a Plus, Pro, Business or Enterprise plan, and its [model page](https://developers.openai.com/api/docs/models/gpt-6.3-astra) names sound as an input.
  The documentation does not say that Codex CLI opens such a file.
  In one test with Codex CLI 0.177.3, the agent gave short WAV parts of a film to the model and wrote correct words and times.
  In a second test of the same task, it did not do this, and it said that it could not check the words by ear.
- `lmt ask` and `lmt transcribe` do not depend on the model of the harness.

A person tested the toolkit by hand on 2026-12-24 in Claude Code, Codex CLI, the ChatGPT desktop app, and the part of the Claude desktop app that joins chat and Cowork, and it worked in each one.
The versions of the apps were not recorded.
The tests in the ChatGPT desktop app and in Cowork ran with automatic approval, and these tests do not prove a long run.
No test ran in the Code tab of the Claude desktop app or in ChatGPT on the web.
The documentation of the two cloud computers does not say if uv is there, but the toolkit started in Cowork.
`acceptance/hand-tests.md` is the checklist for a test by hand in the desktop apps and the cloud apps.

## How the plugin loads in development

The option `--plugin-dir` loads the plugin from a checkout or a worktree, for one session of Claude Code.

- **As a user sees it.**
  `uv run task try` starts Claude Code in an empty temporary folder with the plugin of your current worktree.
- **In the repo.**
  `claude --plugin-dir plugins/lost-media-toolkit` in the folder of the repo also reads `AGENTS.md`, so it is a developer session.
  After you edit the plugin, run `/reload-plugins` in the session.

In such a session, the plugin of the checkout replaces an installed one.
For your own searches, install the plugin from GitHub, as `README.md` tells.

Do not register a checkout as a marketplace.
Claude Code keeps one source for each marketplace name on the computer, so the checkout then replaces GitHub in each project.

## The licence

The licence is MIT.
Its text is in `LICENSE` at the repo root, and that file is the source.
`.claude-plugin/plugin.json`, `marketplace.json`, the `pyproject.toml` of the toolkit, the `pyproject.toml` at the repo root and the frontmatter of `SKILL.md` name it in the field `license`.
The licence asks that its text goes with each copy, and a harness can copy only the skill folder.
Thus the skill folder holds a copy, `LICENSE`, and the hook `licence copy` (`harness copies`) fails when it is not equal to the source.

## Versions

The plugin version is in the two manifests of the plugin, `.claude-plugin/plugin.json` and `.codex-plugin/plugin.json`, in `.claude-plugin/marketplace.json` at the repo root, the `pyproject.toml` of the toolkit and the `pyproject.toml` at the repo root.
`uv.lock` also records the version of the two packages, and `uv run task release` updates it.
Claude Code gives a user new plugin files only when the version changes.
A plugin change reaches users only through a release.
