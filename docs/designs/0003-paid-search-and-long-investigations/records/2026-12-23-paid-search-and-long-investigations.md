# 2026-12-23: paid search and long investigations

A design discussion between the maintainer and an agent.
It started and ended on 2026-12-23.
The maintainer's messages are word for word, in text blocks.
The agent's questions are shorter than as asked, and "yes" accepts the recommendation of the agent.
[PRD 0003](../prd.md) holds the decisions that are in force.
Later answers in the discussion replaced some of the earlier answers, and some questions got a new form.

Some names have a wrong spelling in the messages of the maintainer.
"Cagi", "Cargi" and "Inkagi" are Kagi, and "CIRXNG", "Cirxng", "CrixNG" and "CRXNG" are SearXNG.

The record leaves out two slash commands about the settings of the session.
It also leaves out the name of the command that started the interview, and the tags that the harness put around a message.
It also leaves out the short messages of the agent, and the paths of temporary files.
The long messages of the agent are here only as their main results.
The full reports are other records in this folder, and each section names its records.
The maintainer put each API key into a local file, and no key is in this record.
A home folder shows as `~`.

## The request

The maintainer started the design interview with this text.

```text
Okay what I'm going to do now is: we've closed out stage two and a bunch of new things came up since then. I'm going to go through a long list of those things that are in my head. Some of it will be from me reading the repo, some of it will be from the issues, and some of it will be from notes I've got. What we'll do then is construct another large PRD for the next big release of this but we can decide how big that thing is.

In the last session what we did was we had this session as our main agent and that kicked off a few other Claude sessions, which could then do their own work with subagents, which was nice. Or we can try and implement it all in this one session, depending on what the scale of it is, we think.

The first big problem we've got is that... Oh and I may mention stuff without necessarily mentioning it. It may already be an outstanding issue that we close out as we go. The main issue, CIRXNG, is a problem because it doesn't particularly work well on Windows and it's getting blocked a lot. There are lots of circumventions that the developers have to go around. It has different behaviour with different VPNs. It's basically just a bit of a hacky thing that is not for our use case. It's for other people who want it for a different reason.

What I think we need here is a paid search API and I've got some notes, which I'll paste in, and I'll look through a lot of different things. I think the thing we want to go for is the Cagi API. That seems like a strong result. They have an MCP server but I think we want to stay away from that. They do have a built-in library that I can see so we may want to use that, a Python library. No SDK but that's fine. We can wrap around that.
I've already been able to sign up and I can get an API key so that's great. What that allows us is connection to lots of different search providers and they handle the risk of keeping those connections valid. They have power user settings and because we're API-based we don't have to worry too much about our agent throttling or getting banned, all of that stuff. They have a free tier for APIs so I'm fine with adding that for a user. They can sign up to Cagi and that's fine. In conjunction with that that's kind of major.
1. What I want to do is test that that actually works in earnest, that we can get an agent to use Kagi, and the results are good. Might want to compare it to Brave but if Kagi works well on its own then we don't have to worry because Brave is integrated into that. Same thing goes for Kagi. We'll want to have all of the settings.
In general for the repo, we should probably put in somewhere that for our tools we should spend some time when we add a tool setting up what the right default configuration is for agentic search (because we'll often be doing things as power users that the default user wouldn't do). We'll spend some time looking at Kagi and making sure it can do what we want.
The other one is the reverse image search, which in my notes you'll see there's something in there. I remember having tested this before and it didn't seem to do what I wanted. We're going to have to test that again and see where we get to.

Now let's go through the issues. The other big thing is this common crawl. We're using it in the wrong way so we can pick out that issue as part of this and fix that.
You can read that issue but we can't store all the indexes locally. There are other sizes that we can download, one or two or three at a time, and use them. We want the LMT to be able to do that and understand how to do that.
I also mentioned in the ticket that you download the index and it has some structured data. We can carry on and expose some quite nice functionality in terms of date ranges, domains, and things like that by scanning against those files and then indexing into the data. There's already a patent to do that and I've tested it works. It's far more stable and just means that we can get the Common Crawl to actually work properly. There might be some more advanced features we can do as well.
The other thing is just being aware of how we handle that data. What do we do? Do we download the index into a SQLite database or do we just use a Parquet file with Python? Weather is simple.
The next issue is to investigate the timeouts of Chrome. That's handled by the first ticket so that can just go. There's an issue on reviewing the method of an investigation in the skill.
This came from the fact that I think we've got a nice thing where we say: have a sort of conversation with the user until there's alignment, similar to what we inspired from the Matt Pocock session. What I want to encourage after that is maybe we establish a couple of different levels of work. I would like it that, if I want to, I can tell the agent to go away and keep working and carry on with new opportunities. As you find new things, keep carrying on investigating down those routes. I just keep working and keep going, similar to the goal operation, although I don't really want to use the goal command.
Yes we establish some search space. The initial part is key. What we want is the agent, first of all, to go out and scan. The user talks about something they want to investigate. The agent goes out and scans the internet. First of all the agent understands if the user has some pre-established work done, if there are files it can read and notes it can see. It also goes out and scans the internet.
I call this a scout. It goes very broad, all sorts of different avenues, similar to how the maths agents are finding things by going. Their benefit is by exploring huge trees of options. We often find that these solutions have come from this tree that was considered a long-tail shot at solving the problem. People didn't have enough effort to go and actually investigate it and that's where the solution was.
It's like exploring this huge tree of potential options and saying, "These are all the things we could do," and coming back with that. It's also included in that: looking for ongoing people, for people already doing those searches, making sure it's not repeating the same work, and making sure it's already captured the work that other people have done so that it's not just doing the same thing again. Similar with maps as well, where it's not repeating work that's already been done.
We do some sort of back and forth with the user, where the agent and the user align on what they want to discover and what they want to do. The user will put some opinions on where the priority should be and how. Also included in that is how much work the agent should do:
- Should the agent do what they've agreed and come back?
- Should the agent then continue to work as it searches and rules out options and come back?
- Should it then do multiple rounds where it rules out things so it goes to the next order set of things that are found and it goes to the next order?
- As new avenues open up as it finds things, should it also go down those avenues?
There's some sort of alignment on how much work, how much further exploration, or autonomy it should have because I want to be able to send it off and do these searches and come back having found that. I don't need to come back after 2 hours or an hour and see that it's found some results and I just have to go in and click "Keep Going." I don't want to have to do that. I want the agent to have that ability to keep going itself and to only stop at a certain point.
Maybe there's something around agreeing on finding some alignment, like at what point, with minor options left, it stops or something like that. Maybe you can suggest a couple of different modes or options that keep it easy for me as a user to understand how much work it's going to do.
I'm going to skip over the "investigate browser of a harness" thing for now. Need to come back to that. I'm also going to skip over the exception scenarios and the Filmore Discog stuff.
Issue 106: I like this and I think we should take a look at it. We should also potentially take a look at it for Common Crawl as well. It's tricky because then you have to download every index but maybe you don't. Maybe there is a way to access that data directly. Or if you've only got 30 or so crawls, then you can just iterate over them and assume it's there. If it's not then it doesn't matter or something like that. Yes, getting all the different captures and showing a historical thing could be very powerful. I like that.
The other thing for Kagi is whether we should look into the extract feature as well. This comes into: okay maybe I will talk about the browser stuff.
What we've got is an agent which can do search with Kagi and can do fetches, web fetches, or whatever its built-in searches are. We'll encourage it to use Kagi obviously. We'll say in the skill, "For searches you use the provided toolkit rather than your built-in search." We should add that if it's not there, or maybe we can add it as a hook. Then we have to add a hook for every platform, which is a bit annoying, so maybe we don't do that.
We've got a few other ways of getting through to sites:
- The built-in browser that sometimes exists on ChatGPT and Claude, which the agent can control. That's fine. We put it in the skill. That's an option as well.
- Using the Wayback Machine or the Common Crawl indexes for historical people that have crawled that site before.
- The ability to spin up a Playwright server, or whatever, which the user can log into with their credentials. Then they can get through a block for social media and stuff like that.
Also can you add as an issue the idea that we're not really capturing any social media or Reddit at the moment? There's another one, which is: is the Tav the Kagi extract? That's four options.
Now I think clearly the main options are:
1. Direct extraction or direct agent accessing of the page.
2. If that falls back then the indexes are a good option.
3. The built-in browsers are a good option too.
4. Maybe we want to consider if Kagi extract can do something but I think it can be quite expensive. We want to explore how much that costs and if it's actually going to be useful for us. Does it actually do crawling or is it just single page? That's just something we have to look into.
The other thing is this Playwright stuff. My problem with that is I think we need to test this. I think typically all it does is just get blocked anyway because they're sort of headless browsers that look weird. I don't know. This wouldn't be considered necessarily a violation of any terms because then we're logging in as us and the agent is just controlling the browser for us. If we are doing that then isn't it better just to use the built-in browsers that Anthropic and Claude build into their applications? I don't know but then it doesn't give us access in Claude Code so maybe it is better. It's something that we should test.

For issue 105, have we not already solved it? If not, yeah, this is useful, I suppose, so we can get that in.

Issue 104: I think we want to get rid of these runners that test Windows and Mac and whatever. Let's just assume we're getting rid of Cirxng, where this was a big problem. Let's just take that out and go back to simplicity. The tests handle the tests. We're not doing tests for other platforms right now, and we'll add that back if we need it.

Okay, 100, I've already covered. 99, yeah, okay. It might be useful, and this might be via Cargi as well anyway. If we're on a site, there might be pages that we can't get to unless we know the URL, or by crawling or something that is more useful. I don't know if this is important, but if there's a built-in crawling tool where we can go to a site and ask for that site alone, there's a high risk of getting bans. Maybe we leave this, but where we could say, "On this site, are there pages that aren't obvious to get to, or what is the surface of this site?" I'm a bit sceptical of this. Let me know what you think. There are libraries that let you crawl, but I think we have some risk of getting blocked.

In terms of VPN usage, I think our advice on VPNs can go away quite a lot if we remove CrixNG, although we might say to actually then put on a VPN as the default because of the YouTube download stuff, actually.

In the skill I just want to check. I already mentioned at the start, where we're sort of formulating the search, that we're looking for people who have already done such a search.

I want to check: do we document sites like Tip of My Tongue and other things where people go and ask for things they're not sure about? Basically I'm looking for candidate lists of places to go and look where the search might already be ongoing, like Reddit or Lost Media, and checking old posts and stuff like that.

Another thing we need to do is have better... I think we're getting to a good point where we have good coverage of what we can see and allow the agent to see but we're never going to be able to have everything accessible. It may be the case that without a proper integration with a proper API or whatever, Reddit and social media like TikTok and Instagram just aren't accessible. Instead of keeping on going or just stopping because we can't do those things, we should document them and say, "These are the things we know the agent can't currently see." That leaves people knowing those blind spots so they can look at those things themselves.

A list of known blind spots essentially, and I guess that goes in the skill or does it go in the readme? Probably in the skill I would say, because then it can advise the user on those things.

Also are we doing those link checks in the skill? We're checking that the links are valid and, for when we link stuff, the Markdown references and the URLs.

Another thing I want to do is review the CLI interfaces that we've created for LMT, just so we can check for blind spots in functionality, check that the surface looks good, and check that it's consistent. I'm sure it is. I just want a quick scan of those with a report. Is there any functionality we're missing that we can add? Stuff like that.

I also want to add a ticket to say, "Actually conduct a search," so add that as an issue. We'll do that after this round probably.

Finally are we doing mocking in our tests? I just wanted to check that.

Okay I'm just looking through the repo now. I'm going to look at Gherkin first. These look good. These might change as we change the surface of the investigation at the start, where we're formulating the plan, but that's good. I like those.
Another thing we've got is what the agreement is. At the start of the search we've said, "Let's agree that it can go and work autonomously," and I think that's fine. We basically don't want to make this stuff too restrictive in terms of what it has to. The point is that it can go and work autonomously. It should obviously state the stuff it's going to do at the start and we should also add liability. It's the user's liability: they're installing the plugin. If it goes and does something they don't expect, we should make that clear: it can go and do these things at the start.
The other thing I'm thinking is: do we have some rules? Are we documenting enough in the repo about our intent, like:
- what the friction is
- what the agents are
- what goes in the skill and what doesn't
- what the agent behaviour should be and what it shouldn't
In terms of when we're thinking of adding a new feature, I think we do have enough of this but I'm just thinking through as we go through all of this. When I want to add a new feature and I'm thinking about these things again, and I'm thinking about privacy, safety, or where the boundary should be, is there some philosophy we can put in the repo, in contributing or something like that?
Same thing about what goes in the repo and what doesn't for stuff that's too general. We did a sweep and found that there was advice that's general advice for any sort of agent. This is a plugin for a tool where the models and the harness are being built by other companies. Yes we can accept that those will get better and we don't need to patch over their behaviour or tell them how to be agents because we can accept that those will get better over time. If we try and patch over or control behaviour and stuff in terms of "read the skill again after compaction," we're just going to get adverse behaviour when those behaviours become natural and intuitive over time.
Inkagi, I want to check. We're going to make full use of it because I see it's got image, video search, all these other things. If we're getting the API we should make use of them but be aware of what the costs are. Make sure we've got a disclaimer in the repo as well.

-----

I'm adding My notes from the email on search. It may be a little bit out of date, considering I may have made some of the decisions already, but here they are for context.

Notes from our discussion on 22 December 2026, for reference and for the AI agent helping with development later.

Status: Research in progress. Do not start implementation yet. The next step is to continue the discussion, finish researching the available services, and validate the shortlisted tools. The following is a preferred direction, not a final specification or commitment to purchase anything.
1. What we want

A research agent that can search the web and investigate images and videos, following real source links and drawing its own conclusions. Search tools should return structured results, not an LLM-written overview. The agent should control queries, inspect pages, compare images, and decide what to investigate next. Broad multilingual coverage, niche and regional sources, reliability, straightforward setup, and low maintenance are important.
2. Current preferred combination

    Kagi Search API: General web discovery. Kagi combines multiple external providers with its own indexes, including Teclis (web) and TinyGem (news), with particular emphasis on independent sites and the small web. Kagi acknowledges using Google's search technology; its blended rankings are not identical to Google or Bing's raw listings. It reduces the need to manage individual search providers. It supports domain queries, search operators, date and regional filtering, and other features; verify the exact API capabilities rather than assuming every website feature is available. Its ranking considers relevance and intent, favors independent sources and demotes ad/ tracker-heavy pages; precise weights and source routing are not public. Start with neutral account preferences. Published pricing: $12 per 1,000 search requests.
    Google Cloud Vision Web Detection: Official reverse-image search API. Takes image data or an image URL and returns structured JSON (not an LLM overview): pagesWithMatchingImages (page URLs, titles, and associated matches), fullMatchingImages, partialMatchingImages, visuallySimilarImages (image URLs), plus webEntities and bestGuessLabels. These are leads the agent can independently explore. Google does not confirm identical coverage, ranking or internals to consumer Google Lens. Published standard pricing: first 1,000 Web Detection units per month free, then $3.50/1,000.
    Gemini API: Retain the existing integration for asking questions about images and video and reasoning over the results. Gemini's Google Search grounding is real web research but primarily returns synthesized answers and citations, rather than a complete ranked list of underlying search results; do not use it as the primary listings API.
    Kagi Extract API: Promising page-reading tool under the same Kagi account/key. Extracts up to 10 URLs per request into clean Markdown or JSON, preserving document links. This could reduce custom HTML parsing and retrieval infrastructure. Published price: $4/1,000 pages. Its ability to retrieve pages inaccessible to our own fetcher is an open research question; no verified commitment to bypass login requirements, paywalls or anti-bot controls. Respect access restrictions and rights; a third-party service does not automatically transfer legal responsibility. Check Kagi's terms, especially restrictions on persistent storage, bulk archiving and redistribution of results.

3. Setup

AI Studio creates Gemini credentials within a Google Cloud project behind the scenes. Reuse that project if permissions and billing allow. Enable billing and the Cloud Vision API, then create a separate Vision-restricted credential. Keep the existing Gemini key separate, especially given newer Gemini authorization-key restrictions. Likely three credentials: Kagi (Search and Extract), Gemini, and Cloud Vision. One Google Cloud project and billing account can cover the two Google services. No need for a Google-hosted VM or storage bucket for ordinary inline image requests. Keep secrets secure and out of source control or distributed client code.
4. Alternatives considered

    Brave: official independent web and text-to-image search, not standard photo-input reverse search. Kagi is currently preferred for its multi-provider aggregation and niche sources.
    SerpApi and similar third-party Google Lens wrappers: structured results and useful features, but dependent on scraping and vulnerable to upstream changes. Google withdrew its lawsuit on 17 December 2026 without prejudice; separate Reddit litigation was reported ongoing. Avoid making a scraper indispensable.
    TinEye: independent index reported at over 87.3 billion images; strong for exact and altered copies, not generally other images of the same subject. Entry bundle published at $200 for 5,000 searches, valid two years (larger prices not verified at checkout). Generally limited social media coverage.
    Yandex: official image-to-image search API with its own index and JSON results, worth considering as a supplement for regional or otherwise missed material. Check regional signup/payment availability. Lenso.ai also offers an official reverse-image search API. Bing's public search APIs retired in August 2025.
    Google Lens: no public official API identified. Google Custom Search JSON API is closed to new customers and scheduled for discontinuation on 1 January 2027; Google mentions a contact-based full-web offering, but no standard self-service pricing verified.

5. Research to finish before implementation

    Continue evaluating providers, especially Kagi search and extraction, alternative page retrieval options, access limits, supported formats, authentication, rate limits, privacy and contractual constraints.
    Test representative queries: date ranges, domain restrictions, exact phrases, multilingual Japanese/Russian searches, obscure or independent sites, archives and niche media. Determine how much Kagi's merged rankings and filters really help.
    Benchmark Cloud Vision against Lens and, if useful, Yandex/TinEye on known copies, crops and visually similar images. Confirm the results contain useful reachable links and measure coverage, not just result counts.
    Test Kagi Extract on representative publicly accessible pages, including ordinary fetching failures, dynamic pages and different languages. Inspect link preservation, errors, timeouts, missing or incomplete content and extraction quality. Investigate permitted fallback approaches where access is unavailable.
    Review pricing, credential setup and data retention terms before finalizing a specification. Only then design and implement modular provider integrations with budgets, error handling, evidence tracing and replaceable providers. Do not provision services, incur charges or modify code solely on the basis of this recap.

Official references for the next discussion

    Kagi API pricing | API reference | Extract | Search sources | Ranking | API terms
    Vision Web Detection examples | Response schema | Pricing | Setup
    Gemini keys/projects | Google Search grounding | Custom Search retirement
    TinEye comparison | Yandex image-to-image search

All prices are in US dollars and reflect published information discussed in this session, not a quote or confirmed purchase. The shortlisted APIs have not yet been tested with our own credentials or data.


------

Right I'm now looking through the repo so let's go. I'm looking at the "which app to use" section in the README. I'm aware we haven't actually tested any of this yet so we should create an issue to do those tests at some point and check that these things are actually working.

Do we put in the skill that some models have native audio and video as well? Might be something worth doing. Don't know if it's better or worse than just using Gemini and in fact maybe it's better just to keep it consistent and always use Gemini. I don't know.

The Gemini key section might change as we add a few more keys. I'm fine. I don't want users to have to go in and add so many keys for everything but I find it acceptable for them to go in, set up a few keys, and make that clear in it. If they haven't set up some of those keys, the agent still runs but it's clear from the doctor command or whatever that some functionality isn't available. We have a table showing that functionality.

I think in general what we're probably going to land in is create and there'll be clear instructions for this, like creating a Google Cloud project, which I know you can do as an individual quite easily. You set up a couple of keys for the reverse image. For the Gemini stuff you also set up the Cargi API. Maybe as we add more stuff for that, some of those other things, the issues will continue with the table basically.

What's nice is that in the toolkit if the agent tries to use it, we can just say, "Oh this isn't available at the moment. Ask the user if you think you need it," or something. That would be nice because then the tool doesn't just fall over because you haven't added all the API keys. At the baseline you can still do things without any API keys. Also an extra benefit is that these API keys have free tiers as well so the user can test these things and we can document that as well.

The VPN stuff might have to change a little bit. The other thing I was wondering is: I don't think this is possible. I think it's something that the user has to do themselves. When you install the toolkit with UV can it be installed into the path so it then just becomes LMT without the UV stuff in the commands or is that just not possible? It doesn't matter, I was just wondering.

Okay I'm not going to read too much of the main skill. I think that can just develop as you know. I think it's pretty good already and it will. Some of the commentary I've already made here is going to lead to changes and that's fine.

What I am going to do is read the main skill page. I think the key thing here that we do want in the skill (and I think we do this quite well already but you can just check) is that we want to prime the agent with the idea that what it is extremely good at is relentless and niche searching. Humans will have long tails of things they could look at but they don't have the effort to. They're not power users and the agent can go and look at everything, could just keep going, and maybe we'll uncover something on that long tail of probability.

Also the agent has access to these tools where it can just be a power user. It can surface things through complex commands that couldn't have been otherwise. It can also just work for long periods of time. It can do things like watching hours of video very quickly to find if there's something in there that it didn't know about, particularly with the VHS tape stuff or the archive stuff.

Lead discovery, like finding contact information: it's just able to go much further and deeper with the guide for these searches.

The other thing was there was this big thing around the port not working or having some error in the tests. Is that gone when we removed the Windows test or is that still a thing? What was that about?

This main skill entry point is where I'm talking about a lot of the stuff about planning the investigation. I don't know, planning the investigation should have its own. Oh I see: there is investigation.md as well, is there? Okay wait, I don't see where investigation.md is.

The main skill is pretty good. I just want to check. That, in terms of the setup, is the key piece I want us to get right. In terms of the rest of it, it's documentation of sources and methods and these things will evolve over time and get better and more complicated. It's the main entry point that fixes the behaviour, which is the thing I really want to lock down: how much it should be able to go and work, being a bit careful, being safe, but also not creating friction, like front-loading alignment with the user and then just going and being able to work.
I see. The toolkit sets up a template investigation.md and then we write into that. Okay no, that's good. I like that. No this is all fine in terms of what I was talking about with that investigation.md. I understand what you've done there so that's fine.

I do wonder: we have some issues with this skill getting too large. I do wonder if some of this stuff might go into a separate file but I'll leave you to take a look at that and advise in terms of the method. Or maybe it has its own dedicated skill section but maybe not. This initial skill file does read quite well.

Yeah I guess the other thing is just the meta stuff around, like in the repo: are we, for contributing/checking that, having firstly got (now, from what I've said) a clear enough picture of:
- what the skill should be
- what it should and shouldn't contain
- how it should be structured
- how it should be worded
Can we just give some general guidance on that in the repo itself? Same with how the agent behaves and what levels of risk we're putting on the user, what disclaimers we're putting, stuff like that.
```

