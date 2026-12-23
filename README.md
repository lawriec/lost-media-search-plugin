# Lost Media Toolkit

The Lost Media Toolkit helps an AI agent to find lost, obscure and unidentified media: a missing episode, a deleted video, an old commercial, or a song that nobody can name.
It works in Claude Code and in Codex CLI, and other agents that read Agent Skills can use it.

You describe what you remember.
The agent asks some questions, writes a brief for your approval, and then does the investigation: it searches, follows leads, examines recordings, and records each search and each dead end.
It comes back with a find and its evidence, or with a clear list of what it tried.
It does not promise a find.

## What it does

- **It knows where to look.**
  The skill is a reference guide to the search for lost media: the sources, the techniques, the kinds of media and the regions of the world.
- **It searches many places.**
  With a Kagi key, the agent searches the web with exact phrases, sites, dates and countries.
  With no key, it uses the web search of your app.
  One command reads the Wayback Machine and Common Crawl together.
- **It hears and watches.**
  With a Gemini key, the agent asks questions about a recording and gets a transcript.
- **It keeps records.**
  Each investigation is a folder on your computer, so you can continue it on another day.
- **It asks first.**
  It sends no message and makes no public post for you without your approval, and it asks before it downloads a torrent.

## What is where

| Path | Content |
| --- | --- |
| `plugins/lost-media-toolkit/` | The plugin, which is the only part that you install |
| `.../skills/lost-media-search/SKILL.md` | The skill: the method, the rules, and a table that tells the agent which file to read |
| `.../sources/` | Where to look: web search, web archives, video sites, wikis, forums, libraries, marketplaces |
| `.../techniques/` | How to do it: identify media, examine audio and video, write to a contact, find a hoax |
| `.../media/` | What is special for film and TV, commercials, music, games and print |
| `.../regions/` | The sites and the search terms of each region |
| `.../toolkit/` | The toolkit, the command line `lmt` |
| `INSTALL.md` | The install guide for an agent |
| `docs/` | How each part works, for a developer |
| `harness/`, `tests/` | The checks and the tests, for a developer |

The agent runs the commands of the toolkit for you:

| Command | What it does | Key |
| --- | --- | --- |
| `lmt search` | Searches the web, images, videos, podcasts and news | Kagi |
| `lmt archive` | Lists, counts, compares and gets old copies of pages in the Wayback Machine and Common Crawl | No |
| `lmt ask` | Answers a question about an audio or video file, or about a YouTube video | Gemini |
| `lmt transcribe` | Writes a transcript with times | Gemini |
| `lmt frame` | Writes pictures from a video at exact times | No |
| `lmt captions` | Changes a captions file to clean text | No |
| `lmt torrent` | Shows the files of a torrent, and downloads the ones that you select | No |
| `lmt cost` | Sets the cost limit of an investigation, and gives the total of its paid calls | No |
| `lmt init` | Makes the folder of an investigation | No |
| `lmt doctor` | Tells which tools and services work from your computer | No |

The skill also uses `yt-dlp` for video sites and the `ia` command for the Internet Archive.

## Which app to use

The toolkit needs a shell and open network access.
Thus the best place is an app that runs commands on your own computer.
These facts are from the documentation of each product and from our tests, on 2026-12-22.

If you have no preference, use Claude Code or Codex CLI, because the toolkit runs there in our tests.

| App | Where commands run | Browser | Install | Test of the toolkit |
| --- | --- | --- | --- | --- |
| Claude Code in a terminal | Your computer | The Claude in Chrome extension, on a paid plan | The commands below | Runs |
| Codex CLI | Your computer, in a sandbox that stops the network by default | None, but it has a web search | The commands below | Runs, when you permit the network |
| Claude desktop app, Code tab | Your computer, with the plugins and settings of Claude Code | Built in | The commands of Claude Code, in a terminal | No test |
| ChatGPT desktop app | Your computer in a local chat, in the same sandbox as Codex CLI | Built in | The sentence for each other agent | No test |
| Claude chat and Cowork | Usually a cloud computer of Anthropic | Built in with the desktop app, or Claude in Chrome | Add the marketplace at <https://claude.ai/customize/plugins> | No test |
| ChatGPT on the web | A cloud computer of OpenAI | A cloud browser | In Plugins, add the plugin folder as a ZIP file | No test |

