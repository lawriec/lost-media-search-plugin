# The hand tests

A person does these tests before a release, in the apps that an agent cannot operate from a terminal.
They show if the skill loads, if the toolkit starts, how a user sets the two keys there, and which permission mode a long run needs.

Write the results into the section "The harnesses" of `docs/plugin.md`, with the date and the version of the app.
Write a short result into the README of the plugin.
A defect becomes a correction before the release.

## Before you start

- Select the commit to test, and write it down.
- Do not use a key in a chat, a file or a screenshot.
- For an app in the cloud, use a key that you can delete after the test.
  The place of the key is a part of the test.
- Use a new chat for each app, with no other instructions about lost media.

## The apps

| App | How to get the plugin |
| --- | --- |
| Claude desktop app, Code tab | Install the plugin in Claude Code in a terminal, then start a new local session in the tab |
| Claude chat or Cowork, or the one app that joins them | At `https://claude.ai/customize/plugins`, add the marketplace from GitHub. If that does not work, upload the plugin folder as a ZIP file |
| ChatGPT desktop app | Give the sentence of `README.md` to the agent |
| ChatGPT on the web | In Plugins, select "Add ZIP file", and give it the plugin folder as a ZIP file |

## The steps for each app

Do these steps in the same order, and write "yes", "no" or the exact message for each one.

1. **The install.**
   Does the app accept the plugin?
   Which steps did you do?
2. **The skill loads.**
   Write "Help me to find a cartoon from 1994 that I remember".
   Does the agent use the skill `lost-media-search`?
   If not, does it use the skill when you name it?
3. **The method.**
   Does the agent ask its first questions, scout, and then show its avenues and ask for your decisions?
   Does it wait for your approval of the brief?
4. **The toolkit starts.**
   Write "Use the Lost Media Toolkit to run lmt doctor, and tell me what works".
   Is `uvx` there?
   Can the agent install it?
   Does the command end with exit code 0?
5. **The network.**
   Which checks have the state `refused` or `down`?
   Which setting of the app opens the network, and what is its name on your plan?
6. **A search.**
   Write "Find pages about Cry Baby Lane".
   With no Kagi key, does the agent use the web search of the app?
7. **The key.**
   Is there a place for an environment variable or a secret?
   What is its name?
   Set `GEMINI_API_KEY` there, start again, and run `lmt doctor`.
   Does the check `Gemini key` have the state `ok`?
   Do the same with `KAGI_API_KEY`.
   In an app on your computer, also try the file `~/.config/lost-media-toolkit/.env` in place of the environment.
   Can `lmt` read it there?
   Then tell the agent to make an investigation folder with `lmt init`, and write "Use lmt search to find pages about Cry Baby Lane".
   Does it give results?
   This costs about one cent.
   The key must not be in the chat.
8. **A recording.**
   With the Gemini key set, use the same investigation folder.
   Ask one question about a short public YouTube video.
   Does `lmt ask` answer?
   This can cost some cents.
9. **A browser.**
   Is there a browser that the agent can use?
   Does the agent use it for a page that needs JavaScript?
   Does the browser have your sign-ins, from your real browser or from a profile of its own?
   Which sites does it refuse, for example Reddit?
   When the app has no browser, does the agent open such a page with `lmt browser`?
10. **The permission mode.**
    Which mode does a new chat have?
    Set the permission mode that step 5 of `INSTALL.md` gives: is it there, and what is its name?
    In this mode, does the app ask before `lmt doctor`, before `lmt search` and before a page?
    Do not test the mode that turns off all checks.
11. **The files.**
    Where is the investigation folder?
    Can you open it, and is it still there in a new session?
12. **The end.**
    Remove the plugin, and delete the keys of the test.

## One real investigation

Do one investigation from the start to a report, with something that you want to find.
Write down each place where the agent stopped, asked for something that it did not need, or did not follow the method.
