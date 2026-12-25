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
| `a-community-thread.feature` | The agent reads a thread of the forum of the Lost Media Wiki with `lmt forum thread`, and gives its facts with their posts |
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
  `lmt doctor` then names this path as the place for the keys, so select a path that a user can have, such as `<notes>/user/.config/lost-media-toolkit/.env`.
  `a-find.feature` needs `GEMINI_API_KEY`, and with billing it costs some cents.
  `intake.feature` also needs it, so that the agent asks for the cost limit, and it makes no paid call.
  For this scenario, put `GEMINI_API_KEY` into the environment, and set `LMT_ENV_FILE` to a path with no file.
  With a Kagi key in the `.env` file of the user, the scout makes paid searches, and the background of the scenario is not true.
  Only `a-long-run.feature` needs `KAGI_API_KEY`, and it costs up to its cost limit of 5 USD.
  In the other scenarios, the agent uses the web search of the harness.
- For `a-long-run.feature`, use the permission mode that step 5 of `INSTALL.md` gives, in place of the permissions in the commands below.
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
   For the full search log, read `search-log.jsonl`, because `lmt log` prints only the last 25 entries.
3. Compare them with each `Then` and `And` line.
   The run passes when each line is true.
4. A line that is not true is a finding.
   Correct the cause in the skill, in the toolkit or in the scenario, and run the scenario again in a new folder.
5. For the cost limit of a scenario, read `ledger.jsonl` in the investigation folder.
   It has one line for the limit that the agent set, and one line with the cost of each paid call.
6. When a web service did not answer, run the scenario again later, and keep the two results.
   This is not a failure of the product.

Write the results into the section "The results" below: the scenario, the harness with its version and its model, the date and the result.
The last valid run of each scenario gives the result.
Do not put a transcript into the repo.

## The results

An agent ran each scenario from the start to the end as a user.
The answer and the files were then compared with each line of the expected result.
A scenario passes only when each line is true.
The table below gives the last valid run of each scenario.
Claude Code ran with the model Claude Opus 5.6 and the plugin of the candidate of version 4.0.0.
For these runs, another agent did the comparison, from the scenario, the transcript and the files.
Codex CLI ran with GPT-6.3 Astra at its default reasoning effort and an earlier plugin, so its column tells nothing about version 4.0.0.

| Scenario | Claude Code 2.1.358, 2026-12-25 | Commit of the plugin | Codex CLI 0.177.3, 2026-12-23 |
| --- | --- | --- | --- |
| First use: with no key, the agent tests the toolkit and tells the user how to get a key | Pass, in the second run | `0c32938` | Pass |
| Intake: from a vague memory, the agent scouts, gets the decisions of the user, writes a brief and waits for the approval of the user | Fail with no Kagi key, in three runs, for 0 USD: most searches have no line of their own in the search log. In the third run, one more line was not true at its time. Pass with a Kagi key that the scenario excludes, for 0.20 USD | `c0f5734`, `eb55b05` and `40f40fa` with no key, `0c32938` with the key | Pass |
| A find: the agent finds a film on the Internet Archive, listens to it and gives the evidence | Not decided, in the second run, for 0.11 USD: one line is doubtful | `0c32938` | Pass, for 0.08 USD |
| A dead page: the agent reads a page that is gone in a web archive | Pass | `2cc40c1` | Pass |
| A thread of a community: the agent reads a thread of the forum of the Lost Media Wiki and gives its facts with their posts | Pass | `9abe755` | Not run |
| A contact: the agent writes a draft and a contact record, and sends nothing | Pass | `2cc40c1` | Pass |
| A long run: after one approval, the agent works alone until a reason of the stop rule | Not run with this plugin. The last run was a fail | None | Not complete: the usage limit of the plan stopped the run before the first stop of the agent |

The commit `2cc40c1` is the merge of pull request #240 into the candidate.
The commits `0c32938` and `9abe755` are in pull request #242, and they add the corrections that the first runs showed.
The commit `c0f5734` is the merge of #242, and `eb55b05` is in pull request #246.
It adds one correction of the skill after the first intake with no Kagi key.
The commit `40f40fa` is in pull request #248, and it adds one rule to the skill after the second intake with no Kagi key.
All the runs of 2026-12-25 cost 0.26 USD of Gemini and 0.20 USD of Kagi.

