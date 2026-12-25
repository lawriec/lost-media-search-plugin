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
When it examines or downloads a torrent, other peers can see your network address.
A VPN hides your address from the peers.
`INSTALL.md` of the repository gives the permission mode for your app, so that it does not ask you before each command.

## The toolkit

The toolkit needs [uv](https://docs.astral.sh/uv/getting-started/installation/) and open network access.
We develop and test it with Claude Code.
It also worked in our tests in other apps, such as Codex CLI and ChatGPT, but each environment needs its own settings to work well.
`INSTALL.md` of the repository has the settings that we know.
The agent starts it with this command, and you can also do it yourself:

```text
uvx --python 3.13 --from "<skill folder>/toolkit" lmt <command>
```

- `lmt doctor` tells which tools and services work from your computer.
- `lmt --help` lists the commands.

The terms of the forum of the Lost Media Wiki, of Fandom and of Reddit forbid automated access.
`lmt forum` and `lmt wiki` read these sites with a slow pace, and the risk is yours: a site can block your address.
A thread of Reddit comes only from old captures in the Wayback Machine, so many threads are not readable.

## The keys

`lmt search` and `lmt forum search` search the web, and they need the key `KAGI_API_KEY`.
Each search costs 0.012 USD, and there is no free part.
`lmt forum search` makes one search for each of three community sites.
With no key, the agent uses the web search of your app.

`lmt ask` and `lmt transcribe` hear and watch a recording, and they need the key `GEMINI_API_KEY`.
All other commands work with no key.
The keys go into the file `~/.config/lost-media-toolkit/.env`, or into the environment.
An agent that runs its commands on a cloud computer does not see this file.
`lmt doctor` tells how to get each key.
Never put a key into the chat.

A recording that the agent examines with these two commands goes to Google.
The agent asks you one time, before the brief of an investigation, if it can send recordings to Google.
When you ask it to examine a recording, it sends the recording with no question first.
It gives the estimate of each large paid job before you approve the brief.
With billing on, a question costs from about half a cent to some cents.
Each investigation has a cost limit, which is 5 USD until you tell the agent another one, and the toolkit stops before a call that goes above it.
