# Writing Forum Posts for Lost Media Communities

Guidelines for drafting posts to share findings on lost media forums (LMW, Reddit, etc.).

## Format

- Write in BBCode for forums (LMW, dedicated forums). Use markdown for Reddit.
- Keep tags simple — use `[b]` for section headers and `[url=...]` for links in BBCode.
- Avoid `[code]`, `[list]`/`[*]`, and other tags that render unpredictably across forum software. Use plain `- item` dashes for lists instead.
- Preview-proof: assume the forum's BBCode renderer is basic and may break on nested or unusual tags.
- Use plain hyphens (`-`) not em dashes (`—`) — em dashes can render incorrectly on some forum software and look out of place in casual forum posts.
- **Link every reference.** Every claim, source, video, or website you mention should have a clickable URL inline so readers can verify immediately. Don't make readers search for something you've already found — if you name it, link it.

### Platform-Specific Formatting

| Platform | Format | Notes |
|----------|--------|-------|
| **Lost Media Wiki forums** | BBCode | Keep posts focused on evidence. LMW has strict quality standards — posts that are too speculative or low-effort get removed |
| **Reddit r/lostmedia** | Markdown | Flair your post correctly (Searching, Partially Found, Found, etc.). Include a TL;DR at the top — Reddit users skim aggressively |
| **Reddit r/tipofmytongue** | Markdown | Must comment on your own post within 1 hour. Title must start with the media category in brackets: `[TOMT][Movie][1990s]` |
| **Discord (LMW, genre-specific)** | Plain text | Keep it short — Discord isn't for long-form posts. Link to a forum thread or wiki article for details |

## Content

- **Only include genuinely new findings.** Before drafting, re-read the original thread and cross-reference every finding against what has already been posted. If someone already shared a link, identified a URL, or mentioned a lead, don't repeat it. Go through each section of your draft and ask "would this be news to someone who has read the whole thread?"
- **Lead with findings.** The core of the post should be what you found — evidence, archived material, confirmed facts. This is what moves the search forward.
- **Mention that contact leads exist, but don't post private contact details.** If you've identified people connected to the media (crew, historians, archivists), say so and offer to share details by message/PM. Don't reproduce someone's private email, phone number, or personal profile on a public forum. That is a privacy issue and can burn the lead, because if a flood of strangers contacts them they're less likely to respond to anyone. The exception is a contact point that is already public and meant for inquiries (an official website, a public business email, a verified social account they use to take messages): in that case link to it rather than copying the details across, so readers go to the source and you aren't republishing anything. Keep anything not already public in your `contact-strategy.md` and reach out individually.
- **Suggestions for next steps are fine, but keep them brief.** A short mention of an untried archive or angle is helpful — just don't make it the focus of the post. The community knows how to search; your evidence is more valuable than your advice.
- **Keep it short.** Forum readers skim. One paragraph per finding, not three. Cut filler.
- **Don't include technical download instructions.** If getting to the evidence requires code or technical steps (e.g. extracting from Common Crawl WARC archives), just say what you found, that code was needed, and offer to share the results. Don't turn a forum post into a tutorial.

### References and Link Verification

- **Cite everything.** Every factual claim in the post should have a supporting link — archived pages, database entries, video timestamps, forum threads, catalog records, whatever backs it up. If you can't link to evidence for a claim, flag it as unverified rather than stating it as fact.
- **Inline links next to the claim, not in a list at the bottom.** Readers should be able to verify each point as they read, not hunt through a footnote section.
- **Prefer archived/permanent URLs.** Use Wayback Machine snapshots (`web.archive.org/web/...`) over live URLs for pages that may change or disappear. If you have both, link the archived version.
- **Verify every link before posting.** Open each URL and confirm it loads and shows what you say it shows. Dead links, paywalled pages, or links that don't support the claim undermine the whole post. Use `WebFetch` or `tavily_extract` to check — don't assume a URL still works because it worked during research.
- **For video evidence, include timestamps.** Link to the video with a timestamp parameter (e.g. `&t=54s` for YouTube) so readers go straight to the relevant moment.
- **If a source is behind a login or paywall**, say so and describe what it contains. Don't link to something readers can't access without explanation.

### What to Include (Checklist)

