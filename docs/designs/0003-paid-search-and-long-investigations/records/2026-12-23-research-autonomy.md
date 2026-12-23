# 2026-12-23: research on long runs in each harness

A research report for PRD 0003, from an agent that the design session started.
The text is word for word, apart from the format.
[PRD 0003](../prd.md) holds the decisions that are in force.

## Research: long autonomous runs in each harness

Date: 2026-12-23.
All documentation pages were read today.
Local versions: Claude Code 2.1.357, Codex CLI 0.177.3.

Each fact has one of these marks:

- **[D]**: a documentation page of the maker.
- **[S]**: the open source code of Codex, tag `rust-v0.177.4`.
  It is not documentation, and it can change.
- **[T]**: a test or an inspection on this computer today.
  It is not documentation.
- **Not found**: the pages that I read do not tell it.

### 1. The short answer

1. Plain text in the skill is sufficient to start a long run, but not to guarantee it.
   The documentation of Claude Code says that Claude sometimes ends a turn with a progress summary while items are still open, and that this matters for long background runs [D].
   The documentation of Codex gives Goal mode and Persistent mode for the same work [D].
2. Claude Code and Codex have the same user command for this: `/goal <condition>` [D].
   So one README line can serve both.
   This is not a dependence: without the command, the same skill text still works, with less certainty.
3. A stop hook in the plugin is possible in both harnesses, but I do not recommend it (section 9).
4. A run of some hours also needs three other things: permissions that do not ask, a computer that stays awake, and usage that is left in the plan.
   A plugin can set none of these in full.
5. In Codex, a skill must ask for subagents, or Codex does not start them [D].
   This is a fact for issue 148.

### 2. What ends a turn, and the limits

| Harness | What ends a turn | Documented limit of one turn | At a usage limit |
| --- | --- | --- | --- |
| Claude Code, terminal | Claude gives an answer with no tool call [D1] [D2] | None by default. `--max-turns` and `--max-budget-usd` are for `-p` only [D3] | It waits and continues by itself after the reset, at most three times without a user message [D4] |
| Claude desktop app, Code tab | The same engine | Not found a different limit | The card has "Auto-continue when limits reset" [D5]. It is on by default [D6] |
| Codex CLI | One prompt plus the answer and the actions [D7] | Not found | The user looks at the usage page. Plus and Pro can use credits that they have [D8]. An automatic resume: not found |
| ChatGPT desktop app | The same as Codex for a local chat | Not found | The same as Codex |
| ChatGPT on the web | Not found | Not found. Users report a stop after about 25 minutes, but this is a forum post and not documentation [F1] | Not found |
| Claude chat and Cowork | Not found | Not found. The help page says that tasks run "for extended periods without conversation timeouts or context limits" [D9] | Each task counts to the plan. An automatic resume: not found |

More facts for Claude Code:

- The waiting line shows "Usage limit reached · limit resets 3:45pm" and "Continuing automatically at 3:45pm · esc to cancel" [D4].
- The automatic wait does not start when the reset is more than 24 hours away, for example for a weekly limit [D4].
- The session must stay open.
  If the computer slept for more than about 30 minutes and the limit reset in that time, the user must press Enter [D4].
- The wait needs an interactive session with a claude.ai subscription [D4].

More facts for Codex:

- Plus and Standard Business have an allowance for each five hours.
  "Pro plans currently have no five-hour limit" [D8].
- The source has a goal state `usage_limited`, which only the user or the system can end [S1].
  So a goal stops at the usage limit.
  The documentation does not say that it starts again by itself.
- With automatic review, the CLI stops the turn after 3 denials in a row, or after 10 denials in the last 50 reviews [D10].

Other ends that a user can meet: a permission question that nobody answers, an API error, and a computer that sleeps.

- Claude Code background sessions stay after a sleep, and a shutdown stops them [D11].
- The ChatGPT desktop app has the setting "Prevent sleep while running" [D12].
  In Codex CLI it is an experimental feature [D13].

### 3. Features that continue without a new message

#### Claude Code (terminal and Code tab)

