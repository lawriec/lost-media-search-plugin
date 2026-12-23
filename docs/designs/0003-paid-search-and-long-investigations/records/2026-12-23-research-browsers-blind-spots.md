# 2026-12-23: research on browsers and blind spots

A research report for PRD 0003, from an agent that the design session started.
The text is word for word, apart from the format.
[PRD 0003](../prd.md) holds the decisions that are in force.

## Research: browsers with the sign-in of the user, and the blind spots of the agent

Date of all checks: 2026-12-23.
Each fact has its address.
"Reports" means posts of users, which nobody confirmed.
"Not found" means that no page that I read gives the fact.

### 0. The short answer

1. **The browser of the harness often has the sign-ins of the user already.**
   Claude in Chrome uses the real Chrome of the user.
   The built-in browser of the Claude desktop app and of the ChatGPT desktop app keeps each sign-in.
   The Playwright MCP server keeps its profile by default.
   So the present rule "use the browser of the harness" in `SKILL.md` can already make the agent act with the account of the user.
   The skill does not tell this to the agent or to the user.
2. **A signed-in Claude in Chrome does not open Reddit.**
   Many users report a block by the product since 2026-09-18.
   One new report (2026-12-21) says the same for YouTube, Instagram and TikTok.
   So the main route that issue 142 has in mind can be closed for the sites that matter.
3. **All six sites forbid automated access in their terms**, also with the account of the user.
   LinkedIn names "AI agents" and browser extensions.
   It permits only tools that connect through its own authorization, such as "LinkedIn Hiring Pro for Claude".
4. **"Use a second account" is not a clean answer.**
   LinkedIn and Facebook permit only one account for each person.
5. **Some routes need no account and are not in the skill**: the oEmbed address of X and of Reddit for one known post, the search of Bluesky, the tag pages of Mastodon, and archived pages of TikTok and of Facebook groups.
6. **Arctic Shift is still down**, and its owner cannot repair it soon.
   Its monthly data to 2026-11 is available as a torrent.

### 1. The browsers that an agent can control

#### 1.1 Browsers of the harnesses

| Browser | Whose sign-ins | Visible | Question for each site | What the documentation says about signed-in use |
| --- | --- | --- | --- | --- |
| Claude Code with Claude in Chrome | The real browser of the user, with all sign-ins | Visible | Yes, a permission for each site. In auto mode the extension can skip its own check. | "shares your browser's login state, so it can access any site you're already signed into". "When Claude encounters a login page or CAPTCHA, it pauses and asks you to handle it manually." Needs a paid Anthropic plan; not in WSL. [A1] |
| Built-in browser of the Claude desktop app (Code tab, chat, Cowork) | A separate profile. The user can sign in there, and can import cookies from another browser. Sign-ins stay. | Visible, in a side panel | Yes in Manual. In Auto, safety checks run in place of the question. | "Use it for ... sites that don't need your identity. When you want Claude to act as you in your logged-in sessions, use the Claude in Chrome extension instead" [A2]. "Anything you sign in to inside the built-in browser is available to Claude in future Cowork sessions on that computer." [A3] |
| Cloud browser of Claude (beta; Pro, Max, Ultra) | Its own session on servers of Anthropic. A secure form can sign in. | In a panel | Not found | "Claude stays signed in to that site in that chat or task, and can act as you." [A4] |
| Codex CLI | No browser | - | - | "Browser isn't available in Codex CLI or the Codex IDE extension." [A5] The user can add an MCP server. |
| ChatGPT desktop app, built-in browser | A separate profile. The user can sign in there. | Visible | Yes, for each new site by default | "It doesn't automatically share your existing tabs or browser session. You can sign in directly when a task requires an account." [A5] |
| ChatGPT desktop app with the browser extension (Chrome, Edge, Brave, Opera, Vivaldi) | The real browser of the user | Visible | Yes: once, this site, all sites, or decline | "ChatGPT can read or act on sites where you're already signed in, such as LinkedIn, Salesforce, Gmail, or internal tools." [A6] |
| ChatGPT on the web, cloud browser | Its own session in the cloud. Sign-in on Plus, Pro and Business. | In a panel | Yes by default; also "Auto approve" and "Always allow" | "Your session will remain active for future tasks". "Some websites block access." It gives "Research competitors on social media" as an example. [A5] |
| ChatGPT Atlas | - | - | - | It is gone. OpenAI set its end for 2026-08-09, and its functions moved to ChatGPT. [A7] [A8] |

