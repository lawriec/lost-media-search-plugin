# Preservation & Restoration

Time is not kind to creation. Just because something isn't lost now doesn't mean it won't be
in the future. This reference covers how to preserve found media, restore damaged media, and
navigate the ethics of preservation.

Read this when the user has found something and wants to preserve it, needs restoration
guidance, or is asking about renegade preservation methods.

---

## Why Preserve?

It doesn't take a lot to start. You probably have at least one thing somewhere that isn't
available online — a VHS tape, a sticker sheet, a menu from a restaurant that closed, a CD
nobody else seems to have. Scan it, photograph it, digitize it. It's small work, but someone
out there appreciates it. After all, who else is going to scan the menu to Soviet Russia's
first McDonald's?

Some of the greatest feats of preservation have been done by hobbyists. A scan of a 35mm print
of *Song of the South* was done by hobbyists, and right now it's the highest quality copy of
the film available outside of the Disney Archives.

---

## Digitizing Different Media

Every medium has its own way of being preserved:

### Books & Print

- Best done with a **proper book scanner** that doesn't damage the spine.
- Without one, scan each page on a **flatbed scanner** (one by one).
- As a last resort, **transcribe by hand** — slow but effective.
- If you can't do it yourself, send it to someone who can scan it for you.

### Film

- Requires a **film scanner** or projector setup to transfer to digital.
- Different **sizes, color processes, and materials** all affect the approach.
- **Eastman Kodak** prints are notorious for **fading to red** — if you've seen old family photos
  with a heavy red cast, it's almost certainly Eastman color process. Sometimes the fade is so
  severe it cannot be reversed, and restorers choose to convert the film to black and white
  rather than have the red be distracting.
- Different formats and formulas mean different restoration approaches.

### Tape (VHS, Betamax, etc.)

- Need a **tape player** and a way to **transfer the signal** to your computer.
- Methods range widely: a VCR with a cheap capture card on one end, to using gold-plated
  composite cables on the other. Everyone has their preferred method.
- Tapes can have a **wild variety** in how they decay or how they were recorded, so restoration
  depends heavily on how they were transferred digitally.

### Laserdisc

- The gold standard for transfer is the **Domesday Duplicator** — a device that captures the
  **RF signal directly from the player**, making it the most pure way of transfer. There's an
  entire community and method built around this approach.
- The Domesday Duplicator can also be used with VHS, though there are many other methods people
  prefer for tape.

### Ephemera (Menus, Packaging, Stickers, Coupons)

- Use a **flatbed scanner and printer** combo.
- These small-scale preservation acts matter more than you think.

---

## Where to Upload

Where you put things after transferring them matters for long-term survival:

### Scans & Images

- **Flickr** — Popular for menus, food packaging, old coupons, stickers.
- **Internet Archive** — The most reliable long-term host.

### Audio Recordings

- **Internet Archive** is the best choice, especially for copyrighted content. You'll have a
  far better chance of your upload surviving on IA than on YouTube if it's copyrighted.
- YouTube is fine for non-copyrighted content or if you're willing to risk a takedown.
- You could even make your own website to host material.

### Video

- **Internet Archive** — Best for long-term survival and copyrighted content.
- **YouTube** — Wider audience but copyrighted content gets taken down more readily.
- **MySpleen** — A private torrent tracker filled with VHS transfers and film scans by
  collectors. **Invitation only.** If you can get access, it's a goldmine for both **uploading
  and searching** — many already-preserved transfers of rare and obscure content live here that
  can't be found on public platforms. It's both a preservation destination and a search
  location.

**General principle:** Internet Archive gives uploads the best chance of surviving long-term.

---

## Proactive Archiving

When a YouTube channel, website, or platform announces it will shut down or delete content,
the window between announcement and deletion is the best time to preserve material. Act
immediately:

1. **Download videos** using yt-dlp before the channel is deleted
2. **Save metadata** via Filmot's channel page (`filmot.com/channel/<id>`) — this preserves
   titles, upload dates, and descriptions even after deletion
3. **Archive pages** via the Wayback Machine's Save Page Now API (`save_url` tool) to capture
   the current state of the content
4. **Upload preserved content** to Internet Archive for long-term storage

