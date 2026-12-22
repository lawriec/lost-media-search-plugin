# 2026-12-22: the full pass over `techniques/`

This record gives each text that the full pass cut or moved, and the place of each research candidate.
The maintainer reads it to put a thing back.
The pass follows the reference rule of 2026-12-22: the skill keeps each technique, in a compact form, and the stories, the general explanations and the sources of the ideas go out.
The records of 2026-12-21 hold the evidence for each candidate.
The first text of each file is in commit `35833e3`.

An address check is one plain request on 2026-12-22 with the User-Agent of the product, unless the row says something different.
"Media session", "regions session" and "structure session" are the other sessions that wrote the skill at the same time.

## What was cut or moved

| File | Section or text | Where its content is now, or "removed" with the reason |
| --- | --- | --- |
| `techniques/intake-and-records.md` | "Ask the questions in rounds of three to five." | `SKILL.md`, intake step 5 |
| `techniques/intake-and-records.md` | The example "my aunt recorded it on the same tape as my birthday party", with "a small detail can be worth hours of searches" | Removed: an example. The step "Each detail" asks for the small and partial details |
| `techniques/intake-and-records.md` | The first question of round 1 (images, words, voices, music, colours, the order of events) | "How to ask a witness", steps 1 and 2 |
| `techniques/intake-and-records.md` | "When two details do not agree" | Moved to "How to ask a witness" |
| `techniques/intake-and-records.md` | In "the investigation of another person": the questions on special access, time and limits | One line that sends to round 3, which has the same questions |
| `techniques/intake-and-records.md` | "Give it to the user" and "the records hold the details" (the brief) | `SKILL.md`, intake step 7; the second part removed as explanation |
| `techniques/intake-and-records.md` | "Name in each step of the plan the reference files that it needs", with its reason | `SKILL.md`, "Where to read"; the template of the plan has "Reads:" |
| `techniques/intake-and-records.md` | "Use at most one more folder level" and the reason for the long file names | One sentence, "Make no folder in the folders below"; the reason removed |
| `techniques/intake-and-records.md` | "Keep each download, each frame and each archived page that a finding uses, because a link can die" | `SKILL.md`, "Records" (downloads and frames); `techniques/preservation-and-copyright.md`, "Archive at once" (pages) |
| `techniques/intake-and-records.md` | "Update the state at each return point and at the end of each session" | `SKILL.md`, "Records" |
| `techniques/intake-and-records.md` | "Write the line when you do the search, also when it finds nothing" | `SKILL.md`, "Records" |
| `techniques/intake-and-records.md` | The pair "Not specific" and "Specific" for the *Lupin III* commercial of Pepsi | Removed: the form of a dead end replaces it, and the example line of the search log has the same search |
| `techniques/intake-and-records.md` | "so that you, the user or another searcher can check it" (method chain) | Removed: explanation |
| `techniques/intake-and-records.md` | "A connected service is a tool of the harness that sends a message from an account of the user" | Short form in the template: "such as a mail connector" |
| `techniques/intake-and-records.md` | The follow-up dates (one week, then two weeks) | `techniques/contacts.md` had the same dates, in "Follow-ups and when to stop", when this work started |
| `techniques/intake-and-records.md` | "If the harness can start parallel workers" and "You write the log yourself" | `SKILL.md`, "Records" |
| `techniques/intake-and-records.md` | The list of five steps in "Resume" | `SKILL.md`, "Resume", has the order. The file keeps the end of the search log and the follow-up dates that are due |
| `techniques/audio-and-video.md` | The order of work: "The command reads `json3`, `vtt` and `srt`" | The help of `lmt captions` (the help has it already) |
| `techniques/audio-and-video.md` | Before the first upload: "When there is no key, the command tells how to get one" | Removed: the error message of the command tells it |
| `techniques/audio-and-video.md` | Costs: "A key with billing is the approval of the user for the calls", "give an estimate and ask" | Removed: `SKILL.md`, "Money", has the rule. The size of a large job (ten films, some hours of speech) stays |
| `techniques/audio-and-video.md` | Costs: what `--dry-run` sends and gives, and that a YouTube video needs `--end` for it | The help of `lmt ask` and `lmt transcribe` |
| `techniques/audio-and-video.md` | Costs: the line about an hour of speech | Now a row of the cost table |
| `techniques/audio-and-video.md` | Ask a question: the kinds of source, "Download media from another site first" | The help of `lmt ask` |
| `techniques/audio-and-video.md` | Ask a question: the limit of 2 GB for a file, and the 8 hours of YouTube a day on the free tier | The help of `lmt ask` |
| `techniques/audio-and-video.md` | Ask a question: "More questions about one file use the same upload" | The help of `lmt ask` |
| `techniques/audio-and-video.md` | Ask a question: a range of more than 3 minutes loads all pictures, and with no range the model selects parts | The help of `lmt ask`. The advice "up to 3 minutes" stays |
| `techniques/audio-and-video.md` | Ask a question: `--high-detail` reads small text better and costs three times more for each second | The help of `lmt ask`. The price of 8 seconds stays in the cost table |
| `techniques/audio-and-video.md` | Ask a question: the times in the answer count from the start of the full file | The help of `lmt ask` |
| `techniques/audio-and-video.md` | Get a transcript: the form `[HH:MM:SS] Speaker: text`, in the language of the speaker | The help of `lmt transcribe` |
| `techniques/audio-and-video.md` | Get a transcript: `--end` for a YouTube video, the parts of 10 minutes, the resume on the next day, `--part-minutes 5` and its new cost | The help of `lmt transcribe`. The error message for a part that is not complete tells to use a smaller `--part-minutes` |
| `techniques/audio-and-video.md` | Get a transcript: after `recitation`, the options of the message, "short parts often pass", and the new file for the new lines | Shorter: "Do the step that the message gives, and put the files together at the end" |
| `techniques/audio-and-video.md` | Get frames: the limit of 200 frames, its warning, and how to continue with `--start` | The help of `lmt frame` |
| `techniques/audio-and-video.md` | Tasks with ffmpeg: "so use only the lines below to examine a file" | Removed: it stopped the use of good filters. The section "ffmpeg" tells how to list the options and the filters |
| `techniques/audio-and-video.md` | Tasks with ffmpeg: "Put the date and the source at the start of each new name in `files/`" | Removed: `techniques/intake-and-records.md` has the form of the names |
| `techniques/audio-and-video.md` | Tasks with ffmpeg: "Keep the original file, and work on a copy" | Removed: `techniques/media-forensics.md`, "Rules for traits", has it |
| `techniques/audio-and-video.md` | The section "Tasks with ffmpeg" as one section | Divided: "ffmpeg", "Cut and convert", "See and measure the sound", "Correct the speed", "Examine the picture signal" |
| `techniques/media-forensics.md` | Work on a copy: "with your reasoning" for each finding | Removed: `SKILL.md`, "Records", has the method chain |
| `techniques/media-forensics.md` | Frame rate: the way to count comb lines frame by frame as the only method | Shorter, after the count of repeated fields. The ffmpeg lines are in `audio-and-video.md` |
| `techniques/media-forensics.md` | Tape traits: "a recording with the breaks often keeps the date in the commercials, so keep the full recording" | Moved to "Labels, boxes and discs" |
| `techniques/media-forensics.md` | Tape traits: "More softness and more noise show a copy of a copy", and Judge a copy: "Each copy of a tape loses detail" | Joined in "Judge a copy" |
| `techniques/media-forensics.md` | Image metadata: the example `DateTimeOriginal 2010:10:17 16:36:50`, and the photo of 2009 that someone saved in 2010 | Removed: examples. The rule about a gap between the two dates stays |
| `techniques/media-forensics.md` | Image metadata: why the command does not print `MakerNote` | Removed: an explanation of the line |
| `techniques/media-forensics.md` | Audio traits: "An encode at a higher rate cannot restore frequencies" | Removed: a general explanation |
| `techniques/media-forensics.md` | Judge a copy: "They do not tell how to restore it", "A good capture needs no restoration" | Removed: general text |
| `techniques/media-forensics.md` | Physical media and places: the street address, Street View and GeoHack | Moved to "Places" in the same file |
| `techniques/media-forensics.md` | Physical media: "which no web page names", "because it can lead to other missing titles" | Removed: explanations |
| `techniques/identifying-media.md` | "Candidates and proof": "Record each candidate as a finding, with its method chain and its confidence" | Removed here. `SKILL.md`, section "Records", gives the rule. |
| `techniques/identifying-media.md` | "Chatbots": the reason "because it is often wrong", and the words "from your memory and not from a search result is only a candidate" | Removed. The first two entries of the section say the same. |
| `techniques/identifying-media.md` | "A frame or a picture", step 1: "Take a frame from a video with the toolkit or with ffmpeg" | Removed here. `techniques/audio-and-video.md` gives `lmt frame` and ffmpeg. |
| `techniques/identifying-media.md` | "A frame or a picture", step 2: "a face" as an example of a crop | Removed, because of the rule for the faces of private people. |
| `techniques/identifying-media.md` | SauceNAO: "Its interface for programs needs a key, so the skill does not use it" | Removed. It is a decision and not a help for a search. The entry says that the user uploads. |
| `techniques/identifying-media.md` | The text "Mock-ups help when the user remembers how something looked", with its three steps and the reason "The engines match composition and colour" | Same section, the entry "An image that the user only remembers". The reason and the example "a thumbnail" are removed. |
| `techniques/identifying-media.md` | "A sound or a tune", first entry: cut the clearest melody, then Shazam or SoundHound | Section "A recording of a song", the entry "The recognisers" and its table. |
| `techniques/identifying-media.md` | "The address `midomi.com` now opens SoundHound" | Removed. The table gives the address of SoundHound that works. |
| `techniques/identifying-media.md` | "Other people recognise a tune from a recording that no description can give" | Removed. It is a general explanation. |
| `techniques/identifying-media.md` | "A sound or a tune", the parts on a hummed tune and on the description in a post | Section "A hummed tune", shorter. |
| `techniques/identifying-media.md` | "A memory with no material", at the end of the file | The same section, now after "Chatbots". The "Tom's Diner" example stays in a short form, because it is a frequent answer. |
| `techniques/identifying-media.md` | StackExchange: "For an anime frame, use trace.moe" | Removed. The section "Anime frames" gives it. |
| `techniques/foreign-language.md` | "Open the other language versions of the Wikipedia article, and read the labels of its Wikidata item" | A command that gives the title in each language. The Wikidata labels have their own command, "No article in a language" |
| `techniques/foreign-language.md` | The examples 未DVD化 ("not released on DVD") and 幻の | `regions/japan.md` has 幻の and 未ソフト化; 未DVD化 is in no other file |
| `techniques/foreign-language.md` | The example мультфильм as a genre word | `regions/russia-and-cis.md`, table of terms |
| `techniques/foreign-language.md` | The bullets of "Scripts and character forms" | The table "The forms of a word in each script" |
| `techniques/foreign-language.md` | "Regional search engines and forums index the native script" | Removed: explanation |
| `techniques/foreign-language.md` | The section "Diacritics", with its table | The same table, in the rows German to Turkish, Vietnamese and Serbian. The example Größe, Groesse, Grosse is removed |
| `techniques/foreign-language.md` | The bullets of "Romanization" | A table; the Japanese, Korean, Chinese and Cyrillic facts stay |
| `techniques/foreign-language.md` | The line that makes a percent-encoded term for Shift_JIS only | A line that takes the term and the encoding, and that also gives the unreadable form |
| `techniques/foreign-language.md` | "File names on old FTP servers and in old archives can be in an old encoding" | "Unreadable text and file names", with a repair line and a line for ZIP files |
| `techniques/foreign-language.md` | "A word-for-word translation of a description misses the words that fans use" | Removed: "The words of native pages" says the same |
| `techniques/contacts.md` | The two sentences on the record: keep `contacts/<slug>.md`, and update it after each message | Removed: `SKILL.md` and `techniques/intake-and-records.md` have the rule and the form |
| `techniques/contacts.md` | "Who can have the media": the story of the director Kevin Schreck and the workprint of *The Thief and the Cobbler* | Removed, a story. The technique is in "Researchers of the subject" |
| `techniques/contacts.md` | "Who can have the media": the story of the *Foodfight!* illustrator and the colouring book | Removed, a story. The technique is in "Licensed tie-in creators" |
| `techniques/contacts.md` | "Who can have the media": the story of Jerry Beck and the 1982 version of *Rock Odyssey* | Removed, a story. The technique is in "Researchers of the subject" |
| `techniques/contacts.md` | "A fan who collected material for decades can have the only copy" | Removed, a general explanation. The entry "Fans of the media, and independent archivists" stays |
| `techniques/contacts.md` | The list item "Institutions", which sent the reader to the section of that name | Removed: the list of sections shows it |
| `techniques/contacts.md` | "Suggest the contact in the thread before you write a draft" | Changed, in "Approach a person": ask in the thread if somebody wrote to the crew, and give the name only by private message (CP21) |
| `techniques/contacts.md` | "Old contact facts can fail, so go to the next person when they do" | Removed, obvious |
| `techniques/contacts.md` | The story of the host Kayne Tremills and the Australian *Splatalot!* | Removed, a story. The technique is in "Show reels" |
| `techniques/contacts.md` | "A show reel is both a find and a route to the person" | Removed, a general explanation |
| `techniques/contacts.md` | "A person who deleted old work often has it still offline" | The section "The media was deleted" has the subject. The sentence is removed |
| `techniques/contacts.md` | The second text about the LinkedIn login, in "Trace a defunct studio" | The rule is one time in "Find the contact facts" |
| `techniques/contacts.md` | The trademark records of the USPTO by name | One line that names the subject. `sources/libraries-and-records.md` is the home |
| `techniques/contacts.md` | The example of the crew of *Foodfight!* who did not want to talk | Removed, a story. The rule is in "A painful subject" |
| `techniques/contacts.md` | "that looks unprofessional and harms the community when the talk goes badly" | Removed, an explanation. The rule stays in "Write as one interested person" |
| `techniques/contacts.md` | The example of the station WEWS in Cleveland | Removed, a named case. The technique is in "Local stations" |
| `techniques/contacts.md` | "A reply that says that the archive holds the work is evidence that the work survives" | Removed, obvious |
| `techniques/contacts.md` | The Canadian example: the monthly log, the item `crtc-logs` and `open.canada.ca` | Moved: the regions session has it. The general method stays in "The compliance department of a broadcaster" |
| `techniques/contacts.md` | "Institutions have staff for requests, formal processes and slow answers" | Removed, a general explanation. The slow answer is in "Follow-ups and when to stop" |
| `techniques/contacts.md` | The section "On-site viewing and listening services": the table with KAVI (RTVA), the INAthèque and the BFI Mediatheque | Moved to the region files (regions session) |
| `techniques/contacts.md` | The same section: such media is obscure and not lost, and you record that it is available only on site | Removed: `SKILL.md` and `media/film-and-tv.md` have the rule |
| `techniques/contacts.md` | The same section: what a visit gives, and the licensing department after it | In "Institutions", the entry "An archive that shows the media only on site" |
| `techniques/contacts.md` | "The archive inquiry": some archives allow viewing on site only, some make copies for a fee, some digitise on request | Removed: the template asks for the options |
| `techniques/contacts.md` | "The archive inquiry": institutions answer in days or weeks | In "Follow-ups and when to stop" |
| `techniques/records-requests.md` | Nothing cut | One entry added: "The file of a film or a programme" |
| `techniques/public-posts.md` | "A community tag follows the rules of that community"; "Select the tag with the words of the subreddit, and keep the status word of the skill in the records" | Joined into two lines above the table |
| `techniques/public-posts.md` | Three table rows for r/lostmedia | Joined into one row, with all the rules |
| `techniques/public-posts.md` | Content of a post: "A post that repeats old facts wastes the time of the readers"; "so that the reader checks each claim while they read"; "A dead link or a wrong link makes the readers doubt the whole post" | Removed: explanations |
| `techniques/public-posts.md` | Content of a post: the examples "the Internet Archive, Flashpoint or Discogs" | Removed: the plan and the log name the places |
| `techniques/public-posts.md` | Content of a post: the entry "Archived links" | Joined with "A link next to each claim" |
| `techniques/public-posts.md` | Content of a post: the entry "No false leads, no unrelated text and no attacks" | False leads: "An unchecked claim". Attacks: "The voice of a post". "No unrelated text" is removed, because the other rules cover it |
| `techniques/public-posts.md` | Voice of a post: "In a new thread, the title of the thread is the headline" | Removed: an explanation |
| `techniques/public-posts.md` | Examples: the bad reply (a bold heading, "I analysed a lot of sources", "Has anyone tried YouTube?") and its comment | Removed. "The voice of a post" has each rule, with one added line about a search that the thread did already |
| `techniques/public-posts.md` | The pitch: "A post such as 'X is lost, help!' with no context gets no help"; "Media is not worth a search only because it is lost" | Removed: explanations. "The pitch must tell them why this media matters" stays |
| `techniques/public-posts.md` | After the post: "because the aim is the find and not the credit"; "A find that nobody notices still helps preservation" | Removed: explanations |
| `techniques/hoaxes.md` | Red flags: "The Lost Media and Research Handbook records no find of lost media from the dark web" | The rule stays: "No find of lost media is known to come from there". The name of the source is removed |
| `techniques/hoaxes.md` | Red flags: "A holder who wants to preserve the media has no reason to wait" | Removed: an explanation |
| `techniques/hoaxes.md` | Recreations: "to see what a lost piece looked like"; "for attention or for money"; "A person who knows the context finds the error" | Removed: explanations. The checks stay in "Recreations" |
| `techniques/hoaxes.md` | Section "Media with no evidence": the stories of Kekcroc and Paccie | Removed: stories. The rule stays in "Evidence that the media existed": a picture of a box can be a placeholder |
| `techniques/hoaxes.md` | Section "Media with no evidence": when the status is "existence unconfirmed" or "non-existence confirmed" | `SKILL.md`, the table of status words and "Classify the media" |
| `techniques/hoaxes.md` | Section "Media with no evidence": "When no source of any kind names the media, the claim is probably a hoax" | The red flag "No trace" |
| `techniques/hoaxes.md` | Section "Real media with little evidence": the story of *Made in Point Richmond* | Removed: a story. The rule stays in "Evidence that the media existed" |
| `techniques/hoaxes.md` | Section "Real media with little evidence": "keep the status existence unconfirmed" | `SKILL.md`, "Classify the media" |
| `techniques/hoaxes.md` | Check a claimed find: "Write the request as a draft, for the user to approve" | `SKILL.md`, "People, money and downloads" |
| `techniques/hoaxes.md` | Check a claimed find: "Record the find as a finding with its confidence" | `SKILL.md`, "Records" |
| `techniques/preservation-and-copyright.md` | The parts of a method chain in "After a find" | `SKILL.md`, "Records" |
| `techniques/preservation-and-copyright.md` | The story of the 35 mm scan of *Song of the South* by hobbyists | Removed: a named case |
| `techniques/preservation-and-copyright.md` | "The mark of one person stays on the work of other people" | Removed: explanation; the rule stays |
| `techniques/preservation-and-copyright.md` | "This is why much traded media stays hidden", "nobody trusts that person again" | Removed: explanation; the fact on access to the circle stays |
| `techniques/preservation-and-copyright.md` | The example of the Nintendo "Gigaleak" | Removed: a named case; the rule stays |
| `techniques/preservation-and-copyright.md` | What a named giver can lose (a job, a collection, trust) | Removed: explanation; the rule stays |
| `techniques/preservation-and-copyright.md` | "The trading of copies kept much media alive", film prints of the 1970s and 1980s | Removed: explanation |
| `techniques/preservation-and-copyright.md` | The example *Habfürdő* (1979), whose rights the National Film Institute of Hungary shares with an heir | The general fact "the heirs of the maker, who can share the rights"; the title is removed |
| `techniques/preservation-and-copyright.md` | The bullets on enforcement by country | A table with the same places |
| `techniques/preservation-and-copyright.md` | "A false counter-notification can bring a lawsuit" | Removed: the entry gives the penalty of perjury and the possible suit of the claimant |
| `techniques/preservation-and-copyright.md` | The example *Night of the Living Dead* (1968) | Removed: a named case; the rule stays in the table |
| `techniques/preservation-and-copyright.md` | The extension of 1998, and "no published work entered the public domain from 1999 to 2018"; the example of 1923 and 2019 | Removed: history. The rule Y − 96 and the state in 2026 stay |
| `techniques/preservation-and-copyright.md` | "Under the 1909 law, publication with a notice gave the copyright", "a notice is optional now" | Removed: the table gives the result, and `sources/libraries-and-records.md` has the date 1 March 1989 |
| `techniques/preservation-and-copyright.md` | "95 years, plus 5 years" and "plus 15 years"; the example of 1930; the name of the Music Modernization Act | Removed: the table gives the total and an example for 2026, and the entry gives the section of the law |