Claude chat and Cowork use the built-in browser (the desktop app must be open) or Claude in Chrome. [A3]

**A conflict with our rule on captchas.**
The Claude browsers can show the button "Let Claude try" for a captcha (one check, one site, at most three minutes).
[A3] [A4] OpenAI does not tell of such a function in the pages that I read.
Our skill forbids it, so the skill must say: "Do not ask to try a captcha.
Ask the user to go to the page."

**Blocks by the product itself.**

- The help page names only adult sites and known piracy sites as blocked. [A9]
- Reddit: "This site is not allowed due to safety restrictions" since 2026-09-18, on `www`, `old` and `redd.it`.
  The issue is open, and the newest report is from 2026-12-21.
  A user says that the support called it "a known bug, not an intentional restriction", with no date for a repair.
  Another user thinks of the lawsuit between Reddit and Anthropic.
  I found no public statement of Anthropic.
  [A10] [A11]
- The same support answer includes the built-in browser pane. [A10]
- YouTube, Instagram and TikTok: one report with no details, 2026-12-21. [A12] An older report on Instagram is from 2026-06. [A13]
- Amazon: blocked since 2026-12-05, with many reports. [A14]
- On 2026-11-12 one user wrote that LinkedIn, YouTube, X, Bluesky and Mastodon worked, and only Reddit did not. [A11]
- A user reports that Codex with Chrome read public Reddit threads that Claude in Chrome refused. [A10]
- The ChatGPT extension also has reports of a saved block for Instagram that the user did not set. [A15]

So the state of each site changes from month to month.
The skill must not promise a browser route for a named site.

#### 1.2 Tools that a user can add

| Tool | Mode | Whose sign-ins | Visible | Question to the user |
| --- | --- | --- | --- | --- |
| Playwright MCP server (Microsoft, 41,000 stars) [B1] | Default: a persistent profile, one for each workspace | A new profile, but a sign-in in it stays: "All the logged-in information will be stored in the persistent profile" | **Visible by default** ("headed by default"); `--headless` changes it. The Docker image is headless only. | No question for a site from the server; the harness asks for the tool |
| | `--isolated` | None; `--storage-state` can load one | Same | Same |
| | `--extension` | The real Chrome or Edge of the user: "interact with websites where you're already logged in" [B2] | Visible; `--background` keeps it behind | The user approves each connection and selects the tabs. A token removes the question. |
| | `--cdp-endpoint` | The browser that it attaches to | That browser | No |
| Chrome DevTools MCP server (Google, 64,000 stars) [B3] | Default: its own persistent profile | New, but a sign-in stays | Visible; `--headless` is an option | No question for a site |
| | `--autoConnect` (Chrome 144 or later) | The running Chrome of the user; it "has access to all open windows for the selected profile" | Visible | Chrome shows a dialog |
| | `--browser-url` (debug port) | Not the default profile: Chrome 136 and later refuse the debug port on it, because thieves used it to steal cookies [B4] | Visible | No. Each program on the computer can use the open port. |
| browser-use (124,000 stars) [B5] | - | - | - | It describes itself as "Stealth browser infrastructure" that gets "through bot walls". That is against our rule. Do not name it. |

Two facts from the documentation help the design:

- The DevTools server tells that "Some accounts may prevent sign-in when the browser is controlled via WebDriver". [B3]
- Both large projects refuse to help against detection.
  Playwright: "Circumventing bot protection is out of scope for this project". [B6] DevTools: "we have made the decision not to support stealth mode or anti-bot circumvention features at this time". [B7]

### 2. Detection

#### 2.1 Is the maintainer correct about headless Playwright?

**Partly.**
A headless browser gets a block more often, but not on most sites.

- The University of Bamberg measured 10,000 top sites in 2026-02 and 2026-03 with Playwright and no disguise.
  Sites that blocked: Chromium headless 15.2 %, Chromium visible 7.2 %, Firefox headless 6.8 %, Firefox visible 6.8 %. [C1] Limits: home pages only, a computer centre in Europe, no sign-in, and only blocks with an HTTP error.
- A user of Playwright MCP reports one address of Glassdoor: HTTP 200 for a visible browser and 403 for a headless one (2026-12). [C2]
- A user reports captchas "every time" in headless mode, also from Google. [B6]
- Playwright MCP is visible by default, so "Playwright" does not mean "headless".

For the six social sites the question is mostly a different one.
With a new profile, the log-in wall comes first, headless or visible.
**I found no controlled measurement of headless against visible for Instagram, TikTok, LinkedIn, Facebook, X or Reddit.**