| Feature | What it does | Who starts it | Can a plugin or a skill ship or start it |
| --- | --- | --- | --- |
| `/goal <condition>` | A small model checks the condition after each turn. If it does not hold, Claude starts a new turn [D14] | The user | The documentation tells only of the user command. See "SetGoal" below |
| `/loop` | Runs a prompt again at an interval, or at a time that Claude selects (1 minute to 1 hour) [D15] | The user, or Claude: it is a bundled skill [D15] [T1] | Yes, a skill text can lead Claude to it. It names one harness |
| `Stop` hook | A script or a prompt refuses the end of the turn [D16] | Runs by itself | Yes: `hooks/hooks.json` in the plugin, or `hooks` in the frontmatter of a skill [D17] [D18] |
| Scheduled wake-ups (`CronCreate`, `ScheduleWakeup`) | Start a prompt when the session is open and idle [D15] | Claude or the user | Claude can call the tools |
| Background commands and subagents | Their result starts a new turn [D14] | Claude | Claude can call them |
| Desktop scheduled tasks | Start a new session on this computer. The app must be open [D19] | The user, or Claude on request | No plugin field found |
| Cloud scheduled tasks | Start a cloud session. It has no local files [D15] | The user, or Claude with `/schedule` | No plugin field found |
| Headless: `claude -p` | One run, then exit. `--max-turns` and `--max-budget-usd` are the limits [D3] | The user | No |
| Background session: `claude --bg "<prompt>"` or `/bg` | Runs with no terminal [D11] | The user | No |

Facts about `/goal` that matter here [D14]:

- It works in the terminal, in the desktop app, with Remote Control, and with `claude -p "/goal ..."`.
- The checker reads only the conversation.
  It runs no command and reads no file.
  So a condition such as "the stop rule in INVESTIGATION.md holds" works only if the agent writes the rule and the evidence in its messages.
- A limit can be in the condition, for example "or stop after 20 turns".
- The page gives a limit of 4,000 characters.
  The changelog says 8,000 in a newer version [D20].
  Use fewer than 4,000.
- The checker can say "impossible", and then the goal ends.
  Thus "find the episode" is a bad condition for lost media.
  "Each lead is used up, or 6 hours are over" is a good one.
- After some turns in a row with no tool call, Claude Code gives control back, with the goal still set.
- It does not change the permissions.
- It does not work when hooks are off (`disableAllHooks`, `allowManagedHooksOnly`).

**SetGoal.**
The changelog of Claude Desktop (section for third-party administrators) names a built-in tool `SetGoal`, before `ProposeGoal` [D21].
The installed program 2.1.357 holds texts of that tool: Claude can set a goal, directly or after the approval of the user, and not in a subagent [T2].
The tools page of Claude Code does not list it [D22], and a new headless session did not offer it in a test [T1].
So Claude can possibly start a goal itself in some sessions, but do not build on it.

#### Codex CLI and the ChatGPT desktop app

| Feature | What it does | Who starts it | Can a plugin or a skill ship or start it |
| --- | --- | --- | --- |
| `/goal <objective>` (Goal mode) | "Persisted goals and automatic continuation", stable and on by default [D23]. Works in the app, the CLI and the IDE extension [D12] | The user | The source has a tool `create_goal` for the model: "only when explicitly requested by the user or system/developer instructions" [S1] |
| Persistent mode (`/persistent`, or `/goal` on a supported model) | The agent continues in one turn, and it can rest between checks. Needs GPT-6.3 Astra. Off by default, in Settings > General of the app [D12] | The user | No field found |
| `Stop` hook | `decision: "block"` makes a new prompt from `reason` [D24] | Runs by itself, after the user trusts it | Yes: `hooks/hooks.json` in the plugin [D24] [D25] |
| Scheduled tasks | In the app and on the web, also inside an existing chat, at intervals of minutes. Not in the CLI [D26] | The user, or ChatGPT on request. "Skills can also create or update scheduled tasks" [D26] | A skill can do it in the app |
| Headless: `codex exec`, and `codex exec resume --last "..."` | One run, then exit [D27]. A maximum of turns: not found | The user | No |

- The goal text can have at most 4,000 characters.
  "For longer instructions, put the details in a file and point the goal at that file" [D13].
  So a goal that points to `INVESTIGATION.md` is a documented use in Codex.
