# Investigation Setup & File Structure

How to set up and manage investigation folders in the investigations directory.

---

## Detect or Set Up the Investigations Directory

All investigations live in a single directory. Each new search gets a subfolder.

**Detection:** Check if the current working directory is already an investigations workspace.
Look for any of these signs:

- Subfolders containing `search-log.md` files (existing investigations)
- A `CLAUDE.md` that mentions "investigations"

If any match, this is the investigations workspace — skip setup and proceed.

**First-time setup** (only if no workspace detected):

1. Ask the user: set up the investigations workspace in the current directory, or a different
   location?
2. Scaffold the workspace. Use the Write tool to create `CLAUDE.md` and `.gitignore` with
   the content below, then run the git commands:

   **`CLAUDE.md`** — must mention "investigations" so the detection check above finds it on
   future sessions:

   ```markdown
   # Lost Media Investigations

   This is a working directory for lost media investigations, managed by the
   `lost-media-search` skill. Each investigation gets its own subfolder containing a
   `search-log.md`, `leads.md`, `dead-ends.md`, and `downloads/` directory.

   The skill drives the full research methodology and file conventions — describe the lost
   media you're looking for and it will scaffold a new investigation folder and begin the
   search.
   ```

   **`.gitignore`** — large media files and Claude's local settings:

   ```gitignore
   # Large media files
   *.mp4
   *.avi
   *.mkv
   *.swf
   *.flv
   *.mov
   *.wmv
   *.webm
   *.m4v
   *.mpg
   *.mpeg
   *.wav
   *.flac
   *.aiff

   # Claude local settings (user-specific)
   .claude/settings.local.json

   # Node / OS
   node_modules/
   .DS_Store
   Thumbs.db
   desktop.ini
   ```

   Then initialize the workspace:

   ```bash
   # In the chosen directory, after CLAUDE.md and .gitignore exist:
   git init
   mkdir -p .claude
   echo '{}' > .claude/settings.json
   git add -A && git commit -m "Initialize investigations workspace"
   ```

3. Tell the user the workspace is ready and they can start describing their lost media

**Structure:**

```
lost-media-investigations/
├── .claude/
│   └── settings.local.json         # user-specific tool permissions
├── CLAUDE.md                       # project instructions for the skill
│
├── lupin-pepsi-commercial/         # investigation folder
│   ├── search-log.md              # every query, platform, result
│   ├── leads.md                   # active leads, evidence, timeline
│   ├── dead-ends.md               # what NOT to repeat
│   ├── contact-strategy.md        # who to contact, draft messages
│   ├── forum-post-draft.md        # community post draft
│   └── downloads/                 # downloaded files, screenshots
│       ├── pepsi01.jpg
│       └── pepsi02.jpg
│
├── her-teddy-bear/                # another investigation
│   ├── search-log.md
│   ├── leads.md
│   ├── dead-ends.md
│   ├── contact-strategy.md
│   └── downloads/
│
└── ...
```

**For every new search**, create a subfolder named after the subject (lowercase, hyphens, no
spaces — e.g., `irish-power-rangers-dub/`, `lost-nickelodeon-bumper-1997/`). Inside it:

## Standard Files

| File | Purpose | When to create |
|------|---------|----------------|
| **`search-log.md`** | Every query, platform, and result — the audit trail. Organized by search layer or phase, using tables: Source \| Query \| Result. This is the primary record of what was done. | Always — start at the beginning of the search |
| **`leads.md`** | Active leads with status and priority (HIGH/MEDIUM/LOW). Each lead gets a heading, description, current status, and recommended action. Include a "Confirmed Evidence" table and a timeline reconstruction at the bottom. | Always — update as leads are discovered |
| **`dead-ends.md`** | What NOT to repeat, with specific reasons. Opens with "Do NOT repeat these searches." Organized by source/platform, each entry explains exactly why it failed (domain blocked, wrong era, live-action not anime, etc.). | Always — prevents wasted effort across sessions |
| **`contact-strategy.md`** | Who to contact, in priority order. For each person: why they matter, contact info, a draft message, and any context for the approach (present as fan, mention specific detail to show homework). | When the search reaches Step 4 (Making Contact) |
| **`forum-post-draft.md`** | Draft community post to share findings. Plain text or markdown. Create a `.bbcode` version if the target forum uses BBCode. | When ready to engage a community |
| **`downloads/`** | Downloaded files, screenshots, archived HTML, audio clips, images. Subdirectories as needed (e.g., `downloads/cel-photos/`, `downloads/wayback-captures/`). | Always — store everything you find |

**All downloads go to `downloads/`.** When using tools that accept an output path
(`ytdlp_download_video`, `ytdlp_download_audio`, `ia_download`, `extract_frames`,
`take_screenshot`, etc.), always target `<investigation>/downloads/` or an appropriate
subdirectory within it. Never download to the system Downloads folder or temp directories —
files must stay with the investigation so they're preserved across sessions and linked to the
search log entries that reference them.

## Notes on Format

- **`search-log.md`** is the backbone. Use tables with columns like `Source | Query | Result`
  or `Platform | Query | Result`. Group by phase or search layer. Every search attempt goes
  here — including failures. When resuming in a future session, read this first to understand
  what's been done.
- **`leads.md`** separates signal from noise. Leads start as discoveries in the search log
  and get promoted here with analysis, context, and next steps. Include a timeline
  reconstruction at the bottom — chronological table of every known event related to the
  media. This builds up over time and often reveals gaps worth investigating.
- **`dead-ends.md`** is the most important file for efficiency. Be specific: not just "YouTube
  searched" but "YouTube `ルパン三世 CM ペプシ` — 20 results, all modern Pepsi NEX CMs, zero
  vintage." Future sessions should read this before planning any searches.
- Keep all files in markdown with tables where appropriate. Tables are scannable; prose
  paragraphs are not.

The goal is that anyone (including you in a future session) can open the folder and understand
exactly where the search stands, what's been tried, and what to do next.

---

## Resuming an Existing Investigation

When returning to an investigation that already has files, **read the investigation folder
before doing anything else.** The order matters:

1. **`dead-ends.md`** first — so you don't repeat failed approaches
2. **`search-log.md`** — to understand what's been done and how far each layer progressed
3. **`leads.md`** — to see active leads, their priority, and recommended next actions
4. **`contact-strategy.md`** (if it exists) — to check contact status and pending follow-ups

Then present the user with a brief status summary and your recommended next steps before
continuing the search.