#### 2.2 Real profile, CDP and extension

- A study of seven agents (2026-05), with Claude in Chrome, found that each one is easy to tell from a person by typing, scrolling and mouse movement.
  Claude fills a field in one step, and the pointer jumps.
  The bot protection of Cloudflare fully blocked only one of the seven (Manus). [C3] So a real profile gets past most walls now, but a site that wants to find an agent can do it.
- The same study says little about CDP against an extension as a signal.
  **Not found**: a neutral test that compares them on social sites.
- LinkedIn examines the browser of its visitors for about 6,000 known Chrome extensions, and does not dispute that.
  I read this only in the result of a web search, because the news pages refused my request. [C4] **Not found**: if the list holds the extensions of Anthropic, OpenAI or Microsoft.

#### 2.3 Evidence for each site

Most evidence is from download tools (`gallery-dl`, `instaloader`) that use the cookies of an account.
These send many requests, so they are a worse case than an agent that reads ten pages.
I found no report of a ban of an account because of Claude in Chrome, ChatGPT or Playwright MCP.
That is absence of evidence, and not evidence of safety.

| Site | With no sign-in (my plain request today) | With an account and a program | What happens to the account | Strength |
| --- | --- | --- | --- | --- |
| Instagram | 200, but only the name of the profile in the text | Warnings "We suspect automated behavior", also with 50 s to 100 s between requests [C5]. One user cannot go 24 h with one check in the morning and one in the evening [C6]. | Warning, forced log-out, lock of some days, suspension. One permanent ban after one download of the user's own 150 posts [C7]. | Strong for tools; none for agents |
| TikTok | 200, an empty page that needs scripts | The largest Python tool answers "They are detecting you're a bot, try ... headless=False" (2025-06) [C8]. | Not found | Weak |
| LinkedIn | A public company page has text | The largest LinkedIn MCP server (4,600 stars) says that accounts "can be restricted or banned". Its author saw one prompt on the site, and advises less than 100 requests a day [C9] [C10]. | LinkedIn: "restricted functionality or account restriction" [D3] | Medium |
| Facebook | Goes to the log-in page | A warning after 6 profiles with 200 pictures each in 2 days [C11] | Warning; more not found | Weak: one report |
| X | A page that asks for JavaScript | Since 2026-12 many users report suspended accounts, also with 14 s to 34 s between requests [C12]. Others report a temporary lock (code 326) [C13]. | Temporary lock, then suspension | Strong for tools, and new |
| Reddit | A small page with no posts (the JSON address gave 403 on 2026-12-20) | One user found the account "permanently suspended" as "automated" (2026-09) and could restore it with the label "app" [C14]. Reddit asks accounts that look automated to prove a person, since 2026-03 [C15]. | Proof with a passkey, a face or an ID; restriction if it fails | Medium |

### 3. The terms

| Site | What the terms say | Address |
| --- | --- | --- |
| Reddit (2026-12-15) | "scraping the Services without Reddit's prior written consent is prohibited". The terms apply to access "by automated, agentic or any other means". | <https://redditinc.com/policies/user-agreement> |
| X (in force 2026-10-09; a new text starts 2027-01-17) | "crawling or scraping the Services in any form, for any purpose without our prior written consent is expressly prohibited". The help page: scripting the website "may result in the permanent suspension of your account". | <https://x.com/en/tos>, <https://help.x.com/en/rules-and-policies/x-automation> (the live page gave 403, so I read an archived copy from 2026), <https://docs.x.com/developer-guidelines> |
| LinkedIn (help page changed in 2026-12) | "we don't permit the use of unauthorized third party software, including 'crawlers', bots, browser plug-ins/extensions, or AI agents that copy data, modify the appearance of, or automate activity on LinkedIn's website". It permits "authorized agentic tools" that connect through its OAuth, with "LinkedIn Hiring Pro for Claude" as the example. | <https://www.linkedin.com/help/linkedin/answer/a1341387>, <https://www.linkedin.com/legal/user-agreement> |
| Facebook (2026-03-04) | "You may not access or collect data from our Products using automated means (without our prior permission)", "regardless of whether such automated access or collection is undertaken while logged in to a Facebook account". | <https://www.facebook.com/legal/terms> |
| Instagram (effective 2025-01-01 in the archived copy) | No "accessing or collecting information in an automated way without our express permission, regardless of whether such automated access or collection is undertaken while logged-in". | <https://help.instagram.com/581066165581870> (the live page gave no text to a script, so I read an archived copy from 2026) |
| TikTok, US (2026-07-15) | No one may "scrape, crawl, export or otherwise extract any data or content in any form, for any purpose, from the Platform using any automated system or software", except with approval in writing. | <https://www.tiktok.com/legal/page/us/terms-of-service/en> |
| Discord (2026-12-15) | No "scraping our services without our written consent". A program on a normal account "is forbidden, and can result in an account termination". | <https://discord.com/terms>, <https://support.discord.com/hc/en-us/articles/115002192352> (archived copy) |

