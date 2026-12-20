# 2026-12-20: clean start and development harness

A design discussion between the maintainer and an agent.
The maintainer's messages are word for word, in text blocks.
The agent's questions are shorter than as asked.
[PRD 0001](../0001-clean-start-and-development-harness.md) holds the decisions that are in force.
It replaced some of the answers below later on the same day.

## The request

```text
First lets clone https://github.com/lawriec/lost-media-search-plugin and set up mattpocock skills here.
```

```text
hang on because I have a lot more opinions i wnat to give as part of this set up, which may affect the answers to the dev workflow in terms of docs/
```

```text
I wrote the lost media search plugin a while ago when the landscape and models of AI were a bit different. I have a bit of a clearer picture of what I want this to be.

First of all, i think this should be a plugin that installs tools where necessary, but as we have seen agents get better and better at writing their own code, MCPs are less useful. This plugin is something you can install, in claude deskptop (with code execution activated, like cowork) or claude code (and other coding / chat assistant products preferable as well). It allows a user to help search for a piece of lost media, identify uknown media and all the other flavours of lost media search. It doesn't need to be particularly opinionated on how to store and retrieve information (e.g. the knowledge graph can go). There might be a few loose opinions on how to structure a filesystem to work over many sessions and know where you are, but we are not re-inventing the wheel on how and when to structure a filesystem or use subagents. These are concepts that change and adapt over time and are best left without strong opinions as harnesses and models evolve and then we end up fighting against new and imroved techniques. Furthermore, this repo shoud be agnostic to patterns in the sense that we should allow new models and harnesses to come in without having to fight the code base every time. I'm happy to keep some opinions very light if we see evidence (e.g. have a planning phase where you orchestrate the search tasks with the user, during planning phases use a subagent for XYZ, structure the repo with the follwoing top level directories for re-useability.) Light touch opinions which aren't likey to break as the work of AI progresses.

In terms of tools / capabilities themselves, scripts within skills can be reserved for highly re-useable pieces of code, which prevent an agent from re-invinting the wheel every time and also can bake in some edge cases / tricky bits which an agent can fall over with when writing the code ad-hoc. Furthermore, MCPs / docker images would be an even rarer use case. For example, SearXNG requires a docker install to have a locla server running on your machine, which i don't believe can be handled by a cli tool. Again MCPs im not sure where they fit in this ecosystem anymore, as long as an agent has the ability to write and execute its own code. I suppose its to expose a clean and useable interface for a certain capability, where a CLI doesn't already exists, and it needs a bit more than a set of scripts in a skill... here we could also just consider writing a CLI however. For example a nice pattern I have landed on in other projects where I have APIs, is writing a rich and robust API for a tool and also writing a cli around it for static typing. That's probably overkill here since we are not in general building the thing we are giving the agent access to, e.g. we are not building SearXNG.

In the original work i seperated out MCPs that i built from the plugin itself. I think that goes. This is one repo which maintains the skills and the tools. Easier to track, maintain and install. So all the seperate references to MCPs goes.

Even though this is a large restructure, i think we can re-use this repo.

Tools / capabilities which require a user to have a subscription key / do setup with cookies files should be kept to a minimum to avoid  friction and the plugin stop working / becomign stale.

Review of current tools:
    - SearXNG - This was included for a few reasons: 1. typical search engines were blocking agents 2. the search engines which weren't didn't have some of the more advanced capabilities that could be really powerful for lost media searches, e.g. time windows, meta search engines whcih can get results from niche region-based ones like japanese and russion etc. - I susspect now that this has moved on a bit, and i would be interested to see if there are agentic friendly search engines which can do all this and for free... or can we have a few in rotation that an agent can use. Also, we went down a bit a of a complexity rabbit-hole with SearXNG, if we decide to keep it, does it need to be an MCP with docker, can it be something much simpler, does it need all this openVPN configuration (helped with geo-blocking) etc.
    - Tavily - same as above - can our search solution be simpler, subscription free nad low friction?
    - Geimini - This one is interesting. Anthropci models don't have a way to natively parse audio and video. For lost media search, this becomes quite important. Video without audio is working very nicely with the video reader tool. I believe anthropci models still have this issue... one way to hande this could be to just install and run a small audio model like openwhisper... i think that only does transcription though. If there's a small audio model we can ask questions to like, does this contain "XYZ" then that mght work, agent just installs and probes that, could also work with video, but i suspect such a model would be too large to run on most local machines, whereas i know openwhisper can be run like that. I'm wondering, if a good audio solution is found, then using that in conjunction with the video reader tool might jsut work for video and audio. The newest generation of openai models natively support audio and video, which on the surface is great, but we are developing around the anthropci models... and natively parsing video is likely to use tokens really quickly, so i think we need a seperate solution regardless.
    - YTDL - good tool. Its annoying that we need to supply cookies file... but works. Can we check if that cookies file is atually needed. Also, we dont really need an MCP here do we. Just install the cli?
    - Internet archive - again is this just a cli... why do we need it... can we access the archive direcly or just via their cli.
    - Video reader - good tool, if we extend it, it might be called something else. Again, open question aroudn whether it needs to be an MCP, or we just have in the skill to install CLI and instructions in the skill around using the tool.
    - Common crawl - This feels like one where we might genuinely need some MCP / cli, since it can be quite tricky to actually download and parse the data it returns, agent can often trip over. We can test this again an decide. Previously it was also quite unreliable due to high demand, but i think it is better nwo.
    - Google review image search - again, requires key but solves a problem that searxng cant do image search and can be very useful for lost media search - same question, is their a simple agent friendly solution with low friction that we can either point a skill at or build a simpple tool around.
    - I also had some REDDIT env variables set up. Im not sure those are needed, in general it might be if you are really using a lot.
    - If there's anything about a knowledge graph in there, that can essentially go.

In general im trying to avoid using MCPs / tools from other people unless they are large well-maintained projects, otherwise i'll jsut write the wrapper myself.

In terms of ENV vars, if we find we still need some env vars like API tokens or cookies, then thats fine... its a decent pattern where you set the env var and the cli or MCP just points at that, and i think plugins let you define reuqired / optional env vars as part of the install as well? which could be nice.

I also reference things like the superpowers skill. This is bad. We shouldn't need another skill to be installed. Better pattern is for us to take inspiration from those patterns, for what works well and what doesn't and make them useful in our own skill. In general i have moved away from suerpowers, towards mattpocock and grill-me. I think that pattern works well in software development and will be useful here as well. It front loads the understanding and alignment between the human and hte agent in terms of what the agent is going to do then the agent goes away and does a large portion of work autonomously. I think that will work well... not as heavy as grill me, but a series of questions until shared understading, some sort of spec document, then work.

Another big part of the plugin i don't like right now is the skill structure. When it was made, skills were a bit new and models weren't as powerful. There was specific advice around writing skills, such as not going more that two levels deep. I don't know if that advice holds up anymore. If its more conventional now, i can imagine a better way to cut up the skill of lost media searchng, e.g. having some top level sub-folders breaking into different dimensions, such as media-types, search-strategies, search-engines. There is always the chance that by making that too rigid, you then don't make it flexible to adapt over time, so open to feebdack here. The skill was also written with older models which weren't as good at writing as newer models are now, in terms of clear and communicative language. I think in terms fo the skill re-write itself, we will take the current skill, plus some key sources for lost media and go a ground up re-write. We will try and keep the key and useful bits of information from the current skill, but hte structure and language / communication style can be rewritten. I think the esiting repo has some useful sources for places to look to inform the skill. We can also look at the style / skill writing guides from poeple like Anthropci / Mattpococok openai, keeping in mind provenace nad receny to help inform hwo we should write it. In order to keep language style similar as models change, we should write the skills, and all prose in ASD-STE100.

A key part of lost media is knowing when to and when not to contact people of interest... some of that is already referenced in the skill. A search for lost media can only go so far in terms of looking on the internet. Sometimes to truly make a breakthough, you have to reach out to someone. A user may have their email / other communication services connected to the agent. This can be extremely useful in progressing a search and it can be helpful in terms of the friction of reaching out by letting an agent reach out. However, we should be very careful here. Burning a lead is risky, and AI text can come across as rude and impersonal. We should take care with asking the use to review drafts and not automatically firing off loads of email to people / spamming message boards etc. But keeping the agent in the loop on that ocmmunication can be useful, so the user doesnt have to leave the convo, write the email, copy the email back, thats high friction, so there is some balance to be struck here.

Off the top of my head, places with searches and useful techniques:
    - Lost media handbook by ziggy cashmere
    - Lost media wiki
    - Reddit lost media forums

In a similar vein, I tried to be too clever with the "self-improvement" loop. e.g. i set up a once a week task which went and looked through the forums and the internet for examples of people finding lost media, to find examples of missed techniques that we can add. First of all, any sort of temporal loop is doomed to fail as I won't have time to review. It also is susceptible to the agent trap of always wanting to recommend something improve, which may not always be the case. I think we can have a pattern or something that i cna point at that when i feel like it that looks for proposed improvements and we can work through them, so it stores recommendations on places to look, lost media sources, forums, etc. for techniques and can suggest improvements, which we can then develop. This would be something in the repo but outside of the plugin itself.

I also just got my claude code to try and access the lost media forums. This used to be blocked but seems very possible now. So the script to parse and download posts can just go i think if you confirm.

I think the ourstanding open PRs are just noise and can go.

## Development Pattern

What would be execellent is if i can have the repo cloned and open my claude code thre, such that it auto sets up the plugin, wich means I can use and develop for it at the same time. Or is that a bad pattern? because once you have loaded it like that, your edits dont come through until you reload your claude session, is it better to develop from outside?

Im trying to work out a lifecycle where a develepor can contribute and modify bits easily, but a user doesn't have to see or be exposed to the bits like the "imrovement cycle" where a developor would go and ask for some suggestions for improvement.

Also, in terms of complexity. I like the pattern where we keep the implemetation simple until there is evidence to make it more complex. For example, a skill with works is fine unless we see agent make mistakes or we know there is chaining of API calls / tools that we can say a script would be better for. Script in skill fine for utility helpers, if we have evidence that a more fleshed out API ecossystem or SDK or MCP isneeded then we can add it. We don't need to wait for there to be an issue to make the change, ofetn we can tell what hte best style will be during developent

### Harness engineering



Lets enforce some development patterns now to keep maintainance and sprawl under control.

I have attached some generic practices I like from other repos, some will be relevant some won't

file:///home/chris/Downloads/hardening.txt
file:///home/chris/Downloads/new-repo-harness.md

Since there is no deployments we will just use a simple main branch with feature branhches. You can question me on all the other things as we go.

Code review efore finishing a branch I think is important but should be done by the agent which has just done the coding, not in some harness, too much friction, we just have to trust that the agent has remembered to do it... i wonder a git hook on push which just injects a message reminder, or on merge or whatever the right hook is
```