1. **One-sentence summary** of what you found (or what you're looking for, if starting a new thread)
2. **Key evidence** — links, screenshots, archived URLs, with brief context for each
3. **Contact leads.** Mention that you've identified people connected to the media and
   offer to share details by message. Don't post private contact info publicly; if a
   contact point is already public, link to it instead of copying it out.
4. **What's been ruled out** — brief note on major dead ends so others don't repeat them
5. **Specific ask** — what help do you need? "Can anyone access [archive]?" is better than "any info appreciated"

### What NOT to Include

- Your full search methodology or play-by-play of what you tried
- **Private contact details for real people.** No private email addresses, phone numbers,
  or personal contact info in public posts. Mention you have leads and offer to share by
  message. If a contact point is already publicly listed for inquiries, link to it rather
  than copying the details into your post.
- Speculation without evidence ("I think it might be...")
- Information already posted in the thread
- Technical instructions for tools or scripts
- Lengthy background on the media that's already in the OP or wiki article

## Tone

- Write as a fellow researcher contributing to the search, not as an authority.
- Be direct about what is confirmed vs. what needs verification.
- Don't oversell partial finds — if you recovered a later version but not the original, say so clearly.
- Thank the community and prior searchers if building on their work.
- Stay neutral on disputes — if there's disagreement about authenticity or details, present evidence and let it speak.
- **Don't start with a bold title or header.** Real forum replies don't open with `[b]Update — New Findings[/b]` or `**Key Discovery**`. That's an AI tell. Just start talking — lead with your first finding or a casual sentence. If you're writing a new thread (not a reply), the thread title handles the headline; the body doesn't need one.
- **Sound like a person, not a bot.** Avoid phrases like "I analyzed," "I extracted frames,"
  "I processed the video," or "after systematic examination." These read as AI-generated and
  will get the post dismissed or removed. Instead, describe what you *saw* and *found*: "the
  split-screen credits are visible after the second episode," "there's a promo at 0:54," "the
  credits only show promos for other shows." You watched the tape and checked the credits —
  say it that way. Frame your work as watching, checking, going through, and looking at things,
  not analyzing, extracting, or processing them.

## Examples

### Good Post (LMW Forum — Contributing to Existing Thread)

```
Found two things that might move this forward:

1. The segment director was [b]James Harlow[/b]. His archived resume
(https://web.archive.org/web/2004/jamesharlow.com/resume.html) confirms he directed
bumpers for the network in 1996-1998, which matches the timeframe. I've found current
contact info for him, so DM me if you'd like to coordinate on reaching out.

2. Internet Archive has a partial capture of the network's old site with a promo schedule
from Feb 1997: [url=https://web.archive.org/web/19970215/network.com/schedule]link[/url].
The bumper isn't directly listed but three shows from that block are, which narrows the
air date to late Jan or early Feb 1997.

[b]Dead ends:[/b] The YouTube channel "90sNetworkBumpers" doesn't have it. I went through
all 340 videos. The Paley Center catalog has no holdings for this network's interstitials.

[b]Next step:[/b] I'm planning to reach out to Harlow. If anyone has VHS recordings of
this network from early 1997, that would also help narrow it down.
```

### Bad Post (Same Scenario)

```
Hey everyone, I've been doing a lot of research on this one. I started by searching
Google for the bumper using different keywords, then I tried YouTube, then I looked at
the Internet Archive. Google didn't have much but I found some interesting stuff on the
Wayback Machine.

I think the director might have been someone named James Harlow but I'm not 100% sure.
There might be some footage somewhere on the Internet Archive but I couldn't find the
exact bumper.

Has anyone tried looking on YouTube? There are some channels that upload old bumpers.
Also maybe someone could check the Paley Center?

Any help appreciated!
```

**Why this is bad:** Restates search process instead of findings. Hedges on everything.
Suggests approaches others have already tried. No links. No actionable next steps. Wastes
the reader's time.

### Good Post (Reddit r/lostmedia — New Thread)

```
**[Searching] 1997 network bumper featuring animated cityscape, director identified,
air date narrowed**

**TL;DR:** Looking for a specific network bumper from early 1997. Found the likely
director and an archived promo schedule that narrows the air date. Planning to reach
out to crew and looking for VHS recordings from that period.

**What I know:**
- Aired late Jan or early Feb 1997 on [network]
- Featured an animated cityscape that transitioned into the network logo
- Director identified via [archived resume](https://web.archive.org/web/2004/jamesharlow.com/resume.html), which lists network bumpers 1996-1998

**Evidence found:**
- [Archived promo schedule (Feb 1997)](https://web.archive.org/web/19970215/network.com/schedule) confirms the programming block

**Ruled out:**
- YouTube (checked "90sNetworkBumpers" channel, all 340 videos, not there)
- Paley Center (no holdings for this network's interstitials)

**What would help:** Anyone with VHS recordings of this network from early 1997.
I have contact info for a crew member, so DM me if you want to coordinate outreach.
```

## Handling Responses

- **If someone disputes your findings:** Respond with evidence, not defensiveness. "Here's the archived page that shows X" is more effective than arguing.
- **If someone has already found what you posted:** Thank them, acknowledge the overlap, and focus on what's genuinely new in your research.
- **If there's no response:** Don't bump repeatedly. One follow-up after a week is fine. If the community isn't engaged, the evidence may not be strong enough yet — go find more before posting again.
- **If someone asks for your raw data:** Share it. The point is finding the media, not getting credit.