**The rule on the number of accounts.**

- LinkedIn: "you will only have one LinkedIn account, which must be in your real name". [D1]
- Facebook: "Only create one account (your own)" and use the name of everyday life. [D2]
- Thus advice to make a second account there is advice to break the terms.

**The law.**
On 2026-08-04 the Ninth Circuit (US) removed an order against the Comet agent of Perplexity.
It said that the user, and not Perplexity, accesses Amazon.
Amazon asked for a new hearing, and the case continues. [D4] For us this means that the responsibility is with the user.
It does not make the terms of a site invalid, and it is not legal advice.

Anthropic also puts this on the user: "You're responsible for following each site's terms, including any limits on automated access." [A3]

### 4. Official APIs for one person

| API | Can one person get it | Cost and limits | Search of old posts | Fit for `lmt` |
| --- | --- | --- | --- | --- |
| Reddit Data API | **No.** New requests stopped on 2026-10-31. Apps with no registration lose access from 2027-01-12. All public access ends in 2027-03. RSS ended on 2026-11-13. [E1] The policy asks for approval before any access. [E2] | - | - | No |
| X API | Yes, with a payment card. No subscription. | $0.005 for each post that is read, so 100 results cost about $0.50. A spending limit is possible. The page also gives $20 of free credit after the first purchase. [E3] Full search: 1 request each second, at most 500 results. [E4] A special price for the full archive: not found. | **Yes, back to 2006**, for pay-per-use customers. [E5] | **Best paid key.** Good for an exact query of a user who accepts the cost. |
| YouTube Data API | Yes, a free Google project | 100 `search.list` calls and 10,000 units for the rest each day. [E6] | Yes, live public videos only | Realistic, but small gain: `yt-dlp` works with no key |
| TikTok Research API | No. Only universities in the US, EEA, UK, Canada or Switzerland, and not-for-profit research bodies in the EU. [E7] | - | Yes, for them | No |
| Instagram API (hashtag search) | Needs a business or creator account and a review by Meta. 30 different hashtags in 7 days. [E8] | Free | Hashtags only | No |
| Threads API (keyword search) | Until Meta approves the app, it searches only your own posts. 2,200 queries in 24 h. [E9] | Free | Yes after approval | No |
| Facebook groups | The Groups API ended on 2024-04-22. [E10] | - | - | No |
| Meta Content Library | Only people of an academic or not-for-profit research institution. [E11] | - | Yes, for them | No |
| LinkedIn | Everybody gets only the sign-in data of the own account; most other permissions need approval. [E12] | - | None | No |
| Bluesky | **No key.** `api.bsky.app` answered my search with 200, and a search with `until=2024-01-01` gave posts of 2023. The documentation prefers `public.api.bsky.app`, but that host refused the same search (403). [E13] | Not found; some reports say that a second page of results needs an account | Yes | **Now, with no key** |
| Mastodon | Tag pages with no key: `mastodon.social/api/v1/timelines/tag/lostmedia` gave 200. A search of the text needs a token of the user. [E14] | Not checked | Tags, on the servers that this server knows | **Now for tags, with no key** |
| Tumblr | Yes, a free key with an account. 1,000 calls an hour, 5,000 a day. [E15] | Free | By tag, with a `before` date | **Best free key** for a site that refuses a script. Not tested. |
| Discord | A bot can search the messages of a server, but only a server that admits the bot, and with a special permission. [E16] | Free | Yes, in that server | No: the owner of each server must add it |
| Telegram | `t.me/s/<channel>` works with no key, also with `q=` (200 today). A search of all public channels exists for user accounts; after a free number of searches it costs "stars". [E17] | - | In one channel, yes | Now for a known channel; no for the global search |
| VK | `newsfeed.search` needs a user token or a service token. [E18] Making an app needs a VK account; if a person outside Russia can get one now: not found. | Not found | Some; the limit in time: not found | Later, only with a Russian case |

**Realistic optional keys:** X (paid, for each post) and Tumblr (free).
Wait for a real case before we add one.

