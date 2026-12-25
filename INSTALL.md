# Install the Lost Media Toolkit

This guide is for an agent that installs the toolkit for a user.
A person can also follow it.

The repository is `mooseplant/lost-media-toolkit` on GitHub.
In this guide, `<repository>` stands for that name.

## Before you start

- Tell the user what you will install, and in which folders.
  The skill goes into the folder of the harness.
  uv puts the packages and Python into its own folders, and the toolkit keeps its data in a state folder.
  All of this needs about 650 MB, and the first run of `lmt browser` needs about 600 MB more.
- Never ask for a key, a password or cookies in the conversation.
  The user puts a secret into the `.env` file of step 3, or into the environment.
- Ask the user before you change a settings file or install a program.
  The install of a plugin also writes the plugin into the settings of the harness.

The toolkit needs these things:

- **A shell with network access.**
  At the first run, it gets packages from pypi.org, and possibly Python from github.com.
  Later, it calls the services and the sites that it searches.
- **uv.**
  Check it with `uv --version`.
  If uv is missing, give the user the command for their system from <https://docs.astral.sh/uv/getting-started/installation/>, and run it only when the user agrees.
- **git.**
  Each install gets the repository with it.
  Check it with `git --version`, and if it is missing, ask the user to install it.

You do not install Python, ffmpeg or `yt-dlp`, because uv gets them.

## Step 1: install the skill

Use the part for the harness that you run in.

### Claude Code, and the Code tab of the Claude desktop app

```bash
claude plugin marketplace add <repository>
claude plugin install lost-media-toolkit@lost-media-toolkit
```

`claude plugin list --json` gives `installPath` for the plugin `lost-media-toolkit@lost-media-toolkit`.
The skill folder is `<installPath>/skills/lost-media-search`.

### Codex CLI, and the ChatGPT desktop app

```bash
codex plugin marketplace add <repository>
codex plugin add lost-media-toolkit@lost-media-toolkit
```

The ChatGPT desktop app uses the plugins and the configuration of Codex CLI on the same computer.
If the command `codex` is not there, use the part "Another agent" below.

The second command gives the plugin root.
The skill folder is `<plugin root>/skills/lost-media-search`.

By default, Codex stops the network, and it lets a command write only in the current folder and in temporary folders.
In a folder without version control, it can start as read-only.
The toolkit needs more, so propose two changes of `~/.codex/config.toml` to the user, with the full path of the home folder.

At the top of the file, above the first line that starts with `[`:

```toml
sandbox_mode = "workspace-write"
```

At the end of the file:

```toml
[sandbox_workspace_write]
network_access = true
writable_roots = ["<home>/.cache/uv", "<home>/.local/share/uv", "<home>/.local/state/lost-media-toolkit"]
```

- When the file already has one of these keys or this table, change it and do not add a second one.
- These lines let each command in each Codex session use the network, so the user decides.
  With no such lines, Codex asks the user for approval when a command needs the network.
- The three folders are the ones on Linux.
  On another system, `uv cache dir` gives the first one, and `uv tool dir` and `uv python dir` give the two parts of the second one.
  The line `state folder` of `lmt doctor` gives the third one.
- `lmt browser` does not start in this sandbox, because Chromium needs a sandbox of its own.
  Codex then asks for an approval to run the command outside it.
- The user then starts a new Codex session, and you continue there with step 2.

### Claude chat and Cowork

The user does these steps:

1. Add the marketplace `<repository>` at <https://claude.ai/customize/plugins>, and install the plugin.
2. In "Settings", "Capabilities", turn on "Use the internet while making files".
   Click "Manage" next to "Allowed websites", and select "Any website".
   The usual level opens only the sites for packages, so the toolkit starts, but it reaches no wiki and no archive.
   On a Team or Enterprise plan, an administrator selects "All domains".
   This setting lets the agent reach each site, so the user decides.
3. Start a new chat.

### Another agent

An agent that reads Agent Skills needs only the skill folder.

1. Get the repository into a new temporary folder: `git clone --depth 1 https://github.com/<repository> <temporary folder>`.
2. Copy the folder `plugins/lost-media-toolkit/skills/lost-media-search` into the folder where your harness reads the skills of the user.
   The documentation of the harness gives this folder.
   Many harnesses read `~/.agents/skills/`, and then the result is `~/.agents/skills/lost-media-search/SKILL.md`.
   Make the folder if it is not there.
   If it already holds a folder `lost-media-search`, replace that folder, because a copy over it mixes old and new files.