- `goals.max_goal_token_budget` limits the tokens of a goal [D23].
- "GPT-6.3 Astra can work on a single request for hours" [D28].
- The page of long work says that Goal mode "pauses when it needs a decision" [D12].

#### ChatGPT on the web

Goal mode is not in the part of the page for the web.
The page says to give an outcome, constraints and review criteria [D12].

#### Claude chat and Cowork

- A task runs in the cloud and continues when the user closes the app [D29].
- Scheduled tasks exist on paid plans [D30].
  Each run is a new session.
- `/goal` in Cowork: not found.
- Cowork loads the hooks and the agents of a plugin.
  Chat ignores them, except in the unified experience [D31].

### 4. The fields of a plugin for a stop hook

**Claude Code** [D16] [D17]: `hooks/hooks.json` in the root of the plugin, or the key `hooks` in `.claude-plugin/plugin.json`.

```json
{"hooks": {"Stop": [{"hooks": [{"type": "command", "command": "python3 \"${CLAUDE_PLUGIN_ROOT}/scripts/stop.py\""}]}]}}
```

- The hook gets `stop_hook_active`, `last_assistant_message`, `background_tasks` and `session_crons`.
- It returns `{"decision": "block", "reason": "..."}`, or the exit code 2.
- After 8 blocks in a row, Claude Code ends the turn.
  Each tool call sets this count to zero.
- A plugin hook starts to work when the session loads the plugin.
  It does not wait for the skill.
- A hook in the frontmatter of the skill works only after the skill is in use, until the session ends.
  But a claude.ai upload refuses the field `hooks` in the frontmatter, so this repo cannot use it [D18].

**Codex** [D24] [D25]: the same file name, `hooks/hooks.json`, and the same `decision: "block"`.

- Codex sets `PLUGIN_ROOT`, and also `CLAUDE_PLUGIN_ROOT` for compatibility.
  So one hook file can possibly work in both.
  I did not test this.
- The user must review and trust the hook in `/hooks` (CLI) or in Settings > Hooks (app).
  Before that, Codex skips it.
  A change of the script in an update needs a new review.
- A plugin with hooks cannot go into the public plugin directory.
- The packaging page says that hooks are for "plugins installed manually in Codex desktop".
  The hooks page also describes the CLI.
  The two pages do not fully agree.

### 5. Context and compaction

**Claude Code.**
The statement of the repo is still correct.

- "Claude Code re-attaches the most recent invocation of each skill after the summary, keeping the first 5,000 tokens of each."
  All skills together get 25,000 tokens [D18].
- The files that Claude read do not come back.
  Claude gets the paths of at most five files that were changed last [D32].
  So the content of the reference files can be lost, and `INVESTIGATION.md` is possibly one of the five paths.
- The summary keeps the requests of the user, but "detailed instructions from early in the conversation may be lost" [D33].
- Compaction is automatic and does not end the turn or the session [D32].
- `SKILL.md` has 20,843 characters, which is about 5,200 tokens at 4 characters for each token (an estimate).
  The section "The method" ends at about token 1,700, so it stays.
  Only the end of the file can be lost.

**Codex.**

- Codex compacts automatically [D34].
  A long run continues in the same turn [D24, `SessionStart` with the source `compact`].
- What stays of a skill: **not found** in the documentation.
- The source keeps user messages and a summary: up to 64,000 tokens of messages in the remote form, and 20,000 in the local form [S2].
  I found no rule there that puts a skill back.
  An agent usually reads `SKILL.md` with a tool, and the output of a tool is not a user message.
  So plan for the loss of the full text of the skill in Codex.
- The instructions in the Codex program say "Avoid re-reading skills when possible" [T3].

**What this means.**
The stop rule, the method of the next round and the limits must be in `INVESTIGATION.md`, because the skill can be lost in part (Claude Code) or in full (Codex).
Now, `SKILL.md` tells the agent to update the state "at each return point and at the end of each session".
In a run of some hours there is no return point, so the state is old when a compaction comes.
"At the end of each round" is the correct rule for a long run.

### 6. Subagents

