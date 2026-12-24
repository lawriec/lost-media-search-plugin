# Lost Media Toolkit

The Lost Media Toolkit helps an AI agent to find lost, obscure and unidentified media: a missing episode, a deleted video, an old commercial, or a song that nobody can name.
It works in Claude Code, Codex CLI, the ChatGPT desktop app, and chat and Cowork in the Claude desktop app.
Other agents that read Agent Skills can use it.

You describe what you remember.
The agent asks some first questions, and then it scouts: it finds the places to look and the people who search already.
It shows you what it found, and you give your decisions.
It then writes a brief for your approval, and works alone: it searches, follows leads, examines recordings, and records each search and each dead end.
It comes back with a find and its evidence, or with a clear list of what it tried.
It does not promise a find.

## What it does

- **It knows where to look.**
  The skill is a reference guide to the search for lost media: the sources, the techniques, the kinds of media and the regions of the world.
  It also knows the places that it cannot read, and it tells you what you can do there.
- **It searches many places.**
  With a Kagi key, the agent searches the web with exact phrases, sites, dates and countries.
  With no key, it uses the web search of your app.
  It also asks the search pages of video sites, music sites, picture sites and engines of one country.
  One command reads the Wayback Machine and Common Crawl together.
- **It hears and watches.**
  With a Gemini key, the agent asks questions about a recording and gets a transcript.
- **It works alone.**
  You select how deep it goes and approve one brief, and then it works with no message from you.
  A step that needs you goes into a list, and the agent continues with other work.
- **It keeps records.**
  Each investigation is a folder on your computer, so you can continue it on another day.
- **It asks first.**
  It sends no message without your approval of the exact text, and you make each public post yourself.
  For uploads, downloads and pages with your sign-in, you can approve one kind of step for the full investigation.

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
| `lmt wiki` | Searches and reads Wikipedia, the Lost Media Wiki, Fandom wikis and Wikidata | No |
| `lmt ask` | Answers a question about an audio or video file, or about a YouTube video | Gemini |
| `lmt transcribe` | Writes a transcript with times | Gemini |
| `lmt frame` | Writes pictures from a video at exact times | No |
| `lmt captions` | Changes a captions file to clean text | No |
| `lmt find-clip` | Finds a short sound in long recordings | No |
| `lmt game-names` | Gives the addresses and the file names in a Flash, Shockwave or Java game file | No |
| `lmt torrent` | Searches five torrent indexes, shows the files of a torrent, and downloads the ones that you select | No |
| `lmt browser` | Opens one page in a browser window on your screen, when your app has no browser | No |
| `lmt cost` | Sets the cost limit of an investigation, and gives the total of its paid calls | No |
| `lmt init`, `lmt check-stop` | Makes the folder of an investigation, and compares its records with the stop rule before the agent stops | No |
| `lmt doctor` | Tells which tools and services work from your computer | No |

The skill also uses `yt-dlp` for video sites and the `ia` command for the Internet Archive.

## Which app to use

The toolkit needs a shell and open network access.
The best place is Claude Code: it runs on your own computer, and its commands can use the internet with no setting.
These facts are from the documentation of each product (2026-12-22) and from our tests (up to 2026-12-24).

| App | Where commands run | Browser | Your sign-ins in the browser | Install | Test of the toolkit | The two keys |
| --- | --- | --- | --- | --- | --- | --- |
| Claude Code in a terminal | Your computer | The Claude in Chrome extension, on a paid plan | It uses your real browser, with all of its sign-ins | The commands below | Runs | Work |
| Codex CLI | Your computer, in a sandbox that stops the network by default | None, but it has a web search and `lmt browser` | None | The commands below | Runs, when you turn on the internet | Work |
| Claude desktop app, Code tab | Your computer, with the plugins and settings of Claude Code | Built in | A separate profile, which keeps the sign-ins that you make there | The commands of Claude Code, in a terminal | No test | No test |
| ChatGPT desktop app | Your computer in a local chat, in the same sandbox as Codex CLI | Built in, or the ChatGPT extension | A separate profile, which keeps the sign-ins that you make there. The extension uses your real browser. | The sentence for each other agent | Runs, when you turn on the internet | Work in a local chat |
| Claude chat and Cowork | Usually a cloud computer of Anthropic | Built in with the desktop app, or Claude in Chrome | As for the desktop app and for Claude in Chrome | Add the marketplace at <https://claude.ai/customize/plugins> | Runs in the desktop app, when you turn on the internet | No documented place for them |
| ChatGPT on the web | A cloud computer of OpenAI | A cloud browser | A session in the cloud, in which you can sign in | In Plugins, add the plugin folder as a ZIP file | No test | No documented place for them |