- **A browser** helps with a page that needs JavaScript.
  With no browser, the agent reads an archived copy of the page or gives you the link.
- **In a cloud app**, a setting controls which sites a command can reach.
  In Claude chat and Cowork, the level for package sites is not sufficient for a search.
  The level that opens the web has the name "Any website", or "All domains" on a Team or Enterprise plan.
  The documentation does not tell how to set a key there, or if uv is there.
  When the toolkit does not start, the agent can still use the method of the skill with the tools of the app.

**What the model reads itself.**

- The documentation of the Claude models names text and images as their input, and no sound or video.
- The model GPT-6.3 Astra also understands sound and video, in ChatGPT Work and in Codex on a paid plan.
  The documentation does not say that Codex CLI can open such a file.
- `lmt ask` and `lmt transcribe` send a recording to Gemini, so they give each agent the same ability, with each model.

## Install

You need git, [uv](https://docs.astral.sh/uv/getting-started/installation/) and about 600 MB of disk space.
uv gets all other programs.
For `lmt search` you also need a Kagi key, and for `lmt ask` and `lmt transcribe` a Gemini key.

**Claude Code**, in a session:

```text
/plugin marketplace add lawriec/lost-media-toolkit
/plugin install lost-media-toolkit@lost-media-toolkit
```

**Codex CLI**, in a terminal:

```bash
codex plugin marketplace add lawriec/lost-media-toolkit
codex plugin add lost-media-toolkit@lost-media-toolkit
```

**Each other agent with a shell**: give it this sentence.

```text
Read https://raw.githubusercontent.com/lawriec/lost-media-toolkit/main/INSTALL.md and follow it to install the Lost Media Toolkit.
```

Then start a new session, and ask: "Run lmt doctor, and tell me what works."
`INSTALL.md` also has the settings for the Codex sandbox, a proxy and a company certificate.
It tells how to update and remove the toolkit.

## The Kagi key

`lmt search` uses the search service Kagi, and it needs a key.
The key is not required: with no key, the agent uses the web search of your app.

| | With no key | With a key |
| --- | --- | --- |
| Web search | The search of your app, which can ignore an operator | Also `lmt search`: exact phrases, one site, dates, a country, sets of lost media sites, and the full list of results |
| Images, videos, podcasts and news | What your app has | One search for each kind |
| Cost | None | 0.012 USD for each search, with no free part |
| Who gets your search words | The search of your app | Also Kagi |

**Set the key:**

1. Make an account at <https://kagi.com>.
2. Add a payment method at <https://kagi.com/api/billing>, and set a spending cap there.
3. Copy the key from <https://kagi.com/api/keys>.
4. Put it into the environment as `KAGI_API_KEY`, in the same way as the Gemini key below, and start the app again.

Each search counts against the cost limit of the investigation, which the next section gives.

## The Gemini key

The key is a core feature, but it is not required.
Many investigations depend on a recording: an accent, a logo for two seconds, a name that somebody says.
With no key, the agent can read captions and look at frames, but it cannot hear.

| | With no key | With a key |
| --- | --- | --- |
| Web archives, frames, captions, torrents | Yes | Yes |
| Questions about sound and video (`lmt ask`) | No | Yes |
| Transcripts (`lmt transcribe`) | No | Yes |
| A public YouTube video, when YouTube refuses `yt-dlp` | No | Yes |
| Cost | None | None on the free tier, or some cents for each call |
| Who gets a recording | Nobody gets it from the toolkit. Your app sends the frames and the text that the agent reads to its own model | Google gets each file that the agent examines with these two commands |

**The cost** with billing on, from our tests in December 2026:

- A question about a short sound: about half a cent.
- A question about a film of 9 minutes: 2 to 9 cents.
- A transcript of one hour of speech: about 45 cents, calculated from a transcript of 9 minutes.

The agent gives you an estimate before a large job.
Each investigation has a cost limit, which is 5 USD until you tell the agent another one.
The toolkit counts each call at the list price, also on the free tier, and it stops before a call that goes above the limit.

**The free tier** needs a Google account.
It permitted 20 requests a day in December 2026.
On the free tier, people at Google can read what you send, and Google can use it to improve its products.
In the European Economic Area, the UK and Switzerland, the rules for paid use also apply to the free tier.

**Set the key:**

1. Get it at <https://aistudio.google.com/apikey>.
2. Put it into the environment as `GEMINI_API_KEY`:
   - Claude Code: add `"env": {"GEMINI_API_KEY": "<key>"}` to `~/.claude/settings.json`.
   - Linux and macOS: add `export GEMINI_API_KEY="<key>"` to `~/.bashrc` or `~/.zshrc`.
   - Windows: open "Edit environment variables for your account" from the Start menu.
3. Start the app again.

Never put the key into the chat.
The agent does not ask for it.

## Choices

You can start with no key and no cookies, and change this later.

### With a VPN, or with none

| | With a VPN | With none |
| --- | --- | --- |
| Who sees your home address | The VPN hides it from the sites and from torrent peers | Each site sees it, and so do torrent peers |
| When a site refuses the address | The refusal is for the address of the VPN | The refusal is for your home address |
| Refusals | More probable, because many people share the address | Less probable, but we did not measure it |

What we measured: we tested the video sites from one computer only, through a VPN with the address of a hosting company.

- YouTube: 30 of 30 calls worked on 2026-12-20, and on 2026-12-22 it asked for a sign-in.
- Vimeo gave 403 and Bilibili gave 412 on the two days.

Nobody compared the same requests with a VPN and with none, and no test ran from the address of a home.
If sites refuse you and you use a VPN, a try with no VPN is a sensible first step, and `lmt doctor` shows the difference.
The agent never changes your address to pass a block.

### With a cookies file for YouTube, or with none

`yt-dlp` can use the sign-in of a Google account from a cookies file.
Start with none.

| | For | Against |
| --- | --- | --- |
| No cookies | No account is in danger, and there is nothing to set up | YouTube can refuse your address, and then `yt-dlp` gets no video. You see no video that needs an account |
| A cookies file | It opens videos with an age limit, and it can help when YouTube asks for a sign-in. We did not test it | YouTube can close the account. The file is a sign-in on your disk, and you must export it again when it becomes invalid |

- If you use cookies, make a second Google account only for this (a "burner" account).
  Never use your main account, because you can lose it.
- You set the file in the configuration of `yt-dlp`, and `INSTALL.md` gives the steps.
  The plugin has no code for cookies.
- Never give the cookies to the agent.
  The commands `yt-dlp -J` and `yt-dlp -j` can print them, so do not ask the agent to run these commands.

## Good to know

- **Systems.**
  The toolkit runs on Linux, macOS and Windows.
  The automatic tests run on Linux and on Windows, and not on macOS.
  A Mac with an Apple processor needs macOS 14, or macOS 15 for torrents.
  Torrents do not work on Windows with an ARM processor.
- **Services change.**
  A service can refuse your address or stop, so we promise the results of no service.
  `lmt doctor` tells which services work from your computer now.
- **Torrents.**
  Other peers can see your network address, and a download also uploads to them.
  The agent tells you this before the first torrent command, and it asks before each download.
  It does not continue to share after the download.
- **Blocked pages.**
  The agent does not pass a captcha or a log-in wall.
  It reads an archived copy, or it gives you the link.

## Contribute

Bug reports, ideas, research and code are welcome, and `CONTRIBUTING.md` tells how to start.
A small correction of a source or a technique in the skill also helps.

To set up the repo for development, or to let your agent do it:

1. Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and git.
2. Optional, for the plugin commands: install Claude Code and Node.js.
3. Clone the repo, and in its folder run `uv run task install`.
   You can run it again with no damage.
4. Check that the set-up works: `uv run task check` and `uv run task test`.

No secrets are necessary.
`AGENTS.md` holds the instructions for coding agents, and `docs/` tells how each part works.

## Licence

The licence is MIT, and `LICENSE` holds its text.