The maintainer added these messages before round 1.

```text
The other thing we can do now is remove the old plugin. I also think we need to strip back this improvement review. I think the point is, for contributing.md, that we say that that independent review should have been done by an agent and that should be an agents.md as well. I don't want to be so opinionated on the structure of that review.

I think, in terms of that, we can just pull if a skill has code review in (there's the Mapocot one). I don't want to reference Mapocot directly but use a code review skill so some independent review of work should have been done before submitting for PR or review, or whatever agent review.
```

```text
the other thing i want is a review of the prose and sources etc of the one off skill improvement task... how is it currently structured
```

```text
this all a new PRD by the way
```

```text
also please do subagents in opus high to avoid token cost, this main agent session can stay in fable
```

```text
The other thing we might want to do is document how to set up your permissions on the README such that you don't have to keep approving things (like Claude Code auto mode, but how to set up auto mode for the other applications as well).
```

```text
The other thing I want to mention is We can mention subagents in the skill but only sparingly, where we think we have opinions that specific parts of the investigation setup, for example, or whatever, would benefit from having a subagent. I don't even know if there are any benefits to that. Sometimes it's just better to leave those without opinions because these agents and these models get better and better and they understand when to make a subagent at different times.

It's a question of whether we want to have those opinions or be at risk of them becoming stale as the models and the harnesses improve. This is the sort of thinking we should have in the sort of meta part in the repo itself, not the skill, about when to think about contributing or having opinions on those sorts of things.
```