| | Claude Code | Codex (CLI, app) | ChatGPT web | Cowork |
| --- | --- | --- | --- | --- |
| Starts them itself | Yes, with the tool `Agent` [D35] | Only after a direct request, or when `AGENTS.md` or a **skill** asks for it [D36] | At most levels only on request. With Ultra, itself [D36] | Yes [D9] |
| How many at once | 64, or 32 with 4 GB of memory or less. `CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS` changes it [D35] | "Codex chooses the default". `agents.max_concurrent_threads_per_session` changes it [D36]. The number: not found | Not found | Not found |
| Depth | Three layers [D35] | Not found | Not found | Not found |
| Tools | The tools of the main agent, less some. A background subagent keeps Read, Bash, Write, WebFetch, WebSearch and Skill [D35] | They inherit the sandbox and the MCP servers [D36] | The tools of the parent chat [D36] | Not found |
| Permissions | The same mode as the main agent. A question of a background subagent comes to the main session [D35] | They inherit the sandbox and the approval settings. Where nobody can answer, the action fails [D36] | Per tool [D36] | Not found |
| Skill of a plugin | Yes: a subagent can use plugin skills with the tool `Skill` [D35] | Yes: "Skills inherit from the parent" [D36] | Not found | Not found |

- A subagent of Claude Code starts without the conversation (a "fork" is the exception) [D35].
  So the main agent must give it the brief or the path of `INVESTIGATION.md`.
- Subagents use more tokens, and they count to the same usage limits [D35] [D36].

**A subagent definition in a plugin is not neutral.**

- Claude Code: `agents/*.md` in the plugin.
  The fields `permissionMode`, `hooks` and `mcpServers` are ignored [D17].
  Cowork loads them too, and chat does not in the old form [D31].
- Codex: TOML files in `~/.codex/agents/` or `.codex/agents/` [D36].
  The packaging page names no folder for agents in a plugin [D25].
- The neutral way is a prompt text in the skill: what to give to a subagent, and what it must return.

### 7. Permissions for a long run

**Claude Code** [D37]

- Auto mode is the mode in which a new terminal session starts, from version 2.1.283, on every plan.
  A classifier checks the actions, and routine questions go away.
- In the Code tab, the user selects **Auto** in the mode selector [D5a].
- `claude -p` starts in Manual mode.
  A call that needs approval is then denied.
  Use `--permission-mode auto` or `--allowedTools`.
- After 3 blocks in a row or 20 in total, auto mode asks the user again.
  In the terminal, the question after 3 blocks goes away after two minutes, and Claude continues.
- `permissions.defaultMode: "auto"` works in `~/.claude/settings.json`.
  In the settings of a project, it has no effect.
- Auto mode ignores broad allow rules, such as `Bash(*)` and rules for package runners.
  Thus a rule for `uvx` can lose its effect there.
  I did not test this for our start command.
- "Downloading and executing code" is blocked by default, so the first start of `uvx` can be a case for the classifier.
  I did not test this.

**What a Claude Code plugin can set:** the manifest page has no field for permissions [D38].
A skill can have `allowed-tools`.
It ends when the user sends the next message after the turn, and auto mode can still block the command [D18].
The approval of the brief is such a next message, so `allowed-tools` does not cover the work after it.
The standard says that this field is experimental [D39].

**Codex** [D40] [D10]

- The default sandbox `workspace-write` has no network.
  The user sets `network_access = true` under `[sandbox_workspace_write]`.
- `approval_policy = "never"` asks nothing, and an action outside the sandbox fails.
- `approvals_reviewer = "auto_review"` (or `codex --approve-for-me`) sends a question to a reviewing agent.
  In the desktop app, "Approve for me" is the default for Codex.
  The CLI asks the user by default.
- A goal does not give more access [D12].

**What a Codex plugin can set:** I found no field for the sandbox, the network or the approvals [D25].
The user must do it.
`INSTALL.md` already gives the lines.

**Cowork:** Auto is the usual start on Pro, Max, Ultra and Team, and Manual on Enterprise [D41].

### 8. What the models read

| Statement of the README | Check |
| --- | --- |
| Claude models read text and images only | Correct. "All current models support text and image input, text output" [D42]. The page names no sound and no video |
| "GPT-6.3 Astra" reads sound and video in ChatGPT Work and Codex on a paid plan | Correct, with details below |