**oEmbed: a small free route that the skill does not have.**
These official addresses give a preview of one known post, with no key.
All four answered 200 today with the User-Agent `lost-media-toolkit`.

- X: `https://publish.x.com/oembed?url=<address of the post>` gives **the full text of this short post, the author and the date**.
  A long post can be cut (not tested).
- Reddit: `https://www.reddit.com/oembed?url=<address of the thread>` gives the title, the author and the subreddit.
  It gives no text and no comments.
- Bluesky: `https://embed.bsky.app/oembed?url=<address>` gives the text.
- TikTok: `https://www.tiktok.com/oembed?url=<address>` gave no title and no author, so it is of little use.

They do not search.
They help when a web search or an old link gives the address of a post.

### 5. Archives of Reddit

- **Arctic Shift.**
  One request today gave HTTP 500, "Technical difficulties".
  The new data stopped on 2026-12-17: "Reddit started blocking something".
  On 2026-12-21 the owner wrote that something broke, that he travels, and that it "probably will" return, "but I don't know when". [F1] Since 2026-12-08 it gets no new adult posts. [F2] The skill text on this is correct.
- **After 2027-03** the source of its new data can end.
  The owner: "I can't say anything for certain." [F2]
- **PullPush.**
  No answer in 40 s today.
  The earlier research had the same result, so do not add it.
- **Monthly data.**
  The owner of Arctic Shift published the data of 2026-11 on 2026-12-18. [F3] A month holds all of Reddit, so it is large, and it is not divided by subreddit.
- **Data by subreddit.**
  "Subreddit comments/submissions to 2025-12 (top 40k subreddits)", 79,955 files, about 3.97 TB. [F4] The user can select the two files of one subreddit.
  This is the best route now for a deep search in r/lostmedia or r/tipofmytongue up to 2025-12.
  The skill has it already.
- **Web archives.**
  The Wayback Machine lists captures of r/lostmedia threads from 2026-12, so it still gets new ones.
  A capture from 2025-03 had the full post and its comments in plain HTML.
- **The gap:** 2026 posts of one subreddit, with a text search.
  Only a web search and single captures reach them now.

**A new fact on the other sites.**
The Wayback Machine also has pages that a log-in wall hides now:

- a post page of a public Facebook group from 2026-08, with the text of the post in its data (I found no comments in it);
- a TikTok video page from 2026-11, with the caption, the account and the date in its data.
  If the video file is in the archive: not tested.
- The list for `instagram.com/lostmediawiki` was empty for 2025 and later.

A script can list them with the prefix `facebook.com/groups/<name>/` or `tiktok.com/@<name>/video/`.
I tested one page of each kind, so the coverage is not known.

### 6. Draft of the table for the user

Title: **What the agent cannot see**

A search that finds nothing in these places does not show that the media is not there.

| Place | What the agent can see now, and how | What it cannot see | What you can do |
| --- | --- | --- | --- |
| Reddit | Titles and links from a web search. Old threads in the Wayback Machine. The Reddit archive Arctic Shift, when it is up (down on 2026-12-23). Data of 40,000 subreddits up to 2025-12, as a large download. | Most threads of 2026, new comments, private subreddits, and chat | Search on Reddit with the words that the agent gives. Paste the thread with its comments. |
| Instagram | The name and the description of a public profile, and what a web search shows | Posts, reels, stories, comments and the search | Search the hashtags and the accounts in the app. Send the link and a screenshot. |
| TikTok | A video, when you or a web search give its address. Some archived video pages. | The search, comments, and private or deleted videos | Search in the app, also with the sound of a clip. Send the links. |
| Facebook groups and pages | What a web search shows, and some archived posts of public groups | Closed groups, comments and the search. Many local TV and nostalgia groups are only here. | Join the group, search it, and ask there. The agent writes the text for you. |
| X (Twitter) | The text of one post when the address is known. Archived posts of an account. | The search, replies, and private or suspended accounts | Do the exact searches that the agent gives (`from:`, `since:`, `until:`). |
| LinkedIn | Public company pages, and names from a web search | Profiles, the career of a person, and the search for people | Look up the names of the crew. Send the message yourself. |
| Discord | Lists of public servers | All messages in all servers | Join the server, use its search, and ask. |
| Telegram | The posts of a public channel when its name is known, with a search in it | Private channels and groups, and a search of all channels | Search in the app. Send the name of the channel. |
| WhatsApp, Signal and other private chats | Nothing | All | Ask the people that you know. |
| Tumblr | Single blogs in the archives, and what a web search shows | The live tag pages and the live blogs (a browser check) | Open the tag page and send the posts. |
| Bluesky and Mastodon | A search of Bluesky; the tag pages of Mastodon | Private posts, and small servers that the search does not reach | Usually nothing |
| Threads | The name of a profile | Posts and the search | Search in the app |
| VK, Weibo, WeChat, Naver Cafe, KakaoTalk, LINE | Some public pages, and what a web search shows | The search, closed groups, and pages that need a local telephone number | Ask a person who has an account. The agent writes the words in that language. |
| Private forums and private trackers | The name of the forum, and sometimes the titles of its boards | Threads and files for members | Make an account if the rules permit it, and search or ask. |
| Forums with a block for scripts | Copies in the web archives | New threads | Open the link and paste the text. |
| Paid newspaper archives (Newspapers.com, British Newspaper Archive, ProQuest) | The titles of clippings and some page numbers in a web search | The scans and the full search | Use the card of your library; many libraries give free access. Send the page. |
| Scientific papers and books with a limit | Catalogue data and the free parts | The full text | Ask a library for a scan or a loan. |
| Streaming catalogues | Lists of titles for each country (JustWatch) | The video, its extras and its end credits; titles that only one country can see | Play it and look at the credits. Tell the agent which country you are in. |
| Library and archive catalogues with a check for robots | Some records through other catalogues | The live search | Do the search and send the record. |
| Tapes, films and paper that nobody scanned | A catalogue entry, when there is one | The item | Ask the archive, or visit it. |
| Private collections | Old trade lists and posts | What the collector has now | Write to the person. The agent writes a draft. |
| Audio and pictures inside a video | Captions, and single frames that it takes | A thing that no words describe, in a long video that nobody marked | Tell it the time in the video. |

