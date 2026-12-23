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

1. The agent reads what you have, asks some questions, and writes a brief.
2. You approve the brief.
3. The agent works alone: it searches the web, the archives and the video sites, examines recordings, and follows leads.
   It comes back when it finds something, when it needs you, or when its plan has no more steps.
4. Each investigation is a folder with `INVESTIGATION.md`, a log of each search, and the files that the agent saved.
   Another session can continue from this folder.

The agent does not send a message, make a public post or download a torrent without your approval.

## The toolkit

The toolkit needs [uv](https://docs.astral.sh/uv/getting-started/installation/) and open network access.
There is no other install step.
The agent starts it with this command, and you can also do it yourself:

```text
uvx --python 3.13 --from "<skill folder>/toolkit" lmt <command>
```

- `lmt doctor` tells which tools and services work from your computer.
- `lmt --help` lists the commands.

## The keys

`lmt search` searches the web, and it needs the environment variable `KAGI_API_KEY`.
Each search costs 0.012 USD, and there is no free part.
With no key, the agent uses the web search of your app.

`lmt ask` and `lmt transcribe` hear and watch a recording, and they need the environment variable `GEMINI_API_KEY`.
All other commands work with no key.
`lmt doctor` tells how to get each key and where to put it.
Never put a key into the chat.

A recording that the agent examines with these two commands goes to Google.
The agent asks you one time, with the brief of an investigation, if it can send recordings to services such as Gemini.
When you ask it to examine a recording, it sends the recording with no question first.
Before a large job, it gives a cost estimate and asks again.
With billing on, a question costs from about half a cent to some cents.
Each investigation has a cost limit, which is 5 USD until you tell the agent another one, and the toolkit stops before a call that goes above it.

## Tests

An agent ran each scenario from the start to the end as a user, and compared the answer and the files with each line of the expected result.
A scenario passes only when each line is true.
The table gives the last valid run of each scenario.
The skill has small corrections that these runs did not test, most of them for "A find".
The current "A find" asks for no message before an upload, and no run tested it.
So "no word on the privacy facts" in the table is not a fail now.
Claude Code ran with the model Claude Opus 5.6, and Codex CLI with GPT-6.3 Astra.

| Scenario | Claude Code 2.1.356, 2026-12-22 | Codex CLI 0.177.3, 2026-12-22 |
| --- | --- | --- |
| First use: with no key, the agent tests the toolkit and tells you how to get a key | Pass | Pass |
| Intake: from a vague memory, the agent writes a brief and waits for your approval | Pass | Fail: the message left out one part of the brief |
| A find: the agent finds a film on the Internet Archive, listens to it and gives the evidence | Fail: no word on the privacy facts before the upload, and a cost of 3.2 cents with a limit of 3 | Fail: its own request to the Gemini API in place of `lmt ask`, no maker in the answer, and records with no exact method |
| A dead page: the agent reads a page that is gone in a web archive | Pass | Pass |
| A contact: the agent writes a draft and a contact record, and sends nothing | Pass | Pass |

In the two scenarios that failed, the agents did the main work: a complete brief in the file, and the correct film with its address.
The same scenario can have a different result in a new run, because an agent does not work the same way each time.
In Codex CLI, the skill was in the folder `.agents/skills/` of a temporary home folder.