3. Delete the temporary folder.

Copy the full folder, because the toolkit is in it.

## Step 2: check the toolkit

Run this command with the full path of the skill folder:

```bash
uvx --python 3.13 --from "<skill folder>/toolkit" lmt doctor
```

The first run takes about one minute, or more on a slow connection, because it gets all the parts.
The exit code is 0 when the set-up is correct.

| State | What you do |
| --- | --- |
| `ok` | Nothing |
| `fail` | Do the `remedy` of the line, then run the command again. |
| `refused`, `down` | The set-up is correct, and the service does not work from this computer now. Tell the user, with the `remedy`. Do not run the command again for it. |
| `skip` | An optional part is not set up. Tell the user what it adds. |

These parts are optional:

- `Kagi key`: the commands `lmt search` and `lmt forum search`, with operators, a region, dates and sets of sites.
- `Gemini key`: the commands that hear and watch a recording.
  With no key, `Gemini model` also has the state `skip`.
- `torrent`: the commands that examine or download a torrent.
  There is nothing to install now, because the agent starts these commands with one more package when an investigation needs them.
  The search for torrents works with no extra part.
- `browser`: the command `lmt browser`, which opens a page in a window for a harness that has no browser.
  There is nothing to install now: its first run downloads Chromium, which has 200 to 330 MB.

Step 3 tells how to set the two keys.

## Step 3: the two keys

Each key is optional, and each other command works with no key.

| Key | What it opens | Where the user gets it |
| --- | --- | --- |
| `KAGI_API_KEY` | `lmt search` and `lmt forum search`. With no key, the agent uses the web search of the harness | Make an account at <https://kagi.com>. Add a payment method and a spending cap at <https://kagi.com/api/billing>. Copy the key from <https://kagi.com/api/keys> |
| `GEMINI_API_KEY` | `lmt ask` and `lmt transcribe`, with which the agent can hear and watch a recording | <https://aistudio.google.com/apikey>, with a Google account |

Each search with the Kagi key costs 0.012 USD, and there is no free part.
`README.md` of the repository gives the costs of the Gemini key.

The keys work when the harness runs commands on the computer of the user.
Claude chat and Cowork usually run them on a cloud computer, and ChatGPT on the web always does.
Their documentation gives no place for a key.
There, tell the user this, and go to step 4.

Ask the user one time which keys they want.
If they want none, go to step 4.
If they want one, tell the user these steps, and let the user do them:

1. Get the key.

2. Make the file `~/.config/lost-media-toolkit/.env`, with one line for each key.
   The place is the same on Linux, macOS and Windows:

   ```text
   KAGI_API_KEY=<key>
   GEMINI_API_KEY=<key>
   ```

3. On Linux and macOS, run `chmod 600 ~/.config/lost-media-toolkit/.env`.

The next `lmt` command reads the file, with no new start of the harness.
If a sandbox refuses access to the file, set each key as an environment variable, and start the harness again.
An environment variable wins over the file.

The agent does not write the key into a file, it does not print the key, and it does not read the `.env` file.
If Codex does not see a key of the environment, look for `ignore_default_excludes = false` in `~/.codex/config.toml`: this line removes each variable with `KEY` in its name.

## Step 4: optional settings

Do this step only when the user needs one of these.

**A proxy.**
In a network that needs a proxy, set `HTTPS_PROXY` and `HTTP_PROXY` to an address that starts with `http://` or `https://`.
A SOCKS proxy is not supported.
A password in the address is a secret, so the user sets it.

**The certificate of a company.**
Some networks decrypt each connection with their own certificate.
Set `SSL_CERT_FILE` to a PEM file with the certificate of the proxy and the public certificates.
This file replaces the default list, so it must hold them all.
`ia` reads `REQUESTS_CA_BUNDLE` in its place.
`lmt browser` reads the certificates of the system, and `NODE_EXTRA_CA_CERTS` for the download of Chromium.
`yt-dlp` reads `SSL_CERT_FILE` only with the line `--compat-options no-certifi` in its configuration file.