This is distinct from recovery (finding content after it's gone) — proactive archiving
prevents loss in the first place.

---

## Restoration

Once transferred to digital, media often shows its age: color fading, dirt, hairs, scratches
on film; signal degradation and noise on tape; hiss and interference on audio.

Be warned: restoration is a **very time-consuming hobby**. Restoring film can take hours just
for a few minutes of footage. In many cases, people clean each frame one-by-one, removing
specks of dirt, hairs, and damage caused by time. However, it can be extremely rewarding —
the effects of a proper restoration are often underrated.

### Sometimes Don't Restore

A tape capture that looks fine doesn't need restoration. It's better to let something be as it
is than to do something unnecessary to it. Some people even prefer having the damage as an
aesthetic — a type of look some call "grindhouse." In the end, it's up to the restorer to
decide how much to keep or remove.

### Video Restoration Software

| Software | Notes |
|----------|-------|
| **AviSynth** | Script-based, used with VirtualDub. You write AviSynth scripts to code your own restoration program for your specific transfer. Powerful but has a learning curve. |
| **VirtualDub** | Often paired with AviSynth. |
| **Adobe After Effects** | Professional compositing tool, good for frame-by-frame work. |
| **Adobe Premiere** | Video editor with color correction and cleanup tools. |
| **DaVinci Resolve** | Free professional-grade color correction and editing. |
| **Phoenix Finish** | Specialized film restoration tool. |
| **PF Clean** | Dedicated to removing dirt, scratches, and artifacts from film. |
| **Adobe Photoshop** | For frame-by-frame cleanup of individual frames. |
| **chaINNer** | Node-based upscaling framework — supports ESRGAN and many other AI upscaling models. |
| **Topaz Gigapixel AI** / **Topaz Video AI** | AI-powered image and video upscaling (by Topaz Labs). |

### Audio Restoration Software

| Software | Notes |
|----------|-------|
| **Izotope Audio Editor** | Has a **Spectral De-Noise** filter — removes noise on a variable scale where quieter areas get more noise reduction than louder ones. This reduces the risk of removing detail from the actual recording. |
| **Audacity** | Free, open source, widely used. Good for basic noise removal and editing. |
| **Adobe Audition** | Professional audio editing and restoration. |
| **UVR 5** | Audio source separation tool. |

### Audio Restoration Wisdom

Something to take to heart: **not all noise is bad.**

Every tape and acetate recording has noise — that's the nature of the medium it was recorded to.
When you remove noise, you're usually quieting high frequencies on the audio signal. But removing
those high frequencies also removes **high-frequency details in the actual recording.**

- Removing *some* noise is fine — lower it as a distraction.
- But be careful not to destroy detail in the process.
- Try and consider that noise is part of the recording's character.
- **Spectral De-Noise** (in Izotope Audio Editor) is the smartest approach because it applies
  variable reduction — more in quiet sections, less in loud ones — preserving the recording's
  higher frequency details where they matter most.

---

## Watermarking Ethics

There's a real problem in the preservation community with people putting their name on material
they preserved but don't own. This practice ranges from people uploading VHS tapes found at
Goodwill to professional film archives plastering watermarks on shows they don't own the rights to.

**The core principle: preservation is a selfless act.**

- The role of a preservationist is to **keep something alive**, not to put your name on something
  you don't own.
- If you're sharing something to keep it alive but your version has a watermark, what's the
  point? That watermark-only version might become the only copy left in the future.
- **If you do a restoration** and want credit (which is reasonable — you put in real work),
  watermark the restored version, but **also upload a non-watermarked version** so others can
  have a clean copy.
- Remember: you're the person who brought it to the public, but **someone else created it.**

---

## Renegade Preservation

Sometimes media is known to exist but is locked away — exclusively available in archives or in
the hands of someone who won't share it.

### Media in Archives

- TV shows and movies sometimes sit in places like the **Paley Center**, available for viewing
  by visitors but not available digitally.
- **University archives** may have restrictions on their content — view-only, no downloading
  or copying allowed.
- Arcade games like **Beavis & Butthead** or **Arena** at Galloping Ghosts arcade are playable
  in-person but have never been digitally dumped.

### When Someone Won't Share

There are times the only known copy is in someone's hands who either refuses or cannot share it.
Some people have resorted to unauthorized methods:

- The arcade game **Akka Arrh** appeared mysteriously online one day after years of owners
  refusing to dump it. There were claims it was stolen — that a repairman dumped the game
  behind the owner's back. The legitimacy of this story is debatable.
- These situations are ethically murky and often discouraged by the community.

### Trading Circles

- **Workprint trading** — Film workprints (unfinished versions with incomplete animation,
  temp music, etc.) circulate in private trading circles. Disney workprints for *Treasure
  Planet*, *Aladdin*, and *The Lion King* have been leaked online this way, revealing deleted
  scenes and unfinished animation. These are a fantastic contribution to public access to
  animation history, but they can be **dangerous to share.**
- If you're caught sharing traded material publicly, you'll be **permanently blacklisted** from
  trading circles and can never rebuild that trust.
- **VHS and tape trading** is less risky socially, but the same principle applies — trust is
  currency.

### Corporate Leaks

- Cases like the **Nintendo Gigaleak** (massive unauthorized leak of internal Nintendo data)
  are a different category entirely. **Do not promote these in public communities.** Companies
  do not take leaks lightly and there can be very real legal consequences.
- Sometimes you may have something that nobody has, and it should stay that way.

### The Cardinal Rule

**If you engage in renegade preservation, be extremely smart about it. And never, ever tell
anyone your source.**

This skill does not encourage or facilitate renegade preservation — it simply acknowledges it
exists as part of the lost media landscape. If asked about this area, provide context but
emphasize the risks and ethical considerations.
