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

## The Gemini key

`lmt ask` and `lmt transcribe` hear and watch a recording, and they need the environment variable `GEMINI_API_KEY`.
All other commands work with no key.
`lmt doctor` tells how to get the key and where to put it.
Never put the key into the chat.

A recording that the agent examines with these two commands goes to Google.
With billing on, a question costs from about half a cent to some cents.

## Tests

This section holds the results of the acceptance tests: the harness, its version, the date and the result.
There is no result now.