Notes for the maintainer:

- The rows for WeChat, Naver Cafe, KakaoTalk, LINE, Threads, private trackers, scientific papers and private chats come from the kind of place, and I did not test them.
  I tested Weibo (a visitor check), VK (an old-browser page) and Threads (only the name) with one plain request each.
- "A video, when its address is known" for TikTok relies on `yt-dlp` in the present skill.
  I did not test it today.
- The table needs a date, because the states change fast.

### 7. Test plan for a signed-in browser

**Goal:** know if a signed-in browser reads useful pages, and what it costs the account.

**Before the test:**

1. Ask one question first: does the maintainer accept that the test is against the terms of each site?
2. Second accounts only, and never the main account.
   For Reddit, X, Instagram and TikTok, make a new account by hand some weeks before, and use it by hand.
   A new account is more suspicious than an old one, so the result is a worse case.
   I did not find a rule on the number of accounts in the TikTok text, and I did not check it for Reddit, X and Instagram.
3. LinkedIn and Facebook permit only one account.
   So leave them out, or let the maintainer decide on the risk for the only account.
   My advice: leave them out.
4. Use a separate Chrome profile with only these accounts, and with no mail and no bank.

**Tools to compare:**

| Name | Tool |
| --- | --- |
| A | Claude Code with Claude in Chrome |
| B | Claude Code with Playwright MCP and `--extension`, the same profile |
| C | Playwright MCP with its persistent profile, visible, signed in by hand |
| D | Playwright MCP with `--headless --isolated`, no sign-in, as the base |
| E | The ChatGPT desktop app with its browser extension |

Use one new account for each site and tool if possible.
If not, use the tools on different weeks, or a warning cannot be linked to one tool.
Do not use a stealth option, a proxy or another client name.
Do not use B to go around a block that A gives for a site: record the block as the result.

**Pages for each site** (read only; no like, no follow, no post, no message)

1. One search with the words of a known found case.
2. One account page or subreddit.
3. One post with its comments.

Suggested searches: Reddit, r/tipofmytongue "claymation commercial"; X, `"lost media" until:2015-01-01`; Instagram and TikTok, the tag `lostmedia`.

**The rate:** at most 10 pages for each site in a session, one session each day, 5 days.
Then wait 14 days and look at the account again.

**What to measure:**

- pages read in full, in part, or not at all;
- who blocked: the site, the harness, or the model that refuses;
- captchas, log-in walls and proofs of a person;
- account messages: warning, temporary lock, suspension, with the day and the page count;
- facts that a search with no sign-in did not give (the real gain);
- tokens and minutes for each page;
- the text that the agent copied from private parts of the page, such as messages or the names of friends.

**Stop at once** for a site after the first captcha, warning or lock.
Do not appeal or try again in the test.

**Rules for the decision:**

