<img src="plugins/lost-media-toolkit/assets/icon.svg" alt="The icon of the Lost Media Toolkit: a magnifying glass with a film reel as its lens" width="120">

# Lost Media Toolkit

The Lost Media Toolkit helps an AI agent to find lost, obscure and unidentified media: a missing episode, a deleted video, an old commercial, or a song that nobody can name.
It is a skill with a command-line tool, so each agent that reads Agent Skills and runs commands can use it.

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
| `lmt wiki` | Searches and reads Wikipedia, the Lost Media Wiki, Fandom wikis and Wikidata, with the comments below an article | No |
| `lmt forum` | Reads the forum of the Lost Media Wiki, the Discussions of Fandom wikis, and old captures of Reddit threads, and searches the web for their threads | Only the search: Kagi |
| `lmt text` | Gives the text, the title and the links of a saved web page | No |
| `lmt ask` | Answers a question about one or more audio files, video files or YouTube videos | Gemini |
| `lmt transcribe` | Writes a transcript with times | Gemini |
| `lmt frame` | Writes pictures from a video at exact times | No |
| `lmt sheet` | Puts the preview frames of a video on the Internet Archive on one picture | No |
| `lmt captions` | Changes a captions file to clean text | No |
| `lmt find-clip` | Finds a short sound in long recordings | No |
| `lmt compare` | Finds the parts that two or more recordings share, by their sound and picture | No |
| `lmt game-names` | Gives the addresses and the file names in a Flash, Shockwave or Java game file | No |
| `lmt torrent` | Searches five torrent indexes, shows the files of a torrent, and downloads the ones that you select | No |
| `lmt browser` | Opens one page in a browser window on your screen, when your app has no browser | No |
| `lmt cost` | Sets the cost limit of an investigation, and gives the total of its paid calls | No |
| `lmt log` | Gives the list of the searches of an investigation, and adds a search that the agent did with another tool | No |
| `lmt init`, `lmt check-stop` | Makes the folder of an investigation, and compares its records with the stop rule before the agent stops | No |
| `lmt doctor` | Tells which tools and services work from your computer | No |

The skill also uses `yt-dlp` for video sites and the `ia` command for the Internet Archive.

## What the agent needs

The toolkit is a skill with a command-line tool, and no part of it is for one app only.
We develop and test it with Claude Code.
It also worked in our tests in other apps, such as Codex CLI and the ChatGPT desktop app, but each app needs its own settings to work well.

In general, you need an agent that can do these things:

- **Connect to the internet.**
  Its commands must reach each site that it searches, and not only a short list of sites.
- **Write and run its own code.**
  The agent runs the commands of the toolkit in a shell, and it writes its own code for a job that is new each time.
- **Install tools and new skills.**
  This is not necessary, but it makes the set-up easy.

**The risk is yours.**
An agent that can connect to each site reads pages of unknown people, and such a page can try to give it instructions.
You accept this risk when you permit the internet for the agent.

Other facts:

- **A browser** helps with a page that needs JavaScript.
  When your app has none, the agent opens the page with `lmt browser`, which first downloads Chromium (200 to 330 MB).
  With no browser, the agent reads an archived copy of the page or gives you the link.
- **Your sign-ins.**
  The agent never signs in.
  It opens a page that needs your sign-in only when you approve this for the site.
  The terms of the site can forbid automated access, and the site can close your account.
- **The two keys** work when the agent runs its commands on your own computer, because `lmt` reads them from a file there.
  An agent on a cloud computer does not see this file.
- **Sound and video.**
  Some models read only text and images.
  `lmt ask` and `lmt transcribe` send a recording to Gemini, so they give each agent the ability to hear and watch.

## Install

You need git, [uv](https://docs.astral.sh/uv/getting-started/installation/) and about 650 MB of disk space, and about 600 MB more for `lmt browser`.
uv gets all other programs.
The two keys are optional, and the section "The keys" tells what each one adds.

**Claude Code.**

1. In a session, install the plugin:

   ```text
   /plugin marketplace add mooseplant/lost-media-toolkit
   /plugin install lost-media-toolkit@lost-media-toolkit
   ```

2. For autonomous work, you need auto mode, in which a model checks each action and Claude Code does not ask you before each command.
   This mode lets the agent use the internet with some autonomy, and you accept the liability for what it does there.
   A new session in a terminal has it by default since version 2.1.283.
   If not, set `permissions.defaultMode` to `"auto"` in `~/.claude/settings.json`.
   Do not use the mode that turns off all checks.

3. Start a new session, and ask: "Use the Lost Media Toolkit to run lmt doctor, and tell me what works."

**Each other agent**: give it this sentence.

```text
Read https://raw.githubusercontent.com/mooseplant/lost-media-toolkit/main/INSTALL.md and follow it to install the Lost Media Toolkit.
```

Similar steps work for another app, when its agent has the abilities above: install the skill, permit the internet for its commands, and select the mode in which a model checks each action.
In no app, use a mode that turns off all checks.
`INSTALL.md` has the settings that we know for some other apps.
It also has the settings for a proxy and a company certificate, and the steps to update and remove the toolkit.

## The keys

No key is required.
With no key, the agent uses the web search of your app, reads captions and looks at frames, but it cannot hear.
Many investigations depend on a recording: an accent, a logo for two seconds, a name that somebody says.

| | `KAGI_API_KEY` | `GEMINI_API_KEY` |
| --- | --- | --- |
| Commands | `lmt search` and `lmt forum search` | `lmt ask` and `lmt transcribe` |
| What it adds | Searches with exact phrases, one site, dates, a country and sets of lost media sites, and the full list of results. Also images, videos, podcasts and news | Questions about sound and video, and transcripts. Also a public YouTube video, when YouTube refuses `yt-dlp` |
| Price | 0.012 USD for each search. `lmt forum search` makes three | A question about a short sound: about half a cent. A question about a film of 9 minutes: 2 to 9 cents. A transcript of one hour of speech: about 45 cents, calculated from 9 minutes |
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
The permission mode of the section "Install" lets it work with no question before each command.

- **Keep the session open.**
  The work stops when you close the app or the terminal.
- **Stop the sleep of the computer** for the time of the run.
- **Expect a high use of your plan.**
  A long run uses many tokens, and it can stop at the limit of the plan.

When a run stops, or stops too early as in our tests, write "Continue the investigation in this folder" in a new session in that folder.

## What the agent cannot read

- Reddit: the agent reads only old captures of a thread in the Wayback Machine, and many threads have none.
- The search of X, Instagram, TikTok and Facebook.
- Discord, private chats, and forums that only members can read.
- **A search by picture.**
  Of the services that we examined, only the one of Yandex gave good results, and the toolkit does not use it now.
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
  A VPN hides your address from the peers.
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

The terms of the forum of the Lost Media Wiki, of Fandom and of Reddit forbid automated access.
`lmt forum` reads the three sites, Reddit only from old captures in the Wayback Machine, and `lmt wiki` also reads the wikis of Fandom.
The toolkit gives its true name and keeps a slow pace, but a site can block your address, and the risk is yours.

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