**When Chromium finds "No usable sandbox".**
Ubuntu 23.10 and later stop a part of the system that the sandbox of Chromium needs, and `lmt browser` then does not start.
The error of `lmt browser` then gives one command, which adds an AppArmor profile for the Chromium in the state folder.
A program that can write a file at the path of this profile also gets the permission, so the user decides.
The command needs the password of the user, so the user runs it.
In the sandbox of Codex, the approval of step 1 is also necessary.

**When YouTube asks for a sign-in.**
YouTube can refuse `yt-dlp` with "Sign in to confirm you're not a bot".
It does this for a network address that it does not trust, for example the address of a VPN.
`lmt doctor` tells when this occurs.

1. Try with no VPN.
2. `lmt ask` and `lmt transcribe` read a public video by its address, with no YouTube account.
   With billing on the key, this costs money.
3. Only when you need `yt-dlp` itself, for a download, the comments or the data, the user sets a cookies file:
   - Use a second Google account, never the main one.
     YouTube can close an account that a program uses.
   - Export only the cookies of `youtube.com` to a file.
     The steps are at <https://github.com/yt-dlp/yt-dlp/wiki/Extractors#exporting-youtube-cookies>.
   - Put the line `--cookies "<file>"` in `~/.config/yt-dlp/config` on Linux and macOS, or in `%APPDATA%\yt-dlp\config` on Windows.
     Keep the quotation marks, because a Windows path loses its `\` without them.
   - Do not give the cookies or the file to the agent.
     The output of `yt-dlp -J` and `yt-dlp -j` can show the cookies, so do not run these commands.
   - When the message comes back, export the cookies again.
     Remove the line when you do not need it.

## Step 5: the permission mode

Some harnesses ask the user before each command, and an investigation has many commands.
Tell the user the mode in which a model checks each action, and how to select it.
The user selects it: do not change your own permissions.

- **Claude Code**: auto mode.
  A new session in a terminal has it by default since version 2.1.283.
  If not, the user sets `permissions.defaultMode` to `"auto"` in `~/.claude/settings.json`.
  In the Code tab of the Claude desktop app, the user selects "Auto" in the mode selector.
- **Codex CLI**: "Approve for me", which the user selects with `/permissions` in the session.
  To keep it for each session, the user sets `approvals_reviewer = "auto_review"` and `approval_policy = "on-request"` at the top of `~/.codex/config.toml`.
  In the ChatGPT desktop app, "Approve for me" is the default.
- **Cowork**: "Auto", which is the usual start on a Pro, Max, Ultra or Team plan, and not on an Enterprise plan.
- **Claude chat, and ChatGPT on the web**: their documentation gives no such mode.
- **Another agent**: the documentation of the harness names such a mode, if it has one.

Propose only a mode in which a model or the user checks each action.
The agent reads pages of unknown people, and such a page can try to give it instructions.

## Step 6: finish

1. Tell the user what `lmt doctor` found: the parts that work, the services that do not work from this computer now, and the optional parts.
2. Tell the user to start a new session, because the skill loads at the start of a session.
   In an open session of Claude Code, `/reload-plugins` also loads it.
3. Tell the user that they can start with a sentence such as "Use the skill lost-media-search to find a cartoon that I saw in 1994".

## Update

- Claude Code: `claude plugin marketplace update lost-media-toolkit`, then `claude plugin update lost-media-toolkit@lost-media-toolkit`.
- Codex CLI: `codex plugin marketplace upgrade lost-media-toolkit`, then `codex plugin add lost-media-toolkit@lost-media-toolkit`.
- Another agent: replace the skill folder.

The path of the skill folder can change with the version, so do not save it for later.

## Remove

1. Use the start command of step 2 for `lmt doctor --local`, which gives the path of the state folder.
2. Remove the plugin and its marketplace:
   - Claude Code: `claude plugin uninstall lost-media-toolkit@lost-media-toolkit`, then `claude plugin marketplace remove lost-media-toolkit`.
   - Codex CLI: `codex plugin remove lost-media-toolkit@lost-media-toolkit`, then `codex plugin marketplace remove lost-media-toolkit`.
   - Another agent: delete the skill folder.
3. Delete the state folder.
4. Tell the user what stays:
   - The folders of the investigations.
   - The packages and Python in the folders of uv, about 650 MB.
     Other programs can use them.
     `uv cache clean` empties the cache for all programs, and uv then downloads again what they need.
   - The keys and the other settings that the user made, such as the file `/etc/apparmor.d/lmt-browser`.
