# 2026-12-24: the design discussion of PRD 0004

The record of the discussion between the maintainer and the design session, an agent.
The words of the maintainer are word for word, from dictation.
The questions of the agent are shorter here than in the session.
[PRD 0004](../prd.md) holds the decisions that are in force.

## The start: the open issues

The maintainer went through the 28 open issues and gave this view.

- Do: #217, #210, #209, #208, #207, #201, #200, #199, #198, #196, #195, #194, #193, #191, #190, #189, #188 and #187.
- On #217: "We're going to say that we wouldn't usually have particular scripts to do scraping or bypassing of features but there are particular websites that are particularly important to allow a user to hook into a lost media search."
- On #208: "This is a nice pattern where certain bits of behaviour that we want, that are written in the skill, can be reinforced at the right time when the right LMT commands are called."
- On #195: "we should take into account extra techniques that we might not have thought of there".
- On the releases: "We can do a few version bumps here if you think it's better off like that."
- #212 "has been done.
  It just wasn't closed."
- #192 "can be deleted.
  I'm fine with how it's behaving."
- Close #161, #159 and #158.
  Close #140: "The answer is no."
- #160: close it, and "put in the README a section on acknowledging that reverse image search doesn't currently work".
- The README must say that a VPN keeps the address of the user from the torrent peers.
- #157: "a bit open-ended", is anything worth a look there?
- #142 and #123 stay open.
- On the sessions of the build: "This session will stay in Fable and those other sessions will be in Opus High."
- On the build: "I'll then just get you to work autonomously through all of the work and only stop if there's a major blocker.
  Then just come back to me at the end with anything I need to know, anything open that I need to decide, or anything that I should know about what happened during the build."

## The facts that the session found first

- Pull request #214 did the work of #212.
- From the computer of the maintainer, with no VPN, a plain request with the client name `lost-media-toolkit/3.1.0` read the forum of the Lost Media Wiki, also a page that the Wayback Machine does not have.
  The Discussions interface of the Lost Media Archive gave JSON to a plain request.
  Reddit refused curl and the toolkit name.
- A worktree held uncommitted work for #187, #188, #190 and `lmt doctor --only`.
  It is now the commit `b0221c6` of the branch `feat/small-lmt-corrections`.
- The README already said in its VPN table that a VPN hides the address from torrent peers.
- The search log of the investigation folder `lost-spongebob-closing-logo` had no line, and its ledger had 7 lines.

Two agents then did the research of the two other records in this folder.

## The questions and the answers

| # | The question, with the recommended answer | The answer of the maintainer |
| --- | --- | --- |
| Q1 | The three hard lines of principle 7 stay with no exception. For Reddit, the build tests only true routes | "Yes I think I agree." |
| Q2 | Each reader accepts only its tested sites. The Fandom reader accepts each wiki of Fandom | Agreed, with the answer to Q3 |
| Q3 | `lmt forum search`, `list` and `thread`, and `lmt wiki comments` | "Yes and I guess it just auto-detects via the URL and blocks things that aren't right." |
| Q4 | The build uses the uncommitted work | "Yes." |
| Q5 | `search-log.jsonl` is the one log, `lmt log` prints it, `lmt log add` adds a step, and `lmt check-stop` prints a summary | "Yes." |
| Q6 | #189 is a hard break in version 4.0.0, and the form that most commands use wins | "Yes that's fine." |
| Q7 | Two releases, 3.2.0 and 4.0.0. No agent merges into `main`: at the end the maintainer approves three pull requests, and the agent then makes the two releases. At most four build sessions at the same time | "Yes. I guess that's fine." |
| Q8 | The research for #195 has six more techniques, and the build selects the technique alone | "Yeah that's fine." |
| Q9 | Chromium windows open on the screen of the maintainer during the build | "Yes that's fine." |
| Q10 | At most 2 USD of Kagi and 2 USD of Gemini. The short acceptance scenarios run one time in Claude Code | "Yes that's fine." |
| Q11 | The README texts for the VPN and for a search by picture | "Yes that's fine. Make it shorter and just say: we don't need to list other things. We just say: we've tested various ones. Yandex is the only good one and we won't use it right now for reasons." |
| Q12 | Close #212, #192, #161, #159, #158 and #140. #160 closes with the README text | "Yes." |
| Q13 | Seven messages for #208 | After an explanation: "Yeah 13 looks good." Then: "Maybe we drop 3 then. 4, I'm fine with keeping." |
| Q14 | No filters for `lmt torrent search` | "Fine that's fine." |
| Q15 | #200: titles from a file for `lmt wiki page`, and no other change | After an explanation: "Okay 15 is fine." |
| Q16 | The glossary gets "thread", "post" and "board" | "3 new looks good." |
| Q17 | Tests with saved pages, live tests, checks in `lmt doctor`, and a weekly run of the live tests | "Yes." |
| Q18 | Build the readers although the terms of the sites forbid automated collection, with a slow pace and plain words on the risk | "Yes." |
| Q19 | Principle 3 gets one written exception for the named community sites | "Yes." |
| Q20 | Reddit: no live reader, the capture from the Wayback Machine, and Arctic Shift only if it answers | "These are all a bit more unofficial, loose bits, these scrapings. We're not working against an API here so these are exceptions but they're important exceptions." Then: "yeah it's fine if there is no true route even through Arctic Shift, only through the Wayback. We should document that the Reddit access is only via the Wayback." |
| Q21 | #157 closes with the release, with a comment that answers each of its questions | "Yes." |
| Q22 | The correction of `lmt browser` for an unknown check page goes into the package of #198 | "Yes." |
| Q23 | The names `lmt forum`, `lmt wiki comments`, `lmt log`, `lmt compare`, `lmt sheet` and `lmt text` | "23, yes." |
| Q24 | The specification decides the details of #196, #199, #201, #207 and #209 | "24, yes." |
| Q25 | The build stops for the maintainer only for four things: money above a limit, a step that needs the hands of the maintainer, the limit of the plan of the maintainer, and a decision of the session that the build shows to be wrong and that stops each package. Each other point goes onto the list for the end | "25, yes." |
| Q26 | The glossary gets "community site", "search log", "copy" and "shared part" | "26, yes." |
| Q27 | The search of the three sites | See below |
| Q28 | The search log at a stop | See below |
| Q29 | `lmt forum search` sends one paid request for each site | "Question 29: yes and yes, go." |