- Add a site only if the gain is clear in at least 2 of 3 cases, and no warning came.
- One warning in 50 pages is sufficient to leave the site to the user.
- A small test cannot prove that a route is safe.
  It can only find a route that is clearly bad.

**Risks:**

- loss of the account, and also of linked accounts of the same company;
- a page can hold instructions for the agent (prompt injection), and in a signed-in browser it can do more damage;
- the agent sees private messages, and they go to the company of the model;
- the terms of the site, for which the user is responsible;
- the result is old after some weeks.

**Also test with no account**, because this is cheap and has no risk: which sites each harness browser blocks itself.
Open the front page of the ten sites in A, in the built-in browser of the Claude desktop app and in E, and write down the message.

### 8. Judgment

**Worth a place in the skill now:**

1. The table of section 6 for the user, with a date.
   Tell the agent to name the blind spots in its report when a search found nothing.
2. A correction of the rule "the browser of the harness":
   - the browser can hold the sign-ins of the user;
   - for a public page, use it only as a reader with no sign-in, where that is possible;
   - do not open a site in a signed-in session of the user before the user agrees to that site;
   - do not try a captcha, also when the harness offers it;
   - when the harness refuses a site, record it and give the link to the user.
3. oEmbed for one known post of X and Reddit.
4. The search of Bluesky with no key (see the note in section 9), and the tag pages of Mastodon.
5. Archived pages of public Facebook groups and of TikTok accounts through `lmt wayback`, after a short test of more pages.
6. In the README: Codex CLI has no browser, which is still correct.
   Add that the Claude browsers refuse some sites, with Reddit as the example.

**Needs the test first:**

1. A signed-in browser that reads a few pages of Reddit, X, Instagram or TikTok, with a second account.
   The gain is largest for Reddit, and then X.
   My expectation: a small number of pages will usually work, and the block of the harness will be a larger problem than the site.
   That is a guess.
2. A Tumblr key (free).
3. An X key (paid), when a real case needs an old search.

**Leave to the user:**

1. LinkedIn and Facebook with a sign-in.
   The terms name this use, one account for each person is the rule, and the account is often the real identity or the job of the user.
2. Discord with a normal account: the rule is clear, and the account can be closed.
3. Closed groups, private forums, private chats and paid archives.
4. Each post, message and join request.
5. Each captcha and each proof of a person.

**Do not do:**

- Do not add cookies of social sites to `gallery-dl` or `yt-dlp`.
  This is the use with the most reports of bans.
- Do not recommend a stealth browser.
- Do not write a sentence such as "a second account is safe".
  Write: "The terms of the site forbid this.
  The site can close the account."

### 9. What I did not do, and the limits

- I used no browser and no account, so section 2 has no measurement of my own.
- The reports in section 2.3 are from GitHub issues.
  They show what can happen, and not how often.
- These pages refused my request, so I used a second source or an archived copy: `help.x.com`, `support.reddithelp.com`, `support.discord.com`, BleepingComputer, SecurityWeek, DataDome, and the American Bar Association.
- I read many pages through a tool that gives an extract of the page.
  Check the exact words before a quotation goes into a public text.
- I sent about 80 plain requests with the User-Agent `lost-media-toolkit`, one at a time for each service.
  About half of them read documentation.
  When `public.api.bsky.app` refused the search, I sent it one time to `api.bsky.app`, which the documentation of Bluesky also lists.
  Decide if this fits the rule "do not send a refused request again" before the skill uses it.

### 10. Sources

