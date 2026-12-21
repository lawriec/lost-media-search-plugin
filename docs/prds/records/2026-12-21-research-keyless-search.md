# 2026-12-21: research on search services with no key

A research report for PRD 0002, from an agent that the design session started.
The text is word for word, apart from the format and the name of one network.
A path under `/tmp` names a temporary folder that does not exist now.
PRD 0002 holds the decisions that are in force.

Survey of keyless search routes, 2026-12-21.
Logs and scripts are in /tmp/claude-1000/s/061605493989/scratchpad/search2/ (mcp_call.py is a 60-line MCP client; one log for each test).
I made no accounts and no keys, and sent at most 5 requests to any one service.

| Service | Key or account | Terms permit scripts | Rate limit | Tested result | Adds what beside SearXNG |
|---|---|---|---|---|---|
| Exa hosted MCP (mcp.exa.ai/mcp) | None | Yes. Docs say "No API key is needed to try search and fetch, at a free rate limit" | "Free rate limit", number not published (its open-source code has a default of 50/day and 2/s, not confirmed for the hosted endpoint) | Works. Clockman: found the archive.org item and the YouTube upload. Japanese: lostmediawiki, the Japanese atwiki and a JA blog. Keyless `web_search_advanced_exa` takes start and end dates. | Its own neural index, full page text in the result, real date filters |
| Parallel MCP (mcp.parallel.ai/mcp) | None | Yes. "No account or API key necessary", "for hobby use and personal agents" | "Generous", not published | Works. Clockman: lostmediawiki, then archive.org. Japanese: atwiki lostmediatranslation, magmix, hatenadiary, an LMW Doraemon page | Its own index, excerpts chosen for an objective, can search more than one query in a call |
| You.com MCP (api.you.com/mcp/free) | None | Yes, a documented keyless endpoint | 100 queries/day (docs) | Works. Clockman: lostmediawiki and a Reddit HobbyDrama thread. Japanese: HuffPost JP, hatena blogs | `freshness` date range, page_age, snippets |
| Tavily (header X-Tavily-Access-Mode: keyless) | None | Yes (docs) | Per IP, not published | Failed: 429 `ip_rate_limit_exceeded` on the first request (shared VPN address) | Not tested |
| Firecrawl MCP keyless | None | Scrape only | Daily cap for each IP | Search refused: "Anonymous keyless access is unavailable" | None |
| Jina MCP | Needs a key ("free 10M-token key, no signup") | n/a | n/a | Refused with no key | n/a |
| LangSearch MCP | Needs a key | n/a | n/a | 401 | n/a |
| Mwmbl API | None | Yes | Not published | Works but useless: no Clockman hit, Japanese gave [] | Nothing |
| Wiby JSON | None | Yes | Not published | Empty | Nothing |
| Stract | n/a | n/a | n/a | stract.com is now a different business. The API gives 404 | Gone |
| Wikipedia API / IA advancedsearch | None | Yes | Generous | Both found the right item (the Wikipedia article; the IA item SallyOParadiveSally) | Searches one site only, not the web. Probably already a toolkit source |
| Marginalia | Free personal key by email, no card | CC-BY-NC-SA | Not stated | Not tested (shared key over its limit, as found before) | Small-web index |

Verdict: Yes, there are keyless drop-in routes in December 2026.
Three of them worked from this machine: the hosted MCP endpoints of Exa, Parallel and You.com.
Each one returned relevant lost-media results in English and Japanese.
Each adds a separate index that SearXNG does not scrape, plus page text and date filters, with no captcha risk.
But each one is a free tier that a funded company pays for to draw in agent users, and only You.com publishes a number (100/day).
Exa calls its tier "to try" and Parallel calls it "hobby use", so the providers can change or end them at any time.
My recommendation: add one of them as an optional second route, Exa or Parallel (both gave the strongest results on the Clockman test), behind a thin adapter, and let the toolkit fall back to SearXNG only when it gets a 429 or an error.
Do not make it a required route.

Best option that needs only a free key with no card: Tavily (1,000 credits a month, no card, docs say no code change from keyless).
Jina is second: a free 10M-token key with no signup, one grant only, it does not refill.
A Marginalia personal key by email is a small extra index for later.

What I could not verify:

- The real keyless limits of Exa and Parallel, or how fast they give a 429.
  Each one had only 2 to 4 calls.
- The start date of each free offer and whether it has a stated end.
  None was announced.
- Whether Tavily keyless works from an address that is not a VPN.
- Whether Firecrawl refuses keyless search for all users or only for this address.
- Formal ToS clauses on automated anonymous use.
  The docs and blog pages permit it, but I did not read the full legal terms.
- Yep, Mojeek API and SearchApi.
  I did not test them.
  The earlier survey says Mojeek and SearchApi need keys.
- That LangSearch's free key needs no card.
  Only a secondary source says so.
- Result counts in the logs were cut off by my print limit, so I judged quality by the top results only.