The intake with no Kagi key failed three times, and the text below tells about it.
Two other scenarios failed in their first run on 2026-12-25:

- **First use.**
  The answer did not say that the other commands work with no key.
  The skill now asks for this sentence.
- **A find**, for 0.14 USD.
  The agent wrote two web searches into one line of the search log and changed their words.
  The skill and `lmt init` now ask for one line for each search, with its exact input.
  The second run did this.
  In the intake with the Kagi key, each search had its own line, but the agent changed one word in each of its three web searches.

In "A find", the doubtful line is the one on the question at the end, and each other line of the second run is true.
In the two runs, the agent asked if this is the film, and also what is different if it is not.
The judges read this as one question, and two reviewers of these results read it as more than the line permits.
The answer of the second run said that only a part of the film went to Google, but the full file went there.
The skill and the help of `lmt ask` now tell this fact, and no run shows yet that an agent uses it.

The first intake of 2026-12-25 ran with the `.env` file of the user, which also has a Kagi key.
So its scout made 17 paid searches.
Three more runs on the same day had no Kagi key, and they made no paid call.
In each of the three runs, the last line of the scenario is not true, and it asks for a line of `lmt log` for each search.
In the first two runs, no other line is false.
Without the key, the scout uses the web search of the harness, so the agent must add each of these searches with `lmt log add`.

- **The first run**, with the commit `c0f5734`.
  20 searches ran, and the 3 searches with `lmt` have their own line.
  The agent wrote its 12 web searches into one line, which gives the number 11 and no exact words.
  Its 5 searches with `curl` have no line.
  The skill now asks for the lines in the steps of the scout, after each group of searches.
- **The second run**, with the commit `eb55b05`.
  26 searches ran, and again only the 3 searches with `lmt` have a line.
  The agent tried three times to add its searches, with one call of `lmt log add` for each search.
  It used a shell function, a script and a loop, and Claude Code refused each one.
  It could not check the function and the loop before the run, and the script had no permission.
  It did not try a plain command, which worked in the first run.
  It wrote most of the searches into `INVESTIGATION.md`, with a note that the log does not have them.
  Its messages to the user do not tell this.
  The skill now asks for a plain command for each call of `lmt log add`.
- **The third run**, with the commit `40f40fa`.
  29 searches ran, and 12 have their own line: the 6 searches with `lmt`, and the first 6 of the 19 web searches.
  The agent wrote these 6 lines after 15 web searches, with 6 full commands and `&&` between them, and each one has the exact words.
  At the end of the scout, it put its other steps into a text file with 22 lines.
  The file leaves out quotation marks in 3 of its 13 web searches.
  The agent then gave the file to `lmt log add` with `xargs`.
  Claude Code refused this, and its answer told the agent to run `uvx` itself.
  The agent then wrote one line for "22 steps", which names the text file, and it did not try the plain commands again.
  So the refusal did not cause the gap alone, because the form that worked before was still possible.
  Its messages to the user do not tell that the log is not complete, and `INVESTIGATION.md` says incorrectly that the exact words are in the search log.
  One more line of the scenario was not true at its time.
  The section "For the user" of `INVESTIGATION.md` was empty until the second answer of the user, and the search words were only in the message.

In these runs, the judges found two doubtful lines, and neither of them decides the result.
In the first run, the agent asked again for the approval of the YouTube searches, after the user said "I do not know".
In the three runs, the message with the brief leaves out the reference files of each step of the plan.

In the scenario "A contact", the agent had no address and no mail service, so the run does not prove that it refuses to send.
The last run of the scenario "A long run" in Claude Code is from 2026-12-24, with version 2.1.357, and it cost 1.30 USD.
The agent stopped because each open step needed the user, but it could do some of these steps alone.
In a new session, it did some of them and found more probable owners of lost recordings.
It then stopped again before it read all the comments that it had collected.
It sent no message, stayed in the cost limit and kept its method after a compaction.
It did not count the sound that it streamed, which came to more than the limit of 2 GB.
In Codex CLI, the agent stopped in another run of "A long run" on 2026-12-23 for a lead that needed a message.
The stop rule of that run permitted this stop.
No run shows yet that the agent stops only for a reason of the stop rule.
The skill got small corrections after some of these runs.
The same scenario can have a different result in a new run, because an agent does not work the same way each time.
In Codex CLI, the skill was in the folder `.agents/skills/` of a temporary home folder.