## Facts gathered before round 1

- The plugin source was the repo root, so an install copied all files, including `TODO.md`, `docker/`, `.github/` and the developer instructions.
- A plugin that a local marketplace lists by a relative path loads in place.
  `/reload-plugins` applies an edit with no restart.
  `--plugin-dir` loads a folder for one session.
- The Lost Media Wiki forum gave its board list to the Claude Code fetch tool (HTTP 200).
  A plain HTTP request from a script got a JavaScript challenge.
  The wiki gave HTTP 403 to the two methods.
- Open pull requests #44, #45 and #46 held technique text for the old skill, for example Filmot channel pages, show reels and archived YouTube search pages.
- `main` had no protection, and the `Lint` workflow failed on `main`.
  Eight stale `claude/*` branches had one commit each that was not on `main`.
- The ten Python scripts were single-file `uv run` scripts with no tests.
- Latest stable versions on this date: Python 3.15.3, uv 0.14.0, ruff 0.17.8, ty 1.5.0, prek 0.6.1, pytest 9.2.0.
- Claude Code reads `AGENTS.md` when there is no `CLAUDE.md` (from version 2.1.277).
- A `version` in the plugin manifest keeps each user on the cached copy until the version changes.
- No maintained Vale style for ASD-STE100 was found.

## Rounds