## The candidates

| ID | Place in the skill, or the reason why it stayed out | Address check |
| --- | --- | --- |
| TQ06 | `media-forensics.md`, "Film edge codes": the Kodak symbols of 1916 to 2005, the dot in `SAFETY`, Fuji, DuPont. **Correction**: the record says that the marks repeat each 20 years until 1982. The guide of Kodak limits this to film from the United States. Film from Canada (11 years) and the UK (19 years) had other symbols before 1951, and 8 mm film before 1965 | NFPF PDF and Kodak PDF: 200. Both read, and the symbols compared with a picture of the page |
| TQ08, TL13 | The lines are in `audio-and-video.md`, "Examine the picture signal", and the meaning is in `media-forensics.md`, "Hidden data in a tape signal". Both filters read a caption line and a VITC line that I made, and a crop to 480 lines gave no result. No test on a real tape. VITC is above the 486 lines, so it needs a taller capture | `github.com/amiaopensource/sccyou`, `blogs.loc.gov`: 200. The blog stays out, because it is a source and not a tool |
| TQ18, TL12 | `media-forensics.md`, "Hidden data in a tape signal" | `github.com/ali1234/vhs-teletext`, `teletextarchaeologist.org`: 200 |
| TQ23 | `media-forensics.md`, "Videotape formats", as a table of the formats with years and sizes | `arts.texas.gov` PDF: 200, 12 MB, read |
| TQ25 | `media-forensics.md`, "Dates in the picture" | `lincmad.com/npa-dates-2.html`: 200, read |
| TQ26 | The line is in `audio-and-video.md`, and the meaning is in `media-forensics.md`. Test: 144 of 360 repeated fields for a 3:2 file, 0 for interlaced and progressive files, and 0 for the 3:2 file after a change of size | No address |
| TQ31 | `media-forensics.md`, "Places" | `suncalc.org`: 200. The Bellingcat article: 200, and it stays out as a source of the idea |
| TL1, TL-J1 | `audio-and-video.md`, "Find a short sound in a long recording". It has its own fingerprint with numpy, because Chromaprint is only in some builds of ffmpeg | No address. The tests are below |
| TL3 | `audio-and-video.md`, "Correct the speed". A first `aresample=48000` makes the number in `asetrate` correct for each file. `rubberband` stays out, because it is not in all builds and changes only the pitch | No address |
| TL8 | `audio-and-video.md`, "Get frames". Test: 0 and 2 for the same picture after a new encode, 8 for a crop of 10%, 22 with black bars, 26 to 32 for other pictures | No address |
| TL20 | `audio-and-video.md`, "ffmpeg", as MediaInfoOnline for the user | `mediaarea.net/MediaInfoOnline`: 200. The page says that nothing is uploaded |
| TL-J5 | `media-forensics.md`, "Constant tones", and a line in `audio-and-video.md` that lists the tones. Test: it found 52 Hz, 10,000 Hz and 15,734 Hz that I added, and the 60 Hz hum of *Duck and Cover* | No address |
| MA3, CP2 | The loop is in `audio-and-video.md`, "Correct the speed". The use in a music search is in `identifying-media.md` | No address |
| RA36 | `media-forensics.md`, "Dates in the picture", names Telepedia. Its address and its entry are in `regions/russia-and-cis.md` (regions session) | `telepedia.fandom.com/ru/api.php`: 200 |
| Handbook 93 | It was in the skill: `media-forensics.md`, "Places" | Not checked again |
| Handbook 120 | It was in the skill: `media-forensics.md`, "Judge a copy" | Not checked again |
| "Too thin": only its own ffmpeg lines | The sentence is out. `-h full`, `-filters` and `-h filter=<name>` are in, tested | No address |
| "Too thin": no facts on the physical carrier | Edge codes and tape formats are in. Disc codes are not in, because no record gives a source | No address |
| "Checked": the 15,734 Hz tone | `media-forensics.md`, "Audio traits": the tone does not prove a broadcast | No address |
| "Checked": ENF, `signature`, PySceneDetect, audfprint, videohash | Out: no source, no result in a test, or an old project | No address |
| Logopedia (existing entry) | The entry gives the API, because a page gives a challenge | `logos.fandom.com/wiki/Nickelodeon`: 403, challenge. `logos.fandom.com/api.php`: 200, search and text of an article |
| MA1, CP5 | `media/music-and-audio.md`, written by the media session | Not checked here |
| CP8 | `media/music-and-audio.md`, written by the media session | No address |
| MA10, CP12 | `media/music-and-audio.md`, written by the media session | No address |
| CP9, CP16 | `media/music-and-audio.md`, written by the media session | No address |
| MA3, CP2 | "A recording of a song", entry "Copies at other speeds" | No address |
| TL3 | The same entry points to the file about audio and video. The ffmpeg line is the work of the subagent for that file. | No address |
| CP6 | "A recording of a song", entry "The result of a recogniser is only a candidate" | No address |
| MA7, CP18, TL10 | "A recording of a song", table of the recognisers. The main page gives 15 to 45 s as the best length and a limit of 5 minutes. The FAQ page of the site gives 10 to 30 s. The skill has the numbers of the main page. The API stays out, because it needs a key. | `https://audiotag.info/` 200; its upload page 403 |
| MA6 | "A recording of a song", entry "The copyright check of YouTube" | Not checked: it needs an account |
| MA8 | Stays out of this file, by decision of the maintainer | Not checked |
| MA9, CP11 | The search: `techniques/identifying-media.md`, "The communities that name a song from a sample" | `https://www.watzatsong.com/en` 403, a challenge page |
| CP17 | The same entry sends the reader to `techniques/public-posts.md` | `https://www.tuneid.com/` 200, last posts of 2026-12-22 |
| TL9 | "A recording of a song", entry "The words under the music". Demucs stays out, because it is a large local model. | `https://mvsep.com/en` 200 |
| MA26 | "A recording of a song", entry "Line-ups in local newspapers". It is near CP16 in the file about music. | No address |
| RF20 | "A recording of a song", entry "The film credits of the writers", with the warning on adult titles | No address |
| TL7, FT25 | "What aired on a date" | `https://api.tvmaze.com/schedule?country=US&date=1998-02-11` 200, 18 programmes; `country=GB` 200, 7 programmes; `https://epguides.com/common/allshows.txt` 200, 1.4 MB. TVmaze gives "Disney XD" and "Sky Showcase" for 1998, so it can use the channel name of today. |
| TQ11 | "A memory with no material", entry "The first query" | No address |
| TQ12 | "Photos and unknown films", entry "The first file name of a photo" | No address |
| TQ28 | "Photos and unknown films", entries "Frames of unknown films" and "Signs that date and place a film". It is an account and not a group: `https://www.flickr.com/groups/nfig/` gives 404. | `https://www.flickr.com/photos/nfig/` 200, 10,006 photos; the search in the account 200, 46 results for "train" |
| CP25 | "A frame or a picture", entry "Printed or drawn art that an engine does not match", with the rule on faces of private people | No address |
| MA2, CP1, TL2 | Stays out: the maintainer decides after a test | Not checked |
| DS115 (`iqdb.org`), DS9 (`pinterest.com`) | They stay in `sources/directories.md`, which has them already | Not checked |
| PC14 | Not in this file: the summary gives it to `media/print.md` | Not checked |
| RA20 | Not in this file: the summary gives it to `regions/japan.md` | Not checked |
| CP4 (remark on shared false memories) | Not in this file: the summary gives it to `techniques/hoaxes.md` | No address |
| Remark "Do not remove noise before a fingerprint search" (record on music and audio) | `techniques/audio-and-video.md`, "Correct the speed", as advice and not as a rule: try the recording with no noise removal first. The record tested only generated sound | No address |
| Remark on ACRCloud, AudD, AHA Music, Gracenote and Musipedia (the same record) | Stay out: cost, no check, no access for a user, or a search for a tune by its notes | Not checked |
| RF3 | `techniques/contacts.md`, "The family, the estate and the collector" | No address |
| SK9 | The same section, step 3 (executor, trust, sale). The name of the UK trust goes to a region file | Not checked here |
| TQ20 | The same section, steps 1 and 4 | No address |
| RE8 | "Who can have the media", "Writers and technicians", with the trap of a later copy with fewer episodes | No address |
| FT8 | "Who can have the media", "The star or the host" | No address |
| RF8, FT2, RO7 | Moved to the region files (regions session): Film is Fabulous! by name | Not checked here |
| RO3 | Moved to the region files (regions session). The general method is RF11 | Not checked here |
| RO16 | Moved to the region files (regions session). One general sentence is in "Foreign broadcasters" | Not checked here |
| FT15 | The search words moved to `media/film-and-tv.md` (media session). The people are in "Buyers, reporters and reviewers" | No address |
| CP26 | Moved to `media/film-and-tv.md` (media session) | Not checked here |
| PC3 | Moved to `media/commercials-and-bumpers.md` (media session) | No address |
| GW10, GW19 | Moved to `media/games-and-web.md` (media session). The liquidator as a contact for any studio is in "Trace a defunct studio" | `https://www.thegazette.co.uk/insolvency/notice?text=film+productions` 200 with results, 2026-12-22 |
| FT16 | "Find the contact facts", "The personal site and the video accounts of each crew member" | No address |
| TL4 | The section "The media was deleted" | `https://www.cgsecurity.org/` 200; its step-by-step page of PhotoRec read, 2026-12-22 |
| RF10 | "Who can have the media", "Editors and post-production sound staff" | No address |
| RF11 | "Institutions", "A copy from a national archive" | No address |
| RF21 | "Institutions", "Stock-footage and school-film libraries" | `historicfilms.com` 200, but the results need scripts; `avgeeks.com` 200 (the record had 403), 2026-12-22 |
| CP21 | "Approach a person", "Check if somebody wrote already" | No address |
| FT21, RO18 | "Institutions", "News film of local stations", as one entry, with the collections of Milwaukee, Boston, Dallas, Seattle and Columbia | The Vanderbilt guide, `uwm.edu`, `bostonlocaltv.org` and `smu.edu` 200, 2026-12-22. The search of `bostonlocaltv.org` gives a challenge (from the record) |
| FT28 | "Who can have the media", "Fans of one performer" | No address |
| RO22 | "Institutions", "Tapes that an archive digitises now". The library in Indiana is an example. KUAC of Alaska stays out by name, because its videos are in the AAPB, which the entry gives | `https://americanarchive.org/` 200, 2026-12-22; the challenge of the inner pages is from the record |
| RE25 | "Institutions", "A public appeal" | The page at `eurovision.com` 200, read, 2026-12-22 |
| TQ19 | "Find the contact facts", "Interviews with the crew" | `https://historyproject.org.uk/interviews-index/` 200: a table with role and company |
| TQ21 | "Trace a defunct studio", "The owners, in the UK" | The search, `/officers` and `/charges` 200, read, 2026-12-22 |
| TQ32 | "Find the contact facts", "The directory of a guild" | The DGA page 200. SAG-AFTRA from the record (403), not requested again |
| SK25 | "Who can have the media", "Tape traders" | Facebook not checked: it needs a login |
| ML12 | Not in this file: `sources/directories.md` has it | Not checked here |
| TL21 | "Find the contact facts", "One user name on many sites", with the trap of conduct | Both GitHub pages 200, 2026-12-22 |
| RF4 | Not in this file: the batch summary puts it in `media/film-and-tv.md` | No address |
| "Trace a defunct studio" is only for the United States (remark 8 of the record on techniques) | Added: Companies House, The Gazette, and two lists of company registers | `opencorporates.com/registers` 200; the Wikipedia list 200; EDGAR 403 in my request and in the link check, 2026-12-22 |
| CP3 | `techniques/hoaxes.md`, "A work that only the poster knows" | The article `Lost In The Code` and the page `Category:Hoaxes` read through the API of the wiki, 2026-12-22 |
| CP4 | `techniques/hoaxes.md`, "A memory of a work that never existed" | The article of the Lost Media Wiki read through its API, 2026-12-22. The source was an animation of a talk about an invented game |
| Community practice, "too thin" point 2 | `techniques/hoaxes.md`, "AI and edited pictures", with the genuine work that people call AI | - |
| Community practice, "too thin" point 3 | `techniques/hoaxes.md`, "A memory of a work that never existed" | - |
| TQ27 | `techniques/hoaxes.md`, "AI and edited pictures" | `support.google.com/gemini/answer/16722517` 200, read; `gemini.google.com` 200; `verify.contentauthenticity.org` 200, needs a browser |
| TQ30 | `techniques/hoaxes.md`, "AI and edited pictures" | `fotoforensics.com` and its tutorial 200, read |
| SK14 | The test for a scam: `techniques/hoaxes.md`, "Red flags". The "wanted" advertisement: not in these files; its first home is `sources/marketplaces.md` | No request |
| Handbook 80, 112, 113, 114 | `techniques/hoaxes.md`, without the stories | - |
| Categories of hoaxes in the wikis | `techniques/hoaxes.md`, "Lists of known hoaxes". The two status categories of the Lost Media Wiki and the command have their home in `sources/wikis.md` | The Lost Media Wiki has no category "Hoax". It has `Non-existence confirmed` (80) and `Existence unconfirmed` (337). The Lost Media Archive has `Fake` (52), `Fake Media` (35), `Debunked Fake media` (12), `Hoax` (6) and `Existence Unconfirmed` (more than 500). Lostwave's Finest has `Hoaxes` (169). All 200, 2026-12-22 |
| Category `Hoaxes*` of Lostwave's Finest ("possibly hoaxes") | Stayed out: the API gave 0 pages | 200, empty |
| RF7 | `techniques/public-posts.md`, "An exact list of the missing parts", and "A wiki article about the media" in "Where to post" | - |
| GW10 | Moved to `media/games-and-web.md` (media session) | - |
| CP19 | `techniques/public-posts.md`, "Where to post", "A radio station" | - |
| CP20 | `techniques/public-posts.md`, "Where to post", "A new upload of the clip" | - |
| MA9, CP11 | The place to post: `techniques/public-posts.md`, one row in the table | `www.watzatsong.com` 403 with a challenge; `vocaroo.com` 200 |
| CP17 | `techniques/public-posts.md`, one row in the table | `www.tuneid.com` 200, with posts of 2026-12-22 |
| SK25 | Stayed out here: its home is the file about contacts. The list of missing episodes is in "An exact list of the missing parts" | Not checked, Facebook needs a log-in |
| r/Lostwave | `techniques/public-posts.md`, one row in the table | Arctic Shift 500. The Wayback Machine capture of 2025-09-15 shows 50,473 readers, posts of that day, and posts with sound clips. No page with its rules was read |
| r/WaveMusic | Stayed out: only approved users can post there, and it is the promotion page of a music channel | The Wayback Machine capture of 2025-07-16, read |
| Handbook 105, 106, 107, 109, 110, 111 | `techniques/public-posts.md`, compact | - |
| Handbook 108 | `techniques/public-posts.md`, the table | r/lostmedia: read again in the Wayback Machine capture of 2024-12-13, the same tags and the same 100 words. r/tipofmytongue: Arctic Shift 500 and no answer from the Wayback Machine, so the old check stays |
| TQ03 | Already in `techniques/records-requests.md`: "Which body can hold a recording", "Find the law and the address", "Sensitive recordings" | No request |
| TQ13 | Already there: "Court files", the collection `usfederalcourts` | No request |
| TQ14 | Already there: "Court files", CourtListener and PACER | No request |
| TQ15 | Already there: "The catalogue of the body", "No records", "We cannot play it" | No request |
| TQ16 | Already there: "Finished requests of other people" | No request |
| TQ17 | Already there: the entry about the BBC, Channel 4 and S4C | No request |
| RE30, FT12 | They show what a censorship file holds (the makers, the cast, the reels, the script). `techniques/records-requests.md`, "The file of a film or a programme". The two archives have their homes in other files | No request |
| RO17 | Nothing to add: the page gives no route for a request, and "Government agencies and the armed forces" covers the body | No request |
| TQ09 | `intake-and-records.md`, "How to ask a witness" | `https://www.ojp.gov/pdffiles1/Digitization/111516NCJRS.pdf`: 200, the parts on context, open questions and interruptions read. The address is not in the skill |
| TQ10 | `intake-and-records.md`, "How to date a memory" | Not requested again; the address is not in the skill |
| Techniques, "too thin" point 7 | `intake-and-records.md`: the landmark, and the marks "sure", "probably" and "a guess", also in the template of the brief. The names of the sections of `INVESTIGATION.md` did not change | None |
| ML16 | Not in `techniques/foreign-language.md`: `sources/directories.md` already names the French, Spanish and Japanese pages, and says to follow the language links for another language | API of each language, 2026-12-22: the lists exist in fr, es, it, pt, vi, id, ja and ko (ko has only 551 bytes). de "Verschollener Film", ru "Утерянный фильм", tr "Kayıp film" and ja 失われた映画 are articles |
| DS51 | `foreign-language.md`, "The other forms of the name of a person" | `https://viaf.org/viaf/AutoSuggest?query=lotte+reiniger` and `https://viaf.org/viaf/22177280`: 200 with `Accept: application/json` and `-L`. The first gives a web page without that header. The record gave 57 forms |
| Asia, "too thin", lines 179 and 180 | `foreign-language.md`: the tables of forms, romanization, digits and years | Dailymotion API, 2026-12-22: كرتون قديم and كارتون قديم gave different first results, and so did two Latin spellings and the Devanagari form of a Hindi phrase; çizgi and cizgi gave the same kind of results |
| Asia, "too thin", lines 181 and 182 | `foreign-language.md`, "Old encodings" | Each encoding name was read by Python 3.11, 3.13 and 3.14. `cp874` replaces `windows-874`, which Python knows only from 3.14 on. Python has no name for TSCII, VISCII or TCVN; `iconv` of glibc has the three |
| RS30, the letters on Aparat | `foreign-language.md`, row Persian | None; the site itself is for the region file |
| Europe, Japan and other records that name `foreign-language.md` | No open remark on this file in them | None |
| RE1 | Not in `foreign-language.md`: a preview programme with clips is a route to film and TV, and the row also names `media/film-and-tv.md` | Not requested |
| Row 51 of the handbook | `intake-and-records.md`, "The source of a fact" (was in the file) | None |
| Row 90 of the handbook | `intake-and-records.md`, round 1 (was in the file), and "Each detail" | None |
| Rows 34, 115 to 119, 121 and 123 of the handbook | `preservation-and-copyright.md` (were in the file); the named cases are cut | `https://web.archive.org/save/`: 200. Three later requests got no answer, so the skill tells that the user can save the page |
| Real finds, "too thin": a holder who sets conditions | `preservation-and-copyright.md`, "A holder who sets conditions" | None |
| TL4 | Not in these files: its home is `techniques/contacts.md` | None |
| Facts with no candidate row | `preservation-and-copyright.md`: a broadcast alone is not a publication (17 U.S.C. 101); 10 to 14 business days after a counter-notification (17 U.S.C. 512(g)); the notice of noncommercial use for a recording from before 1972; a takedown notice as a lead | 2026-12-22, all 200: `https://www.copyright.gov/title17/92chap1.html`, `92chap5.html`, `92chap14.html`, `https://www.copyright.gov/circs/circ15a.pdf`, `circ03.pdf`, and `https://www.copyright.gov/music-modernization/pre1972-soundrecordings/`. The takedown entry has no source |
| Facts with no candidate row | `foreign-language.md`: old spelling rules, local calendars, characters with two codes, repair of unreadable text, names in ZIP files | The command lines ran on 2026-12-22. The spelling changes and the calendars were checked on the English Wikipedia, apart from the Cyrillic letters of Azerbaijani, Uzbek and Turkmen and the formula for the Islamic year |
| ML5, ML6 | `sources/directories.md` has the member lists of FIAF and FIAT/IFTA already | Not checked here |
| SK8 | `sources/internet-archive.md` (sources session) | Not checked here |
| FT5 | `media/film-and-tv.md` (media session) | Not checked here |
| RE9, RA29 | The region files (regions session) | Not checked here |
| RS42 | The region file for Africa (regions session) | Not checked here |
| Error E5, RO1 | The public logs of the CRTC: the region file for Canada (regions session) and `media/film-and-tv.md` | Not checked here |
| Remarks on the uncleaned sound and on a "restored" sample (record on music and audio) | `techniques/public-posts.md`, "A new upload of the clip", and `techniques/hoaxes.md`, "A work that only the poster knows" | No address |
| Facts with no candidate row | `techniques/media-forensics.md`: the warning about nitrate film, the edge symbols of a negative on a print, the area codes with a middle digit of 2 to 8, the groups of songs by tone. `techniques/contacts.md`: the `ddrescue` line, the lists of company registers, The Gazette. `techniques/hoaxes.md`: the comparison of the dates and the details of witnesses, and the signs of AI that a person can see | From general knowledge. The review judged them correct or plausible |
| The default options of ffmpeg (examined after the review) | `techniques/audio-and-video.md`, "Cut and convert": `-nostdin -n`, each sound stream, `-crf 18` | Tested with ffmpeg 9.0.2: `-map 0:v` fails on an MP4 with a cover picture, so the line has `0:V`. `-n` on a file that exists gave exit code 0, and it did not protect numbered pictures |

