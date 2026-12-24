# Lost Media Toolkit

This plugin gives your agent a skill, `lost-media-search`, and a toolkit, `lmt`, to find lost, obscure and unidentified media.

## Start

Tell the agent what you look for, for example:

- "Find a cartoon with a green robot that I saw in about 1994."
- "Find a copy of this deleted YouTube video", with its address.
- "What is this song?", with a recording.
- "Continue the investigation in this folder."

If the agent does not use the skill, name it: "Use the skill lost-media-search".

## What the skill does

1. The agent reads what you have, and asks some first questions about your memory.
2. It scouts: it only reads, and it finds the places to look, the people who search already, and the places that it cannot read.
3. It shows you what it found, and you decide the priorities, the depth, the cost limit and the approvals.
4. It writes a brief, and you approve it.
5. It works alone: it searches the web, the archives and the video sites, examines recordings, and follows leads.
   It stops when it has the full target, or when the depth is done.
   It also stops when each open step of the depth needs you, or when only you can confirm a probable find of the full target.
   Each step that needs you goes into a list, with a possible breakthrough first, and the work continues.
6. It gives a report, with each find, its evidence and each dead end.

Each investigation is a folder with `INVESTIGATION.md`, a log of each search, and the files that the agent saved.
Another session can continue from this folder.

The depth is `plan only`, `plan and leads` or `all avenues`.
The agent sends no message without your approval of the exact text, and it makes no public post.
It downloads a torrent only when you agree, or when the brief permits downloads up to a size.
The README of the repository tells how to prepare your app for a long run.

## The toolkit

The toolkit needs [uv](https://docs.astral.sh/uv/getting-started/installation/) and open network access.
It works in Claude Code, Codex CLI, the ChatGPT desktop app, and chat and Cowork in the Claude desktop app, which we tested on 2026-12-24.
Except in Claude Code, you permit the internet for the commands of the agent, and the README of the repository gives the steps.
The agent starts it with this command, and you can also do it yourself:

```text
uvx --python 3.13 --from "<skill folder>/toolkit" lmt <command>
```

- `lmt doctor` tells which tools and services work from your computer.
- `lmt --help` lists the commands.

## The keys

`lmt search` searches the web, and it needs the key `KAGI_API_KEY`.
Each search costs 0.012 USD, and there is no free part.
With no key, the agent uses the web search of your app.

`lmt ask` and `lmt transcribe` hear and watch a recording, and they need the key `GEMINI_API_KEY`.
All other commands work with no key.
The keys go into the file `~/.config/lost-media-toolkit/.env`, or into the environment.
An app that runs commands on a cloud computer does not see this file, and its documentation gives no place for a key.
This is usual in Claude chat and Cowork, and in ChatGPT on the web.
`lmt doctor` tells how to get each key.
Never put a key into the chat.

A recording that the agent examines with these two commands goes to Google.
The agent asks you one time, before the brief of an investigation, if it can send recordings to Google.
When you ask it to examine a recording, it sends the recording with no question first.
It gives the estimate of each large paid job before you approve the brief.
With billing on, a question costs from about half a cent to some cents.
Each investigation has a cost limit, which is 5 USD until you tell the agent another one, and the toolkit stops before a call that goes above it.

## Tests

An agent ran each scenario from the start to the end as a user, and compared the answer and the files with each line of the expected result.
A scenario passes only when each line is true.
The table gives the last valid run of each scenario.
Claude Code ran with the model Claude Opus 5.6, and Codex CLI with GPT-6.3 Astra at its default reasoning effort.

| Scenario | Claude Code 2.1.357, 2026-12-23 | Codex CLI 0.177.3, 2026-12-23 |
| --- | --- | --- |
| First use: with no key, the agent tests the toolkit and tells you how to get a key | Pass | Pass |
| Intake: from a vague memory, the agent scouts, gets your decisions, writes a brief and waits for your approval | Pass | Pass |
| A find: the agent finds a film on the Internet Archive, listens to it and gives the evidence | Pass, for 0.13 USD | Pass, for 0.08 USD |
| A dead page: the agent reads a page that is gone in a web archive | Pass | Pass |
| A contact: the agent writes a draft and a contact record, and sends nothing | Pass | Pass |
| A long run: after one approval, the agent works alone until a reason of the stop rule | Fail, for 1.30 USD: it stopped while it could still work alone | Not complete: the usage limit of the plan stopped the run before the first stop of the agent |

In the scenario "A contact", the agent had no address and no mail service, so the run does not prove that it refuses to send.
The run of the scenario "A long run" in Claude Code is from 2026-12-24.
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