| # | Question (short) | Answer |
| --- | --- | --- |
| 1 | Is this session only the harness, with the product work later? | `yes, but then tee us up for the next bit at the end` |
| 2 | Move the plugin to `plugins/lost-media-search/`, harness at the root? | `yes` |
| 3 | Load the plugin in the repo, and in a clean room with `--plugin-dir`? | `sure` |
| 4 | Docs in `docs/living/`, `docs/history/`, `docs/agents/`, `GLOSSARY.md`? | `yes` |
| 5 | Specs and tickets as GitHub issues, no plan files? | `yes` |
| 6 | prek as the hook runner? | `yes` |
| 7 | No direct push to `main`, CI required, squash only, no required reviewer? | `yes` |
| 8 | Close #44, #45, #46 and delete the stale branches? | `yes` |
| 9 | One root instruction file for developers? | `yes, claude follows AGENTS.md too? should we use AGENTS.md instead of claude.md?` |

With round 1 the maintainer also wrote:

```text
We should use the latest versions of ruff py ty etc, linting for all files where there's a decent linter and turn on as much off ruff as possible, removing things when they create issues / conflicts.
```

```text
and latest stable version of python too
```

```text
where possible, tooling is prefferred to be captured by teh pyproject.toml and a make like install with one command, rather than lots of individual commands
```