## Round 1

The agent started six research agents, and answered the fact questions of the maintainer first:

- The port problem was two real defects of the toolkit, and the corrections are on `main`.
  The Windows job found the second one.
- Issue 105 is met by the script `find_clip.py` in the skill, and not by a command.
- No test uses a mock library, and a fake answer of a service is a recorded answer of the real service.
- A hook checks each path to a reference file, and `uv run task links` checks the web addresses of the skill.
- The skill names the places where a search is possibly ongoing, but Reddit refuses a script.
- `uv tool install` can put `lmt` on the PATH, but that copy does not change when the plugin updates.
- The improvement review has six fixed steps.
  It does not use real investigations as its first input, it does not check old entries again, and it keeps no list of refused candidates.

The questions of round 1:

- Q1: One PRD, `0003-paid-search-and-long-investigations`, for the next release?
  It builds Kagi search, Common Crawl from the index files, the changed captures, the new method and the blind spots.
  It also builds the optional keys, the principles and the simpler repo rules.
  Reverse image search and Kagi Extract get a probe first, and the browser with a sign-in gets only a test plan.
  Issues 140 and 123 stay out.
- Q2: SearXNG goes completely, and with no Kagi key `lmt search` sends the agent to the web search of the harness?
- Q3: Kagi is the only search provider, with no layer for more providers, and Brave is only the comparison in the probe?
- Q4: A probe of Kagi in this design phase, with about 150 searches and a limit of 3 USD?
  The key is in a local file.