- [A1] <https://code.claude.com/docs/en/chrome>
- [A2] <https://code.claude.com/docs/en/desktop>
- [A3] <https://claude.com/docs/cowork/built-in-browser>
- [A4] <https://support.claude.com/en/articles/18442783>
- [A5] <https://learn.chatgpt.com/docs/browser.md>
- [A6] <https://learn.chatgpt.com/docs/chrome-extension.md>
- [A7] <https://openai.com/index/introducing-chatgpt-atlas/> ("Atlas has since been deprecated")
- [A8] <https://help.openai.com/en/articles/20001371-evolving-atlas-into-chatgpt-for-browser-based-agentic-work> (the date is from a search result; I did not open the page)
- [A9] <https://support.claude.com/en/articles/12902428>
- [A10] <https://github.com/anthropics/claude-code/issues/95326>
- [A11] <https://github.com/anthropics/claude-code/issues/109094>
- [A12] <https://github.com/anthropics/claude-code/issues/119380>
- [A13] <https://github.com/anthropics/claude-code/issues/65931>
- [A14] <https://github.com/anthropics/claude-code/issues/114233>
- [A15] <https://github.com/openai/codex/issues/53320>
- [B1] <https://github.com/microsoft/playwright-mcp>
- [B2] <https://github.com/microsoft/playwright/blob/main/packages/extension/README.md>
- [B3] <https://github.com/ChromeDevTools/chrome-devtools-mcp/blob/main/docs/advanced-usage.md>
- [B4] <https://developer.chrome.com/blog/remote-debugging-port>
- [B5] <https://github.com/browser-use/browser-use>
- [B6] <https://github.com/microsoft/playwright-mcp/issues/58>
- [B7] <https://github.com/ChromeDevTools/chrome-devtools-mcp/issues/553>
- [C1] <https://psi.uni-bamberg.de/en/forschung/bot-detection/>
- [C2] <https://github.com/microsoft/playwright-mcp/issues/1888>
- [C3] <https://arxiv.org/html/2605.01247v1>
- [C4] <https://www.bleepingcomputer.com/news/security/linkedin-secretely-scans-for-6-000-plus-chrome-extensions-collects-data/> (from a search result; the page gave 403)
- [C5] <https://github.com/mikf/gallery-dl/issues/5598>
- [C6] <https://github.com/instaloader/instaloader/issues/2681>
- [C7] <https://github.com/instaloader/instaloader/issues/2680>
- [C8] <https://github.com/davidteather/TikTok-Api/issues/1242>
- [C9] <https://github.com/stickerdaniel/linkedin-mcp-server>
- [C10] <https://github.com/stickerdaniel/linkedin-mcp-server/discussions/351>
- [C11] <https://github.com/mikf/gallery-dl/issues/7745>
- [C12] <https://github.com/mikf/gallery-dl/issues/9938>
- [C13] <https://github.com/mikf/gallery-dl/issues/9936>
- [C14] <https://github.com/mikf/gallery-dl/issues/9733>
- [C15] <https://techcrunch.com/2026/03/25/reddit-bots-new-human-verification-requirements/>
- [D1] <https://www.linkedin.com/legal/user-agreement>
- [D2] <https://www.facebook.com/legal/terms>
- [D3] <https://www.linkedin.com/help/linkedin/answer/a1341387>
- [D4] <https://www.engadget.com/2230471/perplexity-has-successfully-overturned-amazon-injunction-on-its-ai-shopping-bot/> (the request for a new hearing is from a search result)
- [E1] <https://techcrunch.com/2026/09/30/reddit-is-killing-rss-feeds-ending-public-api-access-because-of-ai-bots/> and, for 2026-10-31, <https://www.techrepublic.com/article/news-reddit-rss-public-api-shutdown/> (from a search result)
- [E2] <https://support.reddithelp.com/hc/en-us/articles/42728983564564-Responsible-Builder-Policy> (archived copy)
- [E3] <https://docs.x.com/x-api/getting-started/pricing>
- [E4] <https://docs.x.com/x-api/fundamentals/rate-limits>
- [E5] <https://docs.x.com/x-api/posts/search/introduction>
- [E6] <https://developers.google.com/youtube/v3/determine_quota_cost>
- [E7] <https://developers.tiktok.com/products/research-api/>
- [E8] <https://developers.facebook.com/documentation/instagram-platform/instagram-api-with-facebook-login/hashtag-search>
- [E9] <https://developers.facebook.com/documentation/threads/keyword-search>
- [E10] <https://help.zapier.com/hc/en-us/articles/23970212345357-App-update-Facebook-Groups-app-removal> (from a search result)
- [E11] <https://developers.facebook.com/docs/content-library-and-api/get-access> (from a search result)
- [E12] <https://learn.microsoft.com/en-us/linkedin/shared/authentication/getting-access>
- [E13] <https://bsky.network/docs/api-directory>
- [E14] <https://docs.joinmastodon.org/methods/search/>
- [E15] <https://github.com/tumblr/docs/blob/master/api.md>
- [E16] <https://docs.discord.com/developers/resources/message>
- [E17] <https://core.telegram.org/api/search>
- [E18] <https://dev.vk.com/en/method/newsfeed.search>
- [F1] <https://github.com/ArthurHeitmann/arctic_shift/issues/99>
- [F2] <https://github.com/ArthurHeitmann/arctic_shift/issues/96>
- [F3] <https://github.com/ArthurHeitmann/arctic_shift/releases>
- [F4] <https://academictorrents.com/details/3e3f64dee22dc304cdd2546254ca1f8e8ae542b4>
