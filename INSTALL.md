# Install the Lost Media Toolkit

This guide is for an agent that installs the toolkit for a user.
A person can also follow it.

The repository is `lawriec/lost-media-search-plugin` on GitHub.
In this guide, `<repository>` stands for that name.

## Before you start

- Tell the user what you will install, and in which folder.
- Never ask for a key, a password or cookies in the conversation.
  The user puts a secret into the environment.
- Ask the user before you change a settings file or install a program.

The toolkit needs two things:

- **A shell with network access.**
  At the first run, `uvx` gets packages from pypi.org, and possibly a version of Python from github.com.
- **uv.**
  Check it with `uv --version`.
  If uv is missing, give the user the command for their system from <https://docs.astral.sh/uv/getting-started/installation/>, and run it only when the user agrees.

You do not install Python, ffmpeg or `yt-dlp`, because uv gets them.

## Step 1: install the skill

Use the part for the harness that you run in.

### Claude Code, and the Code tab of the Claude desktop app

```bash
claude plugin marketplace add <repository>
claude plugin install lost-media-toolkit@lost-media-toolkit
```

`claude plugin list --json` gives `installPath`.
The skill folder is `<installPath>/skills/lost-media-search`.

### Codex CLI

```bash
codex plugin marketplace add <repository>
codex plugin add lost-media-toolkit@lost-media-toolkit
```

The second command gives the plugin root.
The skill folder is `<plugin root>/skills/lost-media-search`.

By default, Codex stops the network, and it lets a command write only in the current folder and in temporary folders.
In a folder without version control, it can start as read-only.
The toolkit needs more, so propose these lines for `~/.codex/config.toml` to the user, with the full path of the home folder:

```toml
sandbox_mode = "workspace-write"

[sandbox_workspace_write]
network_access = true
writable_roots = ["<home>/.cache/uv", "<home>/.local/share/uv", "<home>/.local/state/lost-media-toolkit"]
```

- These lines let each command in each Codex session use the network, so the user decides.
  With no such lines, Codex asks the user for approval when a command needs the network.
- The three folders are the ones on Linux.
  On another system, `uv cache dir`, `uv tool dir`, `uv python dir` and the line `state folder` of `lmt doctor` give them.

### Another agent

An agent that reads Agent Skills needs only the skill folder.

1. Get the repository into a new temporary folder: `git clone --depth 1 https://github.com/<repository> <temporary folder>`.
2. Copy the folder `plugins/lost-media-toolkit/skills/lost-media-search` into the folder where your harness reads the skills of the user.
   The documentation of the harness gives this folder.
   Many harnesses read `~/.agents/skills/`, and then the result is `~/.agents/skills/lost-media-search/SKILL.md`.
3. Delete the temporary folder.

Copy the full folder, because the toolkit is in it.

## Step 2: check the toolkit

Run this command with the full path of the skill folder:

```bash
uvx --python 3.13 --from "<skill folder>/toolkit" lmt doctor
```

The first run takes a few minutes at most: it gets the packages, and it installs a local search service of about 150 MB.
The exit code is 0 when the set-up is correct.

| State | What you do |
| --- | --- |
| `ok` | Nothing |
| `fail` | Do the `remedy` of the line, then run the command again. |
| `refused`, `down` | Nothing is wrong with the set-up. Tell the user which service does not work from this computer now. |
| `skip` | An optional part is not set up. Tell the user what it adds. |

`Gemini key` with the state `skip` is correct for a user with no key.

## Step 3: the Gemini key

The key is optional.
It opens `lmt ask` and `lmt transcribe`, with which the agent can hear and watch a recording.
Each other command works with no key.

Tell the user these steps, and let the user do them:

1. Get a key at <https://aistudio.google.com/apikey>.
   It needs a Google account.

2. Put the key into the environment, with one of these ways:

   | Where | What |
   | --- | --- |
   | Claude Code on each system | Add `"env": {"GEMINI_API_KEY": "<key>"}` to `~/.claude/settings.json` |
   | Linux and macOS | Add the line `export GEMINI_API_KEY="<key>"` to `~/.bashrc` or `~/.zshrc` |
   | Windows | Open "Edit environment variables for your account" from the Start menu, and add `GEMINI_API_KEY` |

3. Close the harness and the terminal, and start them again.

The agent does not write the key into a file, and it does not print the key.
If Codex does not see the key, look for `ignore_default_excludes = false` in `~/.codex/config.toml`: this line removes each variable with `KEY` in its name.

## Step 4: optional settings

Do this step only when the user needs one of these.

**The address for Wikipedia and other services.**
Set `LMT_CONTACT` to an e-mail address or a web page of the user.
It turns on three more search engines, and each plain search then sends the address to Wikipedia, Wikidata, Keenable, Mwmbl and Reader Funded.

**A proxy.**
In a network that needs a proxy, set `HTTPS_PROXY` and `HTTP_PROXY` to an address that starts with `http://` or `https://`.
A SOCKS proxy is not supported.
A password in the address is a secret, so the user sets it.

**The certificate of a company.**
Some networks decrypt each connection with their own certificate.
Set `SSL_CERT_FILE` to a PEM file that holds the certificate of the proxy and also the public certificates, because the file replaces the default list.
`ia` reads `REQUESTS_CA_BUNDLE` in its place.
`yt-dlp` reads `SSL_CERT_FILE` only with the line `--compat-options no-certifi` in its configuration file.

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
     The output of `yt-dlp -J` and `yt-dlp -j` can show the cookies, so the agent does not run these commands.
   - When the message comes back, export the cookies again.
     Remove the line when you do not need it.

## Step 5: finish

1. Tell the user what `lmt doctor` found: the parts that work, the services that do not work from this computer now, and the optional parts.
2. Tell the user to start a new session, because the skill loads at the start of a session.
   In an open session of Claude Code, `/reload-plugins` also loads it.
3. The user then starts with a sentence such as "Use the skill lost-media-search to find a cartoon that I saw in 1994".