- The model page of Astra gives the input "text, image, audio", and a tool `video_read` for video [D43].
  The API guide says that only Astra has video understanding [D44].
- GPT-6.2 Sol reads text and images only: "Unsupported modalities: audio, video" [D45].
  GPT-6 Luna and GPT-6.1 Terra also have text and image [D46].
- The help page says: attach an MP4 or WebM of at most 512 MB, on Plus, Pro, Business or Enterprise.
  "Access can differ between Work and Codex, even on the same account", and "audio understanding depends on the selected model and the client" [D47].
- It "may inspect only parts of a recording", and times can be wrong [D47].
- If Codex CLI can open such a file by itself: still not found.
  The page tells of files that the user attaches.
  For an autonomous run this is important: nobody is there to attach the clip.
  `lmt ask` stays necessary.

### 9. Judgment

#### Is plain text sufficient for some hours?

**It is necessary, and it often works, but it is not reliable alone.**

Evidence that text can be sufficient:

- No harness has a documented limit of time for one turn.
  Claude Code has no turn limit by default [D2] [D3].
- Compaction does not end the run in Claude Code or Codex.
- Anthropic says that the latest models hold their orientation in long work, when the state is in files [D48].
- The best practices of Claude Code give "In the prompt: ... keep going until they pass" as the first option.
  "This works for any task, today, with no setup" [D49].

Evidence that text is not a guarantee:

- The same page: `/goal` "matters for long background runs, where Claude sometimes ends a turn with a progress summary while items are still open, and the goal sends it back" [D49].
- "Claude stops when the work looks done" [D49].
  A search for lost media has no test that passes, so "looks done" comes early.
- The Codex continuation text of a goal spends many lines on this problem: do not redefine success, and do not stop because the work is hard [S3].
  This shows that a normal turn does stop there.
- The compaction can remove the instruction from the context (section 5).
- The present text of the skill gives the agent a reason to stop: "Come back to the user for ... a plan that has no more steps".
  For a long run, an empty plan must first start a new round.

I found no test in `acceptance/` of a run of some hours.
I did not read each file in `docs/designs/0002-lost-media-toolkit/records/`.
The real rate of early stops for this skill is thus unknown.

By harness:

- **Claude Code**: text plus `/goal` is strong.
  Text alone can stop after some rounds.
- **Codex CLI and the ChatGPT desktop app**: text plus `/goal`.
  With GPT-6.3 Astra, Persistent mode does the same in one turn.
- **Cowork and the web**: text only, with no guarantee that I can find.

#### The smallest neutral way

I recommend these three parts, in this order.

**1. The skill, with no name of a harness and no command.**
The text is about the method, so it is in the rules for the text:

- The brief has a part for the kind of run: "come back when the plan is used up", or "work until the stop rule holds".
- The stop rule is a limit that the agent can check and show: a time, a number of rounds with no new lead, a find that can be the wanted media, or a step that needs the user.
  It is about the work.
  It is not "until found", because a checker can judge that impossible.
- At the end of each round, the agent writes the state and the new leads to `INVESTIGATION.md`, and gives in one line the state of the stop rule.
  This line is what the checker of `/goal` reads in Claude Code.
- An empty plan starts a new round: new leads, a directory, another language, another kind of source.
- A step that needs the user goes to a list in the file, and the work continues with the other leads.
  Now, such a step stops the run.
- If subagents are wanted, the skill must ask for them in plain words, because Codex needs that.
  No agent name and no tool name is necessary.

**2. The README, a short section "A long run".**
For example:

> Approve the brief with this message in Claude Code or Codex: `/goal Do the investigation in <folder>/INVESTIGATION.md until its stop rule holds. After each round, write the state to the file and tell the state of the stop rule. Stop after 6 hours.`

Then one table with the permissions (Claude Code: Auto mode; Codex: network on, and "Approve for me"), and three warnings: keep the session open, stop the sleep of the computer, and expect a high use of the plan.
In each other app, the user approves the brief with "yes", and can send "continue" after a stop.
The resume of the skill makes this safe.

