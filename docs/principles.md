# The principles

These eight principles are the opinions of this product on what the skill and the toolkit hold, and on tools, keys and risk.
Read this file before you propose a command, a tool or a key.
Read it also before you propose a rule for the skill or a change of the method.

## 1. Lasting knowledge

The skill holds knowledge of lost media search that stays true with a better model.
It corrects no weakness of a model or of a harness.

- **The reason.**
  Models and harnesses improve all the time, and a text that corrects one of them becomes wrong and holds the agent back.
- **The test for a sentence.**
  Is it still true and useful with a better model?
- **An example.**
  To permit subagents in an investigation is correct, because each good agent can use that permission.
  To tell an agent how to use its subagents is not correct, because the agent and its harness know that better.

`docs/skill.md` holds the detailed rules for the text.

## 2. An opinion needs evidence

An opinion on how an agent works needs evidence that agents fail without it.
The evidence is a real investigation or an acceptance run.

- **The reason.**
  A rule with no evidence costs attention in each investigation, and nobody can tell later if it is still necessary.
  So the pull request gives the evidence, and a later review can remove the text when the evidence is no longer true.
- **A new tool.**
  It gets its defaults for an agent that works as a power user, from a test with a record.
- **The start is simple.**
  Keep the plugin simple until there is evidence for more.

## 3. What `lmt` is

`lmt` is the one interface of the plugin to outside services.
A command wraps a service, and its code holds the pace, the limits, the traps, the key and the best settings for lost media.

- The agent does not write its own code against the API of a service.
  When the skill needs a service again and again, `lmt` gets a command.
- The agent writes its own code for a job that is new each time.
- The agent uses a good command-line tool of other people directly, such as `yt-dlp`, `ffmpeg` and `ia`.
- Code of the skill that is long or has edge cases is a command, and not a script file.
- `lmt` gives what a harness does not have, and it does not take the place of a tool of the harness.
- The plugin has no MCP server.
  An agent runs a command quickly, and it can use the output in its own code.

The interface of a command:

- **An option uses a documented interface.**
  An option sends only what the service documents.
  A thing that works, but that the service does not document, can be in the help in plain words.
- **The one exception for a community site.**
  The readers of three community sites use the interface that the pages of the site use, because the site documents no other.
  The sites are the forum of the Lost Media Wiki, the Discussions and the article comments of Fandom, and Reddit.
  A live test for each route shows when the site changes it.
  The reader of Reddit takes the pages only from their captures in the Wayback Machine.
  These sites are too important for a search for lost media to leave out.
  The exception is for the named sites only, and `lmt` gets no general scraper.
- **An option or syntax.**
  A filter for the full request is an option.
  A thing that applies to one word of a query is syntax in the text of the query.
- **The help is complete alone.**
  An agent that reads only `--help` can use each function of the command.
- **One form.**
  The same thing has the same name and the same form in each command.
- **A message at the moment of use.**
  A message of a command can apply a rule of the skill at the time and the place where the agent needs it.
  It is a teaching tool that keeps the agent on the method, and it does not replace the skill.
  `lmt` has a small set of these messages, each one selected with care, for a moment where the agent needs the reminder.

The questions for a new need, in this order:

1. Does the harness have it?
   Then the skill uses the tool of the harness.
2. Does a good command-line tool have it?
   Then the skill uses that tool directly.
3. Does the skill need it again and again?
   Then `lmt` gets a command, and if not, the agent writes its own code.

`docs/toolkit.md` tells how the toolkit works.

## 4. Tools of other people

Such a tool is official, or a very large community maintains it.
"Official" means that the owner of the service or of the format makes the tool.

- **The reason.**
  A small project can stop at any time, and the user then has a broken plugin that we cannot repair.
- **The one exception** is WerZatSong, and `docs/skill.md` gives it.
- **The plugin is independent.**
  It needs no other plugin and no other skill.
  A good idea from elsewhere becomes text of our own skill.

## 5. Keys

A key is optional, easy to make, and free or of a small clear cost.
It adds a function, and nothing breaks without it.

- **The reason.**
  Each key is work for the user before the first search, so the plugin asks for few keys.
- **The value** comes from an environment variable or from one `.env` file in the home folder of the user.
  The toolkit reads no `.env` file in an investigation folder or a checkout, because such a folder can go to another person with the keys in it.
- **The user knows the price.**
  `lmt doctor` and the README must say what each key adds, and the README must also say what it costs.

`docs/model-service.md` tells how the toolkit uses the Gemini key, and `docs/search.md` tells how it uses the Kagi key.

## 6. Low friction

One alignment, one approval, and then the agent works alone.

- **The reason.**
  An investigation has many steps, and an agent that waits for an answer does no work.
- **The set-up** has the same rule: few accounts, and no cookie file where possible.

## 7. Risk

The user is responsible for what they approve, so the brief says it in plain words.
No approval changes the three hard lines:

- The agent does not try a captcha.
- The agent does not sign in.
- The agent does not give a false client name.

A user can sign in by hand, and the agent then reads only the sites that the brief names.

- **The reason.**
  The account, the network address and the name in a message belong to the user, and the user has the damage when a site objects.

`SKILL.md` holds the rules for the agent.

## 8. Blind spots are named

The skill and each report say which places the agent cannot read.

- **The reason.**
  "Not found" is true only for the places that somebody examined.
  A user who knows the other places can look there, or can ask a person who has access.

`sources/blind-spots.md` in the skill folder holds the table of these places.