## The tests of `find_clip.py`

The made recording is 10 minutes of generated music, and the real one is the sound of *Duck and Cover* (9 minutes).
The score is 1 for equal sound and near 0 for chance.

| Clip | Best score | Next score | Place |
| --- | --- | --- | --- |
| 20 s, 300 to 3,400 Hz, noise 10 dB below | 0.36 | 0.16 | Correct (243.3 s) |
| The same, noise as loud as the clip | 0.20 | 0.09 | Correct |
| The first clip, 4% fast, MP3 of 48 kbps | 0.34 | 0.15 | Correct, with speed 1.04 |
| The first clip, 4.5% fast | 0.29 | 0.12 | Correct |
| 20 s of the real film, no change | 0.84 to 1.00 | 0.05 | Correct, also at the end of a recording of 3 hours |
| 10 s of the real film, 300 to 3,400 Hz, MP3 of 16 kbps, three clips | 0.60 to 0.76 | 0.07 | Correct |
| 20 s of the real film, band-limited, noise, 3% fast | 0.35 | 0.05 | Correct, with speed 1.03 |
| 10 to 20 s that is not in the recording, 16 comparisons with music and speech | 0.05 to 0.10 | Almost equal | None |
| 5 s that is not in the recording | 0.14 | 0.13 | None |
| 3 s that is not in the recording | 0.20 | 0.20 | None |

The recording of 3 hours took 24 seconds and 0.7 GB of memory.