**3. The message that gives the brief can offer this line to the user.**
This is optional, and it names a harness function, so it is against the present rule of neutral text.
A neutral form is: "When the app has a goal function, give the user one sentence for it, with the stop rule."
The user then copies it.
In Codex, a plain request such as "set a goal for this" possibly also works, because the model has the tool `create_goal` for an explicit request [S1].
I did not test this.

I do not recommend `/loop` or a scheduled task as the main way.
They start a prompt at a time, and not when the work stops.
They are a good safety net only for a user who wants it.

#### Risks of a stop hook that the plugin ships

1. **It works in each session of the user**, also in one with no search for lost media.
   The script must find out by itself if an investigation is active, and an error there blocks other work.
2. **It can stop the agent from coming back for a good reason**: a find, a question, a payment, a message to a person.
   The script cannot reliably see this in a text file.
3. **It can run without an end and use the full plan.**
   The safety limit of Claude Code counts only blocks with no tool call between them, and each tool call sets it to zero.
   A search always calls tools.
   For Codex, no such limit is documented.
4. **It pushes the agent to weak work.**
   An agent that may not stop repeats searches, or writes that the rule holds.
5. **It is a second home for the stop rule.**
   The script must read a rule in free text from `INVESTIGATION.md`.
   This needs a strict form, or a prompt hook, which costs a model call at each stop.
6. **Trust.**
   A plugin hook runs with the full rights of the user and with no question.
   In Codex the user must review it, also after each update of the script.
   Many users will not do it, and the hook then does nothing, with no effect that the agent sees.
7. **Distribution.**
   Codex does not accept a plugin with hooks in its public directory.
   Claude chat ignores hooks in the old form.
   Cowork loads them, in a cloud computer where Python or uv is possibly not ready.
8. **It is not neutral, and it breaks rules of this repo.**
   `docs/plugin.md` says that the plugin has no hooks, and the gate `harness plugin-contents` permits only `.claude-plugin/`, `skills/`, `README.md` and `scripts/`.
9. **It does what `/goal` already does.**
   `/goal` is itself a `Stop` hook for one session, started by the user, with a way to clear it [D14].

If tests show that `/goal` is not sufficient, a smaller step is a hook that the user copies into the folder of one investigation.
It then has effect only there.

#### What to test before the design is final

1. The same brief with a stop rule of 3 hours, with text only and with `/goal`, in Claude Code and in Codex CLI.
   Measure the time to the first stop, and the reason.
2. In Codex, look if the agent still follows the skill after a compaction.
3. In Claude Code auto mode, look if the start command with `uvx` passes the classifier each time.
4. Ask Codex in plain words to set a goal at the approval of the brief.

### 10. Corrections for the docs of the repo

- The 5,000 tokens in `docs/skill.md`: still correct.
  Add that all skills share 25,000 tokens, if this is useful.
- The README on the models: correct.
  A possible detail is that sound can be missing in one client, and that only Astra has it.
- `docs/plugin.md`, "Claude Code asks the user again for a command that ...": auto mode is now the default in a terminal, so this describes Manual mode.
  Check it.

### Sources

Documentation:

- D1: <https://code.claude.com/docs/en/glossary> ("Turn")
- D2: <https://code.claude.com/docs/en/agent-sdk/agent-loop>
- D3: <https://code.claude.com/docs/en/cli-reference> and <https://code.claude.com/docs/en/headless>
- D4: <https://code.claude.com/docs/en/interactive-mode> ("Wait for a usage limit to reset")
- D5: <https://code.claude.com/docs/en/errors> ("You've hit your session limit")
- D5a: <https://code.claude.com/docs/en/desktop>
- D6: <https://claude.com/docs/cowork/changelog> (the changelog of Claude Desktop, "Changed auto-continue after the 5-hour usage limit to be on by default")
- D7: <https://learn.chatgpt.com/docs/glossary> ("Turn")
- D8: <https://learn.chatgpt.com/docs/pricing>
- D9: <https://support.claude.com/en/articles/13345190-get-started-with-claude-cowork>
- D10: <https://learn.chatgpt.com/docs/sandboxing/auto-review>
- D11: <https://code.claude.com/docs/en/agent-view>
- D12: <https://learn.chatgpt.com/docs/long-running-work>
- D13: <https://learn.chatgpt.com/docs/developer-commands?surface=cli>
- D14: <https://code.claude.com/docs/en/goal>
- D15: <https://code.claude.com/docs/en/scheduled-tasks>
- D16: <https://code.claude.com/docs/en/hooks> ("Stop")
- D17: <https://code.claude.com/docs/en/plugins/components>
- D18: <https://code.claude.com/docs/en/skills>
- D19: <https://code.claude.com/docs/en/desktop-scheduled-tasks>
- D20: <https://code.claude.com/docs/en/changelog>
- D21: <https://claude.com/docs/cowork/changelog> (`SetGoal`)
- D22: <https://code.claude.com/docs/en/tools-reference>
- D23: <https://learn.chatgpt.com/docs/config-file/config-reference> (`features.goals`, `goals.max_goal_token_budget`)
- D24: <https://learn.chatgpt.com/docs/hooks>
- D25: <https://developers.openai.com/plugins/build/plugins>
- D26: <https://learn.chatgpt.com/docs/automations>
- D27: <https://learn.chatgpt.com/docs/non-interactive-mode>
- D28: <https://learn.chatgpt.com/docs/whats-new/gpt-63-astra>
- D29: <https://claude.com/docs/cowork/surfaces>
- D30: <https://claude.com/docs/cowork/scheduled-tasks>
- D31: <https://claude.com/docs/plugins/platform-support>
- D32: <https://code.claude.com/docs/en/context-window>
- D33: <https://code.claude.com/docs/en/how-claude-code-works>
- D34: <https://learn.chatgpt.com/docs/codex-manual.md> (text on `/compact`)
- D35: <https://code.claude.com/docs/en/sub-agents>
- D36: <https://learn.chatgpt.com/docs/agent-configuration/subagents>
- D37: <https://code.claude.com/docs/en/permission-modes>
- D38: <https://code.claude.com/docs/en/plugins/manifest-reference>
- D39: <https://agentskills.io/specification>
- D40: <https://learn.chatgpt.com/docs/agent-approvals-security>
- D41: <https://claude.com/docs/cowork/safety>
- D42: <https://platform.claude.com/docs/en/about-claude/models/overview>
- D43: <https://developers.openai.com/api/docs/models/gpt-6.3-astra>
- D44: <https://developers.openai.com/api/docs/guides/tools-video-understanding>
- D45: <https://developers.openai.com/api/docs/models/gpt-6.2-sol>
- D46: <https://developers.openai.com/api/docs/models/gpt-6-luna> and <https://developers.openai.com/api/docs/models/gpt-6.1-terra>
- D47: <https://help.openai.com/en/articles/20001708>
- D48: <https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices> ("Long-horizon reasoning and state tracking")
- D49: <https://code.claude.com/docs/en/best-practices>

Source code of Codex, tag `rust-v0.177.4`:

- S1: <https://github.com/openai/codex/blob/rust-v0.177.4/codex-rs/tools/src/goal_spec.rs>
- S2: <https://github.com/openai/codex/blob/rust-v0.177.4/codex-rs/core/src/compact.rs> and `compact_remote_v2.rs` in the same folder
- S3: <https://github.com/openai/codex/blob/rust-v0.177.4/codex-rs/ext/goal/templates/goals/continuation.md>

Tests and inspections of today:

- T1: one short `claude -p` run of 2.1.357 with the model Haiku.
  The list of tools had `ScheduleWakeup`, `CronCreate` and `Skill`, and not `SetGoal`.
  `loop` was in the list of skills, and `goal` only in the list of commands.
  An interactive session was not tested.
- T2: the texts in the program file of Claude Code 2.1.357.
- T3: the texts in the program file of Codex CLI 0.177.3. `codex features list` shows `goals`, `hooks` and `multi_agent` as on.

Forum, not documentation:

- F1: <https://community.openai.com/t/is-anyone-else-hitting-a-consistent-25-minute-limit-on-chatgpt-plus-with-gpt-5-6-sol-high/1395644> (only the summary of a web search was read)
