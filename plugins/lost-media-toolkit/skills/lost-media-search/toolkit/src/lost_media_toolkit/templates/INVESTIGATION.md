# $title

<!-- Keep each heading, also of an empty section, and each line of the state, because a later session looks for them. -->

## State

- Skill: lost-media-search
- Status of the media: not known yet
- State of the investigation: intake
- Last session: $date
- Next step: read the material of the user, and ask a witness the first questions
- Total of the downloads: 0 MB, with no limit yet
- Reason of the stop:

<!-- The state of the investigation is one of these: intake, approved, working, waiting for the user, stopped.
It is intake until the user approves the brief.
A task for one step, such as one page to read, needs no brief, and a request to find media is no such task.
It is working, and at its end it is stopped or waiting for the user.

The total of the downloads stands next to the limit of the brief, such as 640 MB of 2 GB.
A note can follow the limit.
It counts each byte of a media file from the network, also of a stream.
It also counts each sample that ffmpeg or yt-dlp reads from a remote file.
Update it after each one. Above the limit, write the true total, and an entry for the user.

The reason of the stop is empty while the work continues. At a stop with a brief, it is one of these four:
- the full target is found and the find passed its checks
- the depth is done
- each open step of the depth needs the user
- only the user can confirm a probable find of the full target
With the second or the third reason, no avenue of the depth is open or working.
Each one is done or left out, or it needs the user and names its entry.
Also no open lead has a step of the depth that you can do alone.
Before the stop, wait for each job that you started, and read its result.
Then run lmt check-stop: it names what in this file does not agree with the stop. -->

## Brief

<!-- The alignment comes first, in one message.
It gives the avenues with their needs, the work of other people and the blind spots with their steps.
It asks for the approvals, the cost limit and the depth.
After the answers, write each part of the brief.
Then send the user one message with the full text of each part, and ask for the approval.
An answer at the alignment is not the approval.
Write the date of the approval here, and start no work of the plan before it. -->

### Target

<!-- What the media is, its class, its status word, its era and its search maturity. -->

### Depth

<!-- One of: plan only, plan and leads, all avenues. -->

### Cost limit

<!-- One line: the limit in USD, after you set it with lmt cost limit. -->

### Stop rule

After the approval, the agent stops for four reasons only.
The full target is found and the find passed its checks, or the depth is done.
Each open step of the depth needs the user, or only the user can confirm a probable find of the full target.
A lead that needs a message or an approval does not stop the work while the agent can do a step of the depth alone.

### Standing approvals

The user is responsible for what they approve here.

<!-- Each approval with its limit, or "none". -->

### Plan

<!-- The avenues in their order, by number, each with the reference files that it uses. -->

### Known facts

<!-- Each fact, with its source, and with the mark of the witness: sure, probably or a guess. -->

### What other people tried

<!-- The research that exists, with links. -->

## Forms of the target

<!-- Write one line for each form, and add each new form that a result gives:
- <form> | <title, wrong spelling, original script, romanization, name, line of dialogue or description> | <language> | <source>
-->

## Avenues

<!-- No avenue is done while its line names a part that you did not measure or read, or must try again.
An avenue has only the five states of the form.
With a part that is not done, its state is "working". When only the user can do the part, its state is "needs the user".
When only a blind spot is left, its state is "done", and the section "Dead ends" holds the blind spot.
The avenue of the directories is done only when you opened the lists that fit, and the search log has a line for each one.
The line of the avenue names the sources that you looked at, and tells which ones you added to the plan.
Write one line for each avenue, and update its state when you worked on it:
- A<n> | <high, medium or low> | <open, working, done, needs the user or left out> | <the way to look, with its method> | <the need, with U<n> when the avenue waits for the user, or none> | <the next action, or the reason of the end>
-->

## For the user

<!-- Write each step that needs the user, also for each blind spot that matters, and continue with the other avenues.
A possible breakthrough is evidence that a named person or place has the target or new information about it.
Start the text of its heading with "Possible breakthrough:", put the entry first in this section, and continue.
A page that refuses a script is a step for the user only after the other routes.
Each step has this form, with its lines:
### U<n>: <what the user does>

- For: <the avenue, the lead or the blind spot>
- Tried: <for a page or a search, each route that you tried with its result: a plain request, an API, an archived copy, a browser>
- Ready: <the link, the exact words, the path of the draft, the file list or the size>
- Give back: <what the user gives to you>
- State: <open, done or refused> on <date>
-->

## Dead ends

<!-- Each dead end and each blind spot that stays, with its exact method. Read this section first when you resume. -->

## Leads

<!-- Each open lead, with its priority and its next action. -->

## Findings

<!-- Write each finding, also when there is no brief:
### F<n>: <what you found>

- Method: <tool> > <exact input> > <source address or record>
- Reasoning: <how it connects to the target, when that is not obvious>
- Confidence: <high, medium or low>
-->

## Contacts

<!-- Write one line for each contact: its state, the next date and the path of its record.
The record is one file for each contact, contacts/<slug>.md, and the draft of a message has no other file.
It has the sections Why, Channel, Messages, Replies and Next.
Messages holds the exact text, with "draft, not approved, not sent" until the user approves it. -->

## Timeline

<!-- The dated events of the media itself. -->
