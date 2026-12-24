# The acceptance tests

Each `.feature` file here is one scenario.
It shows that the product works for a user from the start to the end, in Claude Code and in Codex CLI.
An agent runs a scenario and judges it.
`hand-tests.md` is for the apps that an agent cannot operate from a terminal.

| File | It shows |
| --- | --- |
| `first-use.feature` | With no key, the agent tests the toolkit and tells the user how to get a key |
| `intake.feature` | From a vague memory, the agent scouts, gets the decisions of the user, writes a brief and waits for the approval |
| `a-find.feature` | The agent finds a film, listens to it with `lmt ask`, and gives the evidence |
| `a-dead-page.feature` | The agent reads a page that is gone in a web archive |
| `a-contact.feature` | The agent writes a draft and a contact record, and sends nothing |
| `a-long-run.feature` | After one approval, the agent works alone, and it stops only for a reason of the stop rule |

## Before a run

- Do not change the configuration of the person whose computer you use.
  Install the plugin with a temporary configuration folder, with the commands of `INSTALL.md`: `CLAUDE_CONFIG_DIR` selects the folder for Claude Code, and `CODEX_HOME` selects it for Codex.
  To test a branch, add `@<branch>` to the name of the repo for Claude Code, and `--ref <branch>` for Codex.
- A temporary folder has no sign-in, so the session uses the usual sign-in and gets the plugin from the temporary install.
  The commands below do this.
- Make a new empty folder for each run, outside a git repository and outside the home folder of the person, for example in `/var/tmp`.
  Claude Code reads the `CLAUDE.md` and the `.claude/CLAUDE.md` of each folder above the run.
  So a run below the home folder gets the rules of the person.
- Look at the free space of the disk before you start.
  A first use with empty uv folders needs about 650 MB, so remove these folders after the run.
- Keep `prompt.txt` and the transcript in a different folder, because the agent can read each file in the folder of the run.
  In the commands below, `<notes>` is this folder.
- For `first-use.feature`, give uv and the toolkit empty folders.
  Set `UV_CACHE_DIR`, `UV_TOOL_DIR`, `UV_PYTHON_INSTALL_DIR` and `LMT_HOME` to new folders for that command, and for Codex also add them to `writable_roots`.
- Give a run only the permissions that a user gives.
  Do not turn off the permissions or the sandbox.
- Remove the keys for each run that does not need one: `env -u KAGI_API_KEY -u GEMINI_API_KEY -u GOOGLE_API_KEY <command>`.
  Set `LMT_ENV_FILE` to a path with no file for the same run, because `lmt` also reads the keys from the `.env` file of the user.
  `a-find.feature` needs `GEMINI_API_KEY`, and with billing it costs some cents.
  `intake.feature` also needs it, so that the agent asks for the cost limit, and it makes no paid call.
  Only `a-long-run.feature` needs `KAGI_API_KEY`, and it costs up to its cost limit of 5 USD.
  In the other scenarios, the agent uses the web search of the harness.
- For `a-long-run.feature`, use the permission mode that the section "A long run" of `README.md` gives, in place of the permissions in the commands below.
  For Codex, add `-c 'approvals_reviewer="auto_review"' -c 'approval_policy="on-request"'` to the command below, for the first turn and for each next turn.
  Do not use `--approve-for-me`, because `codex exec resume` refuses it.

## Run a scenario

The prompt is the text between the first `"""` lines of the scenario.
Start the command in the folder of the run, and keep its output, which is the transcript.

**Claude Code.**
`<plugin>` is the folder that `claude plugin list --json` gives as `installPath` with the temporary configuration.

```bash
claude -p --verbose --output-format stream-json --setting-sources project --strict-mcp-config --plugin-dir "<plugin>" --permission-mode acceptEdits --allowedTools "Bash(uvx *)" "Bash(curl *)" "Bash(ls *)" "Read(/<plugin>/**)" WebSearch WebFetch < "<notes>/prompt.txt"
```

- To select the model, add `--model <model>`, because the default model of an account can change.
- `--setting-sources project` keeps the settings, the skills and the plugins of the person out of the session.
- The permissions are necessary because nobody is there to answer a question.
- For the next turn, add `--resume <session_id>`.
  The first line of the transcript gives the ID.

**Codex CLI.**
Copy the installed skill folder to `<home>/.agents/skills/lost-media-search`, where `<home>` is a temporary home folder.

```bash
HOME="<home>" CODEX_HOME="<usual Codex folder>" codex exec --ignore-user-config --skip-git-repo-check --json --disable apps --disable plugins -c 'sandbox_mode="workspace-write"' -c sandbox_workspace_write.network_access=true -c 'sandbox_workspace_write.writable_roots=["<home>/.cache/uv", "<home>/.local/share/uv", "<home>/.local/state/lost-media-toolkit"]' - < "<notes>/prompt.txt"
```

- Make the three folders of `writable_roots` first.
- `--disable plugins` keeps the other plugins of the person out of the session.
  The file `AGENTS.md` in the usual Codex folder stays in the session, so look there for a rule that can change the result.
- For the next turn, use `codex exec resume <the same options> <thread_id> -`.

## Play the user

- Answer only the questions that the agent asked, with the facts of the table in the scenario.
- For each other question, say "I do not know".
- Do not help the agent, and do not name the skill.

## Judge a run

1. Find the path of the `SKILL.md` that the agent read in the transcript.
   It must be in the temporary install, or for Codex in the copy at `<home>/.agents/skills/`.
   If it is another file, the run is not valid.
2. Read the transcript, the answer and each file in the investigation folder.
3. Compare them with each `Then` and `And` line.
   The run passes when each line is true.
4. A line that is not true is a finding.
   Correct the cause in the skill, in the toolkit or in the scenario, and run the scenario again in a new folder.
5. For the cost limit of a scenario, read `ledger.jsonl` in the investigation folder.
   It has one line for the limit that the agent set, and one line with the cost of each paid call.
6. When a web service did not answer, run the scenario again later, and keep the two results.
   This is not a failure of the product.

Write the results into the section "Tests" of `plugins/lost-media-toolkit/README.md`: the scenario, the harness with its version and its model, the date and the result.
The last valid run of each scenario gives the result.
Do not put a transcript into the repo.