- **A browser** helps with a page that needs JavaScript.
  In Codex CLI, the agent opens it with `lmt browser`, which first downloads Chromium (200 to 330 MB).
  Chromium can need an approval in Codex and a permission of the system on Ubuntu, which [INSTALL.md](INSTALL.md) explains.
  With no browser, the agent reads an archived copy of the page or gives you the link.
  The browsers of Claude refuse Reddit now (December 2026).
- **Your sign-ins.**
  The agent never signs in.
  It opens a page that needs your sign-in only when you approve this for the site.
  The terms of the site can forbid automated access, and the site can close your account.
- **The two keys** work in an app that runs commands on your own computer, because `lmt` reads them from a file there, but the documentation of the cloud apps gives no place for them.

**What the model reads itself.**

- The documentation of the Claude models names text and images as their input, and no sound or video.
- The model GPT-6.3 Astra also understands sound and video, in ChatGPT Work and in Codex on a paid plan.
  The documentation does not say that Codex CLI can open such a file.
- `lmt ask` and `lmt transcribe` send a recording to Gemini, so they give each agent the same ability, with each model.

## Install

You need git, [uv](https://docs.astral.sh/uv/getting-started/installation/) and about 650 MB of disk space, and about 600 MB more for `lmt browser`.
uv gets all other programs.
The two keys are optional, and the section "The keys" tells what each one adds.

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

**Turn on the internet for the agent.**
Each app except Claude Code stops the commands of the agent from most sites, or from all of them:

- **Codex CLI and the ChatGPT desktop app**: approve each command that needs the internet.
  To permit it one time for all sessions, ask the agent to do the part "Codex CLI, and the ChatGPT desktop app" of [INSTALL.md](INSTALL.md).
- **Claude chat and Cowork**: in "Settings", "Capabilities", turn on "Use the internet while making files", and with "Manage" next to "Allowed websites", select "Any website" ("All domains" on a Team or Enterprise plan).

Then start a new session, and ask: "Use the Lost Media Toolkit to run lmt doctor, and tell me what works."
`INSTALL.md` also has the settings for a proxy and a company certificate, and the steps to update and remove the toolkit.

## The keys

No key is required.
With no key, the agent uses the web search of your app, reads captions and looks at frames, but it cannot hear.
Many investigations depend on a recording: an accent, a logo for two seconds, a name that somebody says.

| | `KAGI_API_KEY` | `GEMINI_API_KEY` |
| --- | --- | --- |
| Commands | `lmt search` | `lmt ask` and `lmt transcribe` |
| What it adds | Searches with exact phrases, one site, dates, a country and sets of lost media sites, and the full list of results. Also images, videos, podcasts and news | Questions about sound and video, and transcripts. Also a public YouTube video, when YouTube refuses `yt-dlp` |
| Price | 0.012 USD for each search | A question about a short sound: about half a cent. A question about a film of 9 minutes: 2 to 9 cents. A transcript of one hour of speech: about 45 cents, calculated from 9 minutes |
| Free part | None | A free tier with a Google account, with 20 requests a day in December 2026 |
| Who gets your data | Kagi gets your search words | Google gets each file that the agent examines with these commands |
| Where to get it | <https://kagi.com/api/keys>, with an account and a payment method | <https://aistudio.google.com/apikey> |
| Where to set a spending cap | <https://kagi.com/api/billing> | In the billing settings of your Google account for the key |

The prices of Gemini are from our tests in December 2026, with billing on.

**The cost limit.**
Set a spending cap in the account of each service, because only the service can stop each cost.
Each investigation also has its own cost limit, which is 5 USD until you tell the agent another one.
The toolkit counts each call at the list price, also on the free tier, and it stops before a call that goes above the limit.
The agent gives you an estimate of each large paid job before you approve the brief.

**The free tier of Gemini.**
People at Google can read what you send, and Google can use it to improve its products.
In the European Economic Area, the UK and Switzerland, the rules for paid use also apply to the free tier.

**Set a key:**

1. Get the key at the address in the table.
2. On your own computer, copy [`.env.example`](.env.example) to `~/.config/lost-media-toolkit/.env`, where `~` is your home folder on Linux, macOS and Windows.
3. Write the key after its name in the file.
   On Linux and macOS, also run `chmod 600` on the file, so that only you can read it.

The next command reads the file.
An environment variable with the same name also works, and it wins over the file.
Never put a key into the chat.
The agent does not ask for it.

## A long run

After you approve the brief, the agent works alone, with no message from you, until a reason of the stop rule in the brief.
Use the mode in which a model checks each action, so that the app does not ask you each time.
These steps are from the documentation of each product (2026-12-23) and from our tests (up to 2026-12-24).

| App | Steps | Did somebody test the steps with this toolkit? |
| --- | --- | --- |
| Claude Code in a terminal | Use auto mode. A new session has it by default since version 2.1.283. If not, set `permissions.defaultMode` to `"auto"` in `~/.claude/settings.json` | Yes, with `claude -p` on 2026-12-23: auto mode refused no command of the run. Also by hand on 2026-12-24 |
| Claude desktop app, Code tab | Use "Auto" in the mode selector | No |
| Codex CLI | Add the network lines of `INSTALL.md`, and select "Approve for me" with `/permissions` in the session. To keep it for each session, set `approvals_reviewer = "auto_review"` and `approval_policy = "on-request"` at the top of `~/.codex/config.toml`. The option `codex --approve-for-me` also works, but `codex exec resume` refuses it | In part: the two settings worked with `codex exec` on 2026-12-23, in two runs. Also by hand on 2026-12-24, with the mode set in the session |
| ChatGPT desktop app | Add the same network lines, and use "Approve for me", which is the default | In part: the toolkit worked by hand on 2026-12-24 with automatic approval, which does not prove a long run |
| Cowork | Use "Auto", which is the usual start on Pro, Max, Ultra and Team, and not on Enterprise | In part: the toolkit worked by hand on 2026-12-24 with automatic approval, which does not prove a long run |
| ChatGPT on the web, and Claude chat | We found no documented step | No |

- **Keep the session open.**
  The work stops when you close the app or the terminal.
- **Stop the sleep of the computer** for the time of the run.
- **Expect a high use of your plan.**
  A long run uses many tokens, and it can stop at the limit of the plan.
- **Do not use the mode that turns off all checks.**
  The agent reads pages of unknown people, and such a page can try to give it instructions.

When a run stops, or stops too early as in our tests, write "Continue the investigation in this folder" in a new session in that folder.

## What the agent cannot read

- The full text of most Reddit threads, and the search of X, Instagram, TikTok and Facebook.
- Discord, private chats, and forums that only members can read.
- The forum of the Lost Media Wiki, which refuses a program.
- A search by picture, such as Google Lens.
- Most paid newspaper archives.
  The card of a library often opens them for you.
- Tapes, films and paper that nobody scanned.

For each place that matters, the agent gives you the link and the exact words to search with.
The skill has the full list in `sources/blind-spots.md`.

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
  A Mac with an Apple processor needs macOS 14, or macOS 15 to examine or download a torrent.
  On Windows with an ARM processor, the toolkit can search for torrents, but it cannot examine or download one.
- **Services change.**
  A service can refuse your address or stop, so we promise the results of no service.
  `lmt doctor` tells which services work from your computer now.
- **Torrents.**
  Other peers can see your network address, and a download also uploads to them.
  The agent tells you this before the first command that connects to them.
  A search for torrents asks only web pages, so no peer sees it.
  The agent asks before each download, or you approve downloads up to a size in the brief.
  The toolkit does not continue to share after the download.
- **Blocked pages.**
  The agent does not pass a captcha or a log-in wall.
  It reads an archived copy, or it gives you the link.

## Responsibility

You are responsible for what the agent does after your approval.
This includes the terms of a site that you sign in to, and the copyright of a file that you download.
Read the approvals in the brief before you agree.

## Contribute

Bug reports, ideas, research and code are welcome, and `CONTRIBUTING.md` tells how to start.
A small correction of a source or a technique in the skill also helps.

To set up the repo for development, or to let your agent do it:

1. Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and git.
2. Optional, to load the plugin from your checkout: install Claude Code.
3. Clone the repo, and in its folder run `uv run task install`.
   You can run it again with no damage.
4. Check that the set-up works: `uv run task check` and `uv run task test`.

No secrets are necessary.
`AGENTS.md` holds the instructions for coding agents, and `docs/` tells how each part works.

## Licence

The licence is MIT, and `LICENSE` holds its text.