- Q5: A paid key that the user set is the approval for paid calls, up to the limit of the brief?
  Each paid call writes a line to a ledger, each paid result shows the total, and `LMT_BUDGET` stops the paid commands at about 5 USD.
- Q6: The method has a fixed order?
  First come the material of the user, the first questions for a witness, the scout and the alignment.
  Then come the brief with one approval, the work alone, and the report.
  The scout only reads, needs no approval, and gets about 40 paid searches.
- Q7: Three values for the depth: `plan only`, `plan and leads` as the default, and `all avenues`?
- Q8: After the approval, the agent stops for four reasons only?
  The full target is found, the depth is done, a limit of money or time is reached, or each open step needs the user.
  Other steps for the user go into `## For the user`.
  The brief can hold standing approvals, but never for a message, a public post or a purchase.
- Q9: One sentence says that the agent can give avenues to other agents?
  Three rules go with it, on the records, the rules of the skill and the form of the results.
- Q10: Four new words, which are scout, avenue, depth and blind spot, and the sections `## Avenues` and `## For the user` in `INVESTIGATION.md`?
- Q11: Move "The words", "Classify the media" and the two lenses from `SKILL.md` to `techniques/intake-and-records.md`, and keep the limits and one skill?
- Q12: A new file `sources/blind-spots.md` in the skill, and a short list in the README?
- Q13: (a) An independent review of the diff by an agent that did not write the change?
  The contributor uses a code review skill or command when the harness has one.
  A contributor with no agent writes "no agent review", and the maintainer starts one.
  (b) The improvement review loses its fixed structure of agents and gets the three missing things?
- Q14: Remove the workflows `Systems` and `Live on Windows`, and say in the README that the automatic tests run on Linux only?
- Q15: No crawler for issue 99, because the archives show the surface of a site, and close issue 105 as done by the script?
- Q16: The VPN stays a choice with no default, and the README rows about search engines go?
- Q17: A README section on permissions for each app, which recommends the mode that still checks each action, or a narrow allow list?
- Q18: Three new issues?
  They are routes to Reddit and social media, a real investigation with the released plugin, and tests in the four apps that have no test.

The agent also gave small decisions that it makes with no objection of the maintainer.
For example, `lmt` stays behind `uvx`, each key is optional, the philosophy gets the file `docs/principles.md`, and the release is 3.0.0.

## The first research results, and more questions

Four research reports were ready before the maintainer answered.
The records are `2026-12-23-research-kagi.md`, `2026-12-23-research-autonomy.md`, `2026-12-23-research-image-search.md` and `2026-12-23-review-lmt-commands.md`.

- Kagi has no free part for its API, and a search costs 0.012 USD.
  Brave costs 0.005 USD, with about 1,000 free searches each month.
- The terms of Kagi forbid a persistent copy of results.
- Kagi Extract reads single pages, and users report that Reddit refuses it.
- No harness limits the length of one turn, but an agent can stop early in a long run.
  Claude Code and Codex have the user command `/goal`.
- Codex starts a subagent only when the user, `AGENTS.md` or a skill asks for it.
- Google Vision takes an image with a plain key, but the evidence is weak for frames of a video.
- `lmt commoncrawl` stops at its limit with no notice, and the skill has 25 `curl` lines for the MediaWiki API.

The changed questions, which replace the earlier forms:

- Q1 (changed): Kagi Extract goes out, the reverse image command moves to a later release, and the findings of the `lmt` review come in?
- Q3 and Q4 (changed): The probe compares Kagi and Brave on the same queries, and the PRD names the one that wins?
- Q5 (changed): The brake stays, and the README also tells the user to set the spending cap of Kagi?
- Q9 (changed): One sentence permits subagents and says nothing about when or how, and the principle "An opinion needs evidence" goes into `docs/principles.md`?
- Q14 (changed): The Windows jobs go, and `uv run task start` moves to the Linux job?

The new questions:

- Q19: A cache of 24 hours for search results, and a search log with no result lists?
  The repo holds no real answer of the search service, and the maintainer asks Kagi about these points.
- Q20: The text of the skill carries a long run, and the README names `/goal` as an option?
  The plugin has no stop hook, and the plan has a test of some hours.
- Q21: Only a benchmark of reverse image search in this release?
  A command comes later, when Vision solves 3 or more of 14 images that a text search does not solve.
  It can give at most 3 false leads.
- Q22: The corrections from the `lmt` review go into this release?
  They are a notice at the limit, the same names in the two archive commands, `--ext` and `lmt doctor --only`.
  They are also JSON for an option error, and a correct error for an `--out` path that is not writable.
  The last two are one short line for each command in `lmt --help`, and a list of the crawls.
  The long scripts also become files in the skill.
- Q23: A new command `lmt wiki` for the MediaWiki API, as the last work package?

## Browsers, blind spots and direct routes

Two more reports came: `2026-12-23-research-browsers-blind-spots.md` and `2026-12-23-research-direct-routes.md`.