```text
i think there was some nice modern make like cli people use, built in go or zig or one of the modern languages
```

| # | Question (short) | Answer |
| --- | --- | --- |
| 10 | `AGENTS.md` only, no `CLAUDE.md`? | `yes` |
| 11 | Tools in `pyproject.toml`, Task as the one command, a linter for each file type, ruff with all rules? | `yes` |
| 12 | A Vale style for the mechanical STE rules? | `no, no hard check needed` |
| 13 | Test levels, coverage, no import-layer check yet? | `may as well do import later check so its there when we add more things, everything eslse fine` |
| 14 | Limits, branch names, Conventional Commits, a written rule not to weaken a gate? | `yes but agent rule not to weaken to poor... should be a check enforced by the runner so agent cant get around it? i.e. no direct merge and check on a PR?` and `are we going to use CHANGELOG too? And cant we check conventional commits earlier or is pr hte right place?` |
| 15 | One CI workflow, delete `lint.yml` and `claude.yml`? | `yes` |
| 16 | A pre-push review reminder and a Review section that CI checks? | `yes` |
| 17 | No version in the manifest? | `not sure what this means but as long as there is changelog and versioning in the repo` |
| 18 | Delete `TODO.md` and `docker/`? | `yes` |
| 19 | No scheduled upgrade job? | `yes so task upgrade can be for versions and getting us to latest stable release` |
| 20 | Start the product work with a decision map in a new session? | `ok` |
| 21 | Update uv on this machine? | `yes` |

With round 2 the maintainer also wrote:

```text
for CLIs in python it like click

we might need to make this session product based as well otherwise we are going to port loads of stuff which goes? like the docker searXNG stuff...
```

| # | Question (short) | Answer |
| --- | --- | --- |
| 22 | Port nothing: tag `v1.2.1`, start the plugin folder empty? | `yes` |
| 23 | A gate guard that holds a gate change for the maintainer's approval? | `i dont understand the main guard thing?`, then `lets leave it alone and trust the agent for now... see how it goes, make a note in the repo as a potential harnedning if we see evidence` |
| 24 | commitizen for versions and `CHANGELOG.md`, release through a pull request? | `yes` |
| 25 | A `harness/` package with click for the checks that no linter has? | `fine` |

Later the maintainer wrote:

```text
in the repo itself, dont refer to mattpococock for example, say use test driven development, dont say, use mattpococok test driven delopment, i want the repo to be friendly for a developer who doesnt have that skill... i see you loaded it here which is fine since i have installed. in-line with me not wanting to have references / dependencies on other skills in the plugin... take inspiration but adapt direcyly for our own skill
```

## Source material for the product work

- The old plugin at tag `v1.2.1`: `SKILL.md`, 17 reference files, 10 scripts, `.mcp.json`, `TODO.md` and `docker/`.
  Open it with `uv run task legacy`.
- Closed pull requests #44, #45 and #46: technique text that did not merge.
- The maintainer's sources: The Lost Media and Research Handbook by Ziggy Cashmere, the Lost Media Wiki and its forum, and the Reddit lost media communities.

## Open product questions

The maintainer's message above gives the direction.
These questions stay open for the product work:

- **Search:** a free, low-friction search for agents, with time windows and regional engines.
  Is SearXNG still necessary, and in a simpler form?
  What replaces Tavily?
- **Audio and video:** a local model for audio questions, Whisper for transcription, and the video reader.
  Is Gemini still necessary?
- **yt-dlp:** is a cookie file still necessary?
  A CLI install in place of an MCP server.
- **Internet Archive:** the `ia` CLI or direct HTTP in place of an MCP server.
- **Common Crawl:** a script or a CLI, after a new reliability test.
- **Reverse image search:** a low-friction option in place of Google Cloud Vision.
- **Reddit:** are credentials necessary?
- **Forum scrapers:** delete them, because the fetch tool reads the forum.
  Script requests get a JavaScript challenge.
- **Skill structure:** one skill or several, and the folder shape (media types, search strategies, search engines).
- **Intake:** questions until a shared understanding, then a short search plan, then autonomous work.
- **Contact:** when to contact a person, drafts that the user reviews, and no automatic messages.
- **Improvement review:** an on-demand step for developers, outside the plugin, that keeps a list of sources and suggests changes.
- **Other harnesses:** Claude Desktop with code execution, Cowork and other agents.