## The scope of the readers

After the first round, the maintainer said:

"For each of the three wikis/lost media sites that we're writing parsers for, we should make them fairly not too general, but enough that you can search through them and read individual pages and comments if we can.
Basically a nice general ecosystem that an agent can explore through, and tests to make sure that those don't break over time."

This gave the subcommands of Q3, the comments of an article, and the tests of Q17.

## The conditions of the messages

The maintainer asked if the messages come from the earlier searches, and said:

"Basically we're just trying to inject prompts into poor behaviour.
I assume you won't just generically do it.
For example in 'a job still runs,' you'll only print that when a job is actually running.
Same for 'a lead that nobody owns.'"

The session answered that each message has a condition.
It also said that `lmt` cannot see a job of the agent, and that the condition of "a job still runs" is a file that is newer than the record.
The maintainer then dropped that message.

## The search of the three sites

The session proposed the search of Fandom for the Lost Media Archive, and a line with `lmt search --site` for the forum and for Reddit, because a paid call must not hide in another command.
The maintainer said:

"For these forums ones are we going to allow searching as well?
I don't know if that's going to be too much in terms of abuse of the system but it'd be useful for us to explore if there are any other investigations currently going for something we're looking for."

"If the Lost Media Wiki comes up via search as well, or the Lost Media Archive comes up via search, then maybe we should just use our Kagi for the search for that as well.
But it's just exposed.
We could just have a shorthand command, which is like `forum search`, and bakes in each of those URLs and searches like that, or something like that, and gives those results with the site-only results."

The session then ran four searches with `lmt search` for the words `spongebob closing logo`, for 0.048 USD.

| The limit of the search | Results | What came |
| --- | --- | --- |
| `--site forums.lostmediawiki.com` | 23 | The correct thread, 9440, was the first result |
| `--site lostmediaarchive.fandom.com/f`, with the word `spongebob` | 23 | The thread pages `/f/p/<id>` are in the index |
| `--site reddit.com/r/lostmedia` | 28 | Thread addresses |
| The three sites and `lostmediawiki.com` in one request | 29 | 4 from the forum, 9 from Fandom and 7 from Reddit in the first 20 |

This gave the decision of Q29: `lmt forum search` is a short form of `lmt search`, with one request for each site.

## The search log at a stop

The session read one sentence of the maintainer as "no general reminder at a stop", and asked.
The maintainer said:

"28, I meant the opposite.
I do want that generic reminder.
I think it's good.
When you write `check stop`, you would have that put in as a reminder: once you finish the investigation, compare the audit log and check if you need to update the investigation."

The glossary word for the audit log is "search log".

## The other points

- "Your home address" in Q1 means the network address of the internet connection of the maintainer.
  Reddit can block an address that breaks its rules.
- The session wrote "examined" and not "tested" in the README text of Q11, because the project measured one service and read about the others.
- The entry "recreation" of the glossary no longer uses the word "copy".
- The maintainer approves the pull request of the PRD before the build starts: "Once that's done let me know and then I'll approve it."
- On 2026-12-24, the session closed #212 as done, and #192, #161, #159, #158 and #140 as not planned.