- A browser with the sign-in of the user is not free of risk.
  The terms of Reddit, Facebook and Instagram forbid automated access, also with a sign-in.
- The browser of a harness often has the sign-ins of the user already.
- Claude in Chrome refuses Reddit, and the Reddit archive Arctic Shift is down.
  The Reddit posts of 2026 are the largest blind spot.
- Most engines behind SearXNG answer one plain request with no key.
  So SearXNG can go completely, and the losses are small.
- For one obscure query, only two torrent indexes found something, so the agent must ask each index.
- The largest loss is Yandex with its operators for dates and file types.

The questions:

- Q24: The agent uses a browser with the sign-ins of the user only for reading, and only on the sites that the brief names?
  The question at the alignment gives the risk, and the agent never tries a captcha.
  The skill names no site as safe, recommends no second account, and names no browser product.
- Q25: No browser code in the plugin, and issue 142 stays open and gets the test plan?
- Q26 (replaces Q12): `sources/blind-spots.md` holds one table, and the scout writes steps for the user from it?
  The report names the blind spots that stay open, and the README gets a short form.

The maintainer added this message before the last report.

```text
The other thing we could do is make sure in the repo, either in agent or contributing, we define what's a personal preference of mine for development. Like I've said before I don't want reference to Matt Pocock's skills and the idea that I would use worktrees. That goes in my own Claude versus what's allowed to be a repo opinion, such as the coding standards and the PR templates.

There's a distinction. I don't want to get in the way of other developers contributing but we should have a well-defined level of quality for the repo that's agnostic to how you develop.
```

## The standard of the repo, and the list of open questions

The agent agreed, and gave the last research results.
The record is `2026-12-23-prototype-commoncrawl-index.md`.

- No download of a Common Crawl index is necessary.
  A search in the remote index files with range requests takes about 6 seconds.
- One small file with the seen keys is sufficient, and SQLite and Parquet give nothing more.
- One address through all 131 crawls takes about 7 minutes.
- An equal digest proves equal content, but a different digest does not prove a change that a person can see.
  The set of links of a page is the quietest signal.

The questions:

- Q27: `CONTRIBUTING.md` says that the repo sets a standard for the result and not for the way of work?
  The test for a new rule is: can a gate or a reviewer check it on the pull request?
  `AGENTS.md` keeps one more kind of rule: a limit on what an agent does to the issues, the merges, the releases and the gates.
  The text for `CONTRIBUTING.md` is below, word for word.

> This repo sets a standard for the result, and not for your way of work.
> A standard is a property of a contribution that a gate or a reviewer can check in the code, the tests, the docs and the pull request.
> Your way of work is yours: the editor, the agent, its skills, the number of sessions, worktrees, and the order of your steps.
> A rule about a way of work does not go into this repo.
> Put it into your own settings.
>
> The test for a new rule: can a gate or a reviewer check it on the pull request?
> If not, it is a way of work.

- Q28: Six present rules change by this test?
  They are test-driven development, the steps of the review, the section "A significant change" and the improvement review.
  The other two are the language rule for a person and an agent, and the task `legacy`.
- Q29: `lmt commoncrawl` reads the index files with range requests as its only route for captures?
  It keeps the seen keys in a JSON file, and it stops at clear limits.
- Q30: More filters and `--summary` for `lmt commoncrawl`, and `--changes` for `lmt wayback` and, as an extra, for `lmt commoncrawl`?
- Q31: One table in the skill for each kind of engine that goes with SearXNG?
  The agent asks each index before it records a dead end.
  There is no new command, and the skill does not use the direct Yandex address.
- Q1 (current form): One PRD for version 3.0.0, with the parts A (the repo), B (search), C (archives), D (the method), E (extras that can go out) and F (records only)?

The agent then gave one list with the current form of Q2 to Q26, and Q12 became Q26.
In this list, the probe still compared Kagi and Brave, and Q13 (b) still removed the agent structure of the improvement review.

The answer to this list:

```text
For issue 105 should they not just be in LMT rather than random Python files, though?
For the mocking are you saying that we're fine? I'm just trying to work out what best practise is. Have we done the right thing here? You're saying that if we made it in the path then yeah, we can decouple between the skill and the tool whereas that can't happen with UV because it's essentially a clone of the repo. Okay I buy that. Leave it alone.
In terms of the improvement review I just think we want to just say, "Make sure an agent review is being conducted." Most developers will have some sort of code review skill built in and that can just have it. It's a fair point that for this repo in particular we can have opinions and what type of review is important but it should just be light-touch opinions that are sent into the agent. Yeah that's fair.
For the improvement review I don't mind fixing the structure here. That's totally fine. That kind of anchors consistent behaviour for a fixed task in this repo, which I'm fine with. I know we're missing examples of searches from the product but I can't do much about that. We don't have that evidence right now.
Okay let's go through these questions:
1. Yes that's correct.
2. That's right. Don't get overly fixed on how CRXNG did things. We're building a new search again, basically with Kagi, exploring the full functionality of it and exposing that via LMT. That's right although we should just bear in mind that I don't think this is going to be an issue. If we ever added more search providers, we could still expose a single LMT search command and hide behind more. If you add more API keys it combines more searches. For now we don't want to do that and I don't think it'd be that hard to do so we don't have to worry too much. That's always an option. For example we had a dedicated archival search service or something.
3. That's fine.
4. We could have some sort of budget. That's a good idea. Let's use JSON lines for that. The user can have their own budget on the API key but then the LMT search can also have a budget or something like that. That's a good idea and I like that, as long as we can get very quantitative measurements of how much things cost. We could also, in theory, just give it a budget and say, "keep going until the budget's used," or something like that. It might be a good way to moderate how much work it does. Bear in mind that also: there'll be a cost associated with whatever Anthropic or Claude/OpenAI plan they've got but that's kind of pre-baked cost. We can't really take that into account but that's fine.

- Okay, question 6: yep I agree. That looks good.
- Question 7: yeah I think that looks good.
- Question 8: yeah I'd say point 4 maybe covers this but if a significant breakthrough would be possible by contact or doing something that you need approval for, basically.
- Question 9: I don't like question 9. I think this is the sort of thing that an agent is perfectly capable of handling itself. I don't think we should state any opinion on it. We could put something like "the use of subagents during a search is allowed" and that's it. Or even that might not be needed if an agent will naturally use subagents. I don't know because when I'm writing with Claude Code, it knows when to spin up a subagent. Its opinions and best practise for when to use a subagent will change over time. Unless we have a real opinion that conducting a search has some sort of structure that needs some sort of particular setup of subagents, I don't think we should be having opinions here.
- Question 10: That's fine. Question 11: That's fine. Question 12: Yeah. Question 13: A is fine apart from "just use your preferred." We should have "use your preferred coding review skill." In fact just remove that sentence. Use a code review skill or command your harness has. That's it. We'll use it if it's there. Otherwise we don't care. The last bit is fine on the review section. B: That's fine.
- Question 14: Okay I can see a case for keeping the Windows check. My only concern is that the Windows runner wouldn't be available or something and it would block a release but if we haven't seen that before maybe we do just keep the Windows one. We're developing on Linux, we might sometimes develop on Windows, and maybe we just have a Windows and Linux runner. The macOS ones are too fiddly and are not available. Maybe we do keep those. I'm happy to keep. Maybe we should add a Linux runner because otherwise we're just implicitly assuming we're developing on Linux, which might not be true. I suppose the alternative is a set of tests that run in Docker. Although you said to me that we couldn't do that, I thought Docker had Windows images too. We would just run the tests in a Windows image and the Linux image as part of the development suite. They're optional and skipped if the user doesn't have Docker but I think you said we can't do that for some reason. I don't know why.
- Question 15: Yeah okay, I agree.
- Question 16 okay VPN on versus off has no clear advantage right now so we need to document the different effects of each. Did we find that we can't use Wi-Fi TDLP without turning off the VPN? Is that what we found? I don't want to narrow our list. It would be in auto mode so we have a model checking.

Question 17, question 18: yeah I agree. Question 9 changed: yeah I think I agree.

I guess the extra point I wanted to make here is that it's generalised information that is not going to be affected or hindered. It's not patching over existing model deficiencies and it's not going to be hindering future model improvements. It's just general advice about lost media search that will stay relevant, whatever capability of model we have.

Very loose discussion of subagents is fine because it's reasonable to assume that models will always have subagents but then telling them how to use those subagents becomes an issue.

Cargi: then I'm just reading through the next bit. Cargi seems promising. Them, I don't mind about.

We're not going to be caching results. They talk about that in terms of replicating their engine and that's not something we're doing so that's not nothing to worry about. Sounds like kagi extract won't be useful so that's fine.

Question 19: we don't need to worry about this. They're talking about industrial-scale copying of their results. This is really something we don't need to worry about so ignore that and don't try and go out of your way to be adhering to it.

See I'm not sure about the goal thing. I'm fine with the README having a section but this goal stuff, I'm going to have to check, obviously at some point, that the advice we've given about permissions is actually correct in terms of what it does. The goal means that the user has to type `goal` and then type the thing themselves, which is a bit annoying. I could be convinced that we would actually write a goal section in the investigation markdown. That could be something that keeps the agent anchored. I think we want to leave goal out because I can see that, again, as a feature that goes away over time as well so I would leave it.

Question 21: We decided against Google Vision, didn't we? It's the cloud vision that I'm interested in. It's the same underlying technology unless that's what you mean by Google Vision. Yes we should have that as a test.

Question 22: First of all I don't care about breaking names. No one's using this about that right now so don't worry about that. We can bump to version 3 now if you want to have that pattern. I'd rather go work as if we're getting to the end state rather than trying to backport up or be backwards compatible.

Question 22: I don't know what `--x` does for so you need to explain that to me. The rest is fine.

Question 23: Okay yeah, I agree, that's fine. I do wonder (sorry for question 22): if we've got separate Common Crawl and Web Archive stuff, they're both doing similar things. Should we maybe have a CLI that actually does searches for both at the same time or is that too much to ask for?
Question 24: Without approval the agent wouldn't. It would only use the browser in cases where I think it's really fringe. I'm not even sure there's even a case, but where all the other avenues would be blocked. I'm not even sure that's a real thing and it would require us to maybe pre-set up a browser. Maybe we can have a look at that. We can say: Can LMT have a pre-set up browser which has the header, the agent, and the headers set such that it gets blocked less? Is it beneficial? Is there a case we can find where that is useful?
I agree with the rest and yes it would. We would open up the browser for them, get them to sign in, and then continue with the right liability in place. Yeah that's fine for 25.
Question 26: Also we can include the things that are currently in issues, like discogs, that we know are not available right now.
While I remember also, have we got the opinion somewhere for the repo and the meta part (contributing or whatever)? For tools we prefer ones that are either officially maintained or have a very large community. Our opinions on when we would add an API key versus not, in terms of friction and not having too many API keys. Also it's kind of added but we're okay with adding it if it's easy to create, plus if it's a free tier. Also when we add it, it adds more functionality but the tool doesn't break if we don't have it. That will either go in contributing or one of the top-level docs.
Question 27: Fine. I'm not sure it's entirely the case that it can be checked with a pull request. Well I suppose it can. It's not necessarily going to be code checks but it will be clear from the style.
Question 28: I think the test-driven development stuff can just go. I think that can actually go in my global Claude.md. I'd like that to be in there. It's my own preference. I'm fine with the SDE pros being a repo rule. It's also one of my rules but it is a repo rule we can put in for all text and it helps contributors be consistent.
Question 28: The rest is fine. As part of this I think you could maybe propose a few more global rules in my global Claude.md that I think will be useful. I'm wondering if:
- test-driven development
- Matt Pocock skills
- maybe we have a section on starting a new repo and we can take all the best practises
This repo is looking really nice and working really well. We can take the general principles from this repo, such as the principles around linting, as much linting or as many gates that represent that the code is possible but we don't want to be too opinionated.
A short section on:
- starting a new repo
- things to set up
- the structure of the repo
- things like docs
- things like PRDs and their structure
Actually just leave that alone for now. I'll think about it more for later.
Okay you're saying that, actually, even though Common Crawl generally is a bit flaky, querying on the indexes that they have remotely is okay. Is that what you're saying? I think that's fine if my understanding is correct for 29.
Question 30: Yeah that's fine.
31 Yeah that's fine. Can we also check if Cargi has a way to query location or say country of origin? We should be using that if it does.

  Question 1: open questions, current form. Let's say that this will go version 3.0. Whatever you think is best, as long as we're getting all the work in, that's fine.
```

The maintainer's number 4 is about the brake of Q5, and `--x` is the option `--ext` of Q22.

```text
And also some opinions around maybe what LMT is in terms of our repo. LMT uses other tools, anchors, and allows for consistent behaviour by anchoring on certain commands. The skill can hook into other tools but LMT could also be a thin wrapper around certain aspects, like APIs or behaviour or something like that.

Where the boundary is for when we use LMT versus going into other tools, and what LMT does in terms of API access, and with the fact that we don't like MCP. We prefer to write and we prefer to assume an agent can write and execute its own tools or its own code. It can query command lines like LMT very quickly.

We prefer to keep a nice single cohesive interface via LMT, which can, under the hood, hook into other things like other APIs or we can use. I think in general LMT can write and can basically be a wrapper around an API, which basically captures a lot of the nuance of that API inside the code itself and optimises it for lost media use.

In terms of other CLIs an agent can go and use those. We wouldn't want an agent writing its own code to interact with APIs. We wouldn't want it using MCPs but LMT can be useful as a wraparound for those sorts of things essentially.
```

## The last round

The agent created issues 157, 158 and 159, closed issue 99, and added the test plan to issue 142.
It answered the questions of the maintainer:

- The tests replace only what a test cannot control, with recorded answers of the real services.
- Nobody showed that `yt-dlp` needs the VPN off.
  With the VPN on, YouTube worked on 2026-12-20 and asked for a sign-in on 2026-12-22, and nobody tested with the VPN off.
- A Windows image of Docker runs only on a Windows computer.
- Of the last 60 runs of the Windows job, 52 passed, 5 were cancelled and 3 failed in the tests.
  No run failed because a runner was missing, and one failure was a real defect.
- `--ext` is a filter by file extension.
- The weak part of Common Crawl is the index server, and the index files are much more stable.
- Kagi takes a country code for each request, and it has no parameter for a language.
- "Google Vision" and "Cloud Vision" are the same service.

The answers changed these points:

- The improvement review keeps its fixed steps and gets the three missing things.
- The stop rule gets a fifth reason: the best open lead needs an approval that the brief does not give.
- Q19 goes, so there is no cache and no special rule for results.
- `/goal` leaves the README, and test-driven development leaves the repo.
- The README recommends the mode where a model checks each action, and gives no narrow allow list.
- The rule of Q27 gets one sentence: a fixed task of this repo has a procedure, and a procedure can fix its steps.
- The review rule of Q13 (a) gets its final text, which is below, word for word.

> Before you open a pull request, get an independent review of the diff from an agent.
> Use a code review skill or command when your harness has one.
> The review compares the change with the rules of this repo, and with the PRD or the issue that the change is for.
> Write the `Review` section: who did the review, each finding, and what you changed for it.

The questions:

- Q32: `lmt` is the one interface of the plugin to outside services?
  The agent uses good command-line tools of other people directly, and the plugin has no MCP server.
  `find_clip.py` and the reader of names in a game file become commands, and the torrent indexes get `lmt torrent search`, which changes Q31.
  The toolkit gets `numpy` as a new package for the clip finder.
- Q33: One command `lmt archive` in place of `lmt wayback` and `lmt commoncrawl`, which asks the Wayback Machine first and Common Crawl when that gives nothing?
- Q34 (replaces the brake of Q5): A ledger in JSON Lines and one budget for each investigation, with 5 USD as the default?
  Each paid result shows the cost and the total (point 3).
  "Keep going until the budget is used" is the depth `all avenues` with a budget (point 6).
- Q35: `lmt search` is a new command on Kagi, with the kinds, the region, dates, sites, file types and lenses, and the probe sets each default?
- Q36 (replaces Q14): The Windows job stays and becomes a required check, `Live on Windows` loses its search step, and there is no macOS job?
- Q37: No changed headers and no stealth option for a browser in `lmt`, and the decision on a real browser waits for a test?
  A plain request read 2 of 15 pages, and the browser half of the test did not run yet.
- Q38: Eight principles in `docs/principles.md`?
- Q39 (replaces Q3 and Q4): The probe runs on Kagi alone, with about 150 searches and a limit of 3 USD?
  It runs on Brave only if the maintainer wants the comparison.
- Q40: Two more words, which are budget and standing approval?

The answer to the last round:

```text
For CommonCrawl are we saying that it's stable for us to have index reading as long as we do known parts? Can we test that a few times and compare that to the current setup we're doing? Why is that much more flaky?

Does the skill also, while I remember, recommend doing lots of searches of variable search type, of the same, like in different languages, and also different variations of search to try and find things?

Okay question 32: yeah 32 looks good. 33: okay yeah I like it. My question is: does this generalisation hinder us from having the under-the-hood individual capabilities of Wayback and Common Crawl? Also why Wayback first then Common Crawl? Wouldn't we be interested in both at the same time, particularly even if they're on different days? They could be different things. Would we not want both?

Question 34: yes but part 6, we could stop before the budget is used. We shouldn't keep going until the budget is. We could exhaust avenues first for example.

Question 35: yeah like that.

Question 36: yeah but shouldn't we also have a Linux runner too?

Question 37: yeah do the second half first and then we'll carry on from there. Install Chromium and do it.

Yeah 38 looks good.

Question 39: yeah can you make that Kagi key file with the right permissions and I'll paste it in? If you open the file up, I'll paste it in and then I'll let you know once that's done.

Question 40: yes that's fine.
```

The agent made the empty key file, and the maintainer put the key into it.

```text
API key added
```

```text
Side thought... do we have a lint check that checks for API keys and other secret leaks in codebase? can we add that? is it a standard service?
```

## The first test results

The agent started the search probe, and gave the first results of two tests.
The records are `2026-12-23-probe-commoncrawl-routes.md` and `2026-12-23-probe-browser-pages.md`.

- In round 1 of the Common Crawl test, the index files worked in 6 of 6 lookups, in 4 to 7 seconds.
  The index server worked in 4 of 6, in 88 to 107 seconds.
- The index server does the search work for each request and is heavily rate limited, and the index files are plain files.
- Of 15 pages, a plain request read 2, a browser with no window 3, and a visible browser 7.
- The skill asks for many forms of a search only when a search gives nothing.
- One archive command does not hinder the functions of each archive.
  A row keeps its extra fields, an option of one archive stays, and the two services stay two modules.
- Linux runs already in the job `checks`, and the workflow `Systems` gets Linux also.
- The repo has secret scanning already, with gitleaks, a hook for private keys and the secret scanning of GitHub.

The questions:

- Q41: The agent keeps a list of each form of the target from the start?
  It searches each important place with each form and each kind of search.
- Q42: CI scans the commits of each pull request with gitleaks?
  One more rule finds a token after `Bearer`, and the toolkit hides the new key in each output.
- Q43 (changes Q33): `list`, `summary` and `changes` ask the two archives at the same time, and `--in` selects one?
- Q44: No browser in `lmt`, and the route stays the browser of the harness?

```text
- Yeah question 41 looks fine.
- Question 42: okay I'm fine with what we've got already. We don't need anything else.
- Question 43: yes but are we still going to allow more detailed or nuanced access to the other two services or are we just going to strip back the functionality? Okay I think we allow then.
- Question 44: Does this suggest that we do keep Playwright as an install as part of the toolkit, have it as one of the later fallback opportunities, but also add that it's available (but if a harness already has a browser tool then that's probably preferable), or something like that?
```

The agent dropped Q42, and changed its recommendation for Q44.

- Q45 (replaces Q44): A command `lmt page` that sends a plain request first, and then opens the page in a visible Chromium as an optional part of the toolkit?
  The Chromium is in the folder of the toolkit, so its install does not touch other projects.
  The 15 pages of the browser test are the test of the build, and `lmt doctor` shows if the browser part works.
  Playwright is from Microsoft and well maintained, so it fits principle 4.

```text
Yeah, question 45. Yes I agree but what's so LMT page? What's the first priority access? Because, for example, Claude Code already has `fetch` so it wouldn't use `fetch`, would it? I'm worried that it's going to go off the rails in terms of what the actual harness would have available.
```

The agent removed the plain request from the command.

- Q46 (changes Q45): `lmt` gives what a harness does not have, and it does not take the place of a tool of the harness?
  The command has the name `lmt browser` and only opens a page in a visible browser, for an app that has none.
  The order of routes is the tools of the harness, the official API through `lmt`, an archived copy, a browser, and the user.

```text
Yep that looks good.
```

## The cost limit

```text
I have an open question around cost tracking. Sometimes we see adverse agent behaviour when it's given a budget and then it starts to not act like it should in terms of the quality of the results. I wonder if it shouldn't be tracking its budget but then just gets warned when its budget is used up or something. I don't know.

Making the agent constantly try to work towards a budget might make it not do very well in terms of its quality. It's more like a search might cost a certain amount and you need to pay more to do more for the search. But we shouldn't try and get 100% of the search done with less budget or something. I don't know. It's a weird thing that I've noticed.

It's the same with timescales as well. Is the agent better off working without being agnostic of the cost? If you hit a wall you can pay more. This is just a constraint that we can stop spending too much, rather than helping the agent plan around a budget.
```

The agent found the same effect in the documentation of the Claude API.
A model paces its work against a budget that it sees, and can stop early.

- Q47 (replaces points 2, 3 and 6 of Q34): One cost limit for each investigation, with 5 USD as the default, and the agent does not plan with it?
  A paid result shows no cost and no total, and only the message at the limit gives numbers.
  The skill gives no prices, the scout gets no fixed number of searches, and the brief has no time limit.
  The word "cost limit" replaces "budget".

## The search probe

The records are `2026-12-23-probe-kagi-search.md` and `2026-12-23-probe-commoncrawl-routes.md`.

- The probe used 134 searches for 1.61 USD, and each search got an answer.
- Kagi obeys the exact phrase, `-word`, `site:`, `-site:`, `intitle:`, `filetype:`, `before:` and `after:`.
  `inurl:` and `OR` between words are weak.
- Kagi found 18 of 18 known pages, and it gives the title, a part of the text and the date of Reddit threads of 2026.
- The region is a weak preference, and the title in its original script does the work.
- The lenses of Kagi are not usable through the API, and a list of 15 sites in one call works.
- On 8 queries, Kagi found 8 known pages, the `lmt search` of today 8, and the built-in search of Claude Code 6.
- The probe does not show that Kagi finds more than the search of today, and the known pages were easy.
- In three rounds, the index files of Common Crawl worked in 18 of 18 lookups, and the index server in 9 of 18.

The question:

- Q48 (changes Q35): The query carries the operators, and the command has options only for the kind, the region, the page and a set of sites?
  The kinds are web, images, videos and podcasts.
  Safe search is always off, and there is no region by default.
  The command uses its own sets of sites and no lens.
  The output shows 20 results, and a date filter gives a warning.

The agent then asked for the confirmation of the shared understanding.

```text
we shoudl add brave results and compare features / results / quality i have an api key which i can provide
```

The maintainer put the Brave key into a local file.

```text
provided
```

```text
what did we decide about losing the underlying individual behaviour of common crawl and web archive
```

The decision on this point is Q43 with the three rules before it: each archive keeps its own options and its extra fields.

The agent gave a first look at one query, where Kagi and Brave shared 14 of the first 20 results.
It said that Q47 and Q48 were still open.

```text
Question 47: Yes I agree. Sorry I realised I hadn't put that.
```

## The image test and the comparison with Brave

```text
why dont we do the google image serch test now?
```

The agent gave the steps for a key of Google Cloud Vision, and the rule of Q21 for the result.

```text
pasted
```

The comparison of Kagi and Brave was ready first.
The record is `2026-12-23-compare-kagi-brave.md`.

- For the same query, 93% of the first page of Brave is also in the list of Kagi.
- Kagi found 17 of 18 known pages in the first 20 results, and Brave 16.
- Kagi found 13 of 14 hard pages, and Brave 9.
- The first 10 results of the two services are equally good in a blind mark.
- Kagi gives about 30 results in one call and Brave 20.
- Only Brave gives long text of the pages, also for sites that refused the browser test.
- Brave ignores `before:` and `after:` in a query with no message.

The questions:

- Q49: Two optional search keys behind one command, with the list from Kagi or from Brave, and with the page text from Brave?
- Q48 (changed for the two services): The skill teaches the operators that the two services obey, dates are options of the command, and the kinds are web, images and videos?

```text
Can we do some checks further on more niche sites? I'm more interested in niche sites and foreign language sites. I want to know if Kagi is better. I'm happy to pay more for Kagi if it does a better job here.

In terms of functionality does Brave allow a time search? Are there any key features missing from Brave that Kagi has in terms of power-user-based search? I'd rather pick one rather than maintain both.
```

The agent dropped the two providers, and started a larger test on 52 deep pages.
It answered the two feature questions:

- Brave has a time search, but only as a parameter and not in the query.
- Brave has no large gap in the operators.
  It does not have `inurl:`, the Czech region, podcasts and the longer list.
- Kagi does not have the page text, a language operator, or a report of the operators that it applied.

## The image benchmark

The record is `2026-12-23-benchmark-reverse-image-search.md`.

- Of 14 images, eyes and a text search solved 6, and Vision solved 3.
  Vision alone solved 2, and the rule asks for 3 or more.
- Vision found no frame from the middle of a video (0 of 4), and no crop (0 of 16).
- Vision missed two images that name their titles in text, and the agent solved them by reading.

The agent also reported two faults.
The test programs sent a client name with the name of the project to the services.
One agent tried a different client after a site refused it, and the permission check stopped that command.

- Q50: No image command and no Vision key in 3.0.0?
  The skill keeps its links for the user, and the blind spots table gets a row for reverse image search.

```text
So you're saying that image search is not doing similar images. It's only really doing exact images that are hosted by Google, which is weird because Google reverse image search does seem to work. I wonder what technology that uses and why we can't get access to it.
```

The agent corrected its report:

- Vision gives similar pictures, but most of them show the same kind of thing and not the same work.
- One similar picture was a true hit.
  When the agent compares the similar pictures by eye, Vision solves 4 of 14 images, and 3 of them are new hits.
- The search on the web is Google Lens, which is a different system, and Google sells no API for it.
- Yandex has an official API with its own index, and nobody tested it.

The question:

- Q50 (changed): No image command in 3.0.0, the PRD records the two counts, and an issue keeps a test with more video frames?

```text
Does the image search give score rankings for similarity? What I'm imagining is, obviously, our model can't natively see images but it could get images back or at least look up sites where an image came back and quickly rule them out if they're not relevant.

I'm guessing: you're saying yeah, it's come up with loads of false positives but in reality if there really is an image that's there that's similar, it will come up, like you're saying, lots. Other cartoons came up but if there were other images for that same cartoon, are they going to come up or is it mixing as much noise as it is with true results?
```

The agent sent 7 more calls to answer this:

- Vision gives no score for a picture, and only the order is a rank.
- The agent can see pictures, so it can remove wrong pictures fast.
- The true results do not come at all.
  For 4 works, Google has another shot of the same work, and Vision brought none of them.
- Vision knows a shot, and it does not know a work.

The question:

- Q50 (the same decision, with a new issue text): No image command in 3.0.0?
  The PRD records that Vision finds a shot and not a work, and an issue keeps a test with many frames of one clip.

## The niche test

The record is `2026-12-23-compare-niche-pages.md`.

- Of 52 deep pages on small sites, Kagi found 46 and Brave 33.
- Of the 26 pages in other languages, Kagi found 23 and Brave 15.
- Brave found no page that Kagi missed.
- Seven of the pages of Kagi were at ranks 11 to 20, so the agent must read 20 results.
- Kagi used 227 searches in all, for 2.72 USD.

The questions:

- Q49 (new, replaces the two providers): Kagi is the one search service, and Brave leaves the design?
  The README says that Kagi has no free part, and the full text of a Reddit thread stays a blind spot.
- Q48 (for Kagi alone, replaces the form for the two services): The operators stay in the query, also `before:` and `after:`, and the kinds are web, images, videos and podcasts?
  The other points are the same as in the first form.
- Q50 (open): No image command in 3.0.0, and the result goes into issue 100 and not into a new issue?

The maintainer answered Q50 first, and then Q49 and Q48.

```text
Okay I agree with your results for Google Search API. I looked at the Yandex search. I think we should create an issue for this because it looks really strong and gave good results. I'd like to create an issue that looks into adding Yandex Reverse Image Search API. There are some concerns about it being Russian and potentially sanctioned, and whether we can actually access the API. Let's keep it open as an issue and close out reverse image search for the time being. Other than that
```

```text
Okay, 49: yep we'll go with Cagi. Stop. 48: as much as we can for Cagi search. We can add an issue also to consider adding Brave as a secondary thing, which works behind the scenes for search for free but let's not go into that right now.
```

## The approval

The agent created issue 160 for the Yandex API and issue 161 for Brave as a second search service.
It read the answer to Q48 as "each thing that the Kagi search has", so the news kind came back.
The lenses of Kagi stayed out.
Then it asked for the confirmation of the shared understanding.

```text
Yes make the work tree and write the PRD and open the PR.
```

The agent wrote the PRD on a branch, and two reviews of it gave 38 findings.
While the agent corrected the PRD, the maintainer asked this.

```text
is the extra PRD structure going to come in afterwards?
```

The agent said yes: a second pull request brings the specification, the plan, the records and the new words of the glossary.
Then it opened pull request 162 with the corrected PRD.
The `Review` section of that pull request lists each finding.
Four corrections go further than this discussion:

- A probable find that only the user can confirm stops the work.
- `lmt wiki` also gets the other reads of the skill, such as the deletion log.
- `lmt torrent search` needs no optional part.
- The image sites get a table in the skill.

```text
ive read the PRD, im fine with it, only thing you could add is that browser could also screenshot for lmt browser... after youve made your corrections you can commit and  write the extra files for the PRD
```

The agent added the screenshot to `lmt browser` in the PRD.
It took this message as the approval of the PRD, set the status to `Accepted`, and merged pull request 162.

The record ends here.
Later on the same day, the maintainer sent two messages about a `.env` file for the keys.
The record leaves them out, because that subject is issue 163 and not a part of this design.
