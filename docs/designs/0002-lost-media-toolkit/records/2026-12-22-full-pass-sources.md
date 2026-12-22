# 2026-12-22: the full pass over the folder `sources/`

The full pass gives each file of the skill the reference rule of [the page on the skill](../../../skill.md), and adds the results of the research.
This record belongs to the folder `sources/`.
It tells where each cut text is now, and where each candidate of [the summary of the research batch](2026-12-21-research-batch-summary.md) is.
A name in quotation marks is a section or an entry of the file.
All checks are from 2026-12-22.

## The cut text

A fact that went into the help of `lmt` has a test in `tests/toolkit/commands/test_help.py`.

| File | Section or text | Where it is now |
| --- | --- | --- |
| `sources/web-search.md` | The fields `title`, `url`, `content`, `engines`, `magnet` | The help of `lmt search` |
| `sources/web-search.md` | The quotation marks around the query; `--engines` replaces the usual engines | The help of `lmt search` |
| `sources/web-search.md` | The meaning of each region code | The help of `lmt search` lists the codes |
| `sources/web-search.md` | The form `socks5h://user:password@host:port` of `LMT_PROXY_JP` | The help of `lmt search` |
| `sources/web-search.md` | `LMT_CONTACT` goes to some other engines when you name them | The help of `lmt search` |
| `sources/web-search.md` | The name of the program SearXNG | Removed: the agent does not need it for a search |
| `sources/web-search.md` | The name `sources/wikis.md` | Said by the subject |
| `sources/web-search.md` | How the search for the title of Clockman gave the Czech databases | Removed: the story of a find. Step 4 of "Query suggestions" has the technique |
| `sources/web-search.md` | The first run downloads about 150 MB; `--region` does not translate the query | The help of `lmt search` |
| `sources/web-archives.md` | "List the captures": the fields of a capture (`timestamp`, `original`, `mimetype`, `statuscode`, `digest`) | The help of `lmt wayback` |
| `sources/web-archives.md` | `--from` and `--to` take a part of a timestamp | The help of `lmt wayback` |
| `sources/web-archives.md` | What `--collapse urlkey` and `--collapse digest` give | The options are in the help. The use stays in "List the captures" and "Read a capture" |
| `sources/web-archives.md` | The resume key, `--limit` and `--resume` | The help of `lmt wayback`. The output of the command also says it |
| `sources/web-archives.md` | A long list goes to a file in `files/` | `SKILL.md`, "Run the toolkit". The advice to read all of the file stays |
| `sources/web-archives.md` | `--get` gives the original HTML with no toolbar, and the `path` field | The help of `lmt wayback` |
| `sources/web-archives.md` | A `warc/revisit` capture, and `--get` gives its content | The help of `lmt wayback` |
| `sources/web-archives.md` | "Redirect captures": how `--get` follows a redirect, and the example of `geocities.com` | The help of `lmt wayback`. The use and the trap stay in "Read a capture" |
| `sources/web-archives.md` | The live test address `RHEAD_LD.mov` (404) | Removed: dead. The line has a placeholder now |
| `sources/web-archives.md` | The stories of Higglytown Heroes, "Let Down" and Flashpoint | Removed: stories of finds. The pattern of the addresses stays as the example in "Pages that no link shows" |
| `sources/web-archives.md` | The example with `--mime video/quicktime` | "List the captures", "Files of one type", as text |
| `sources/web-archives.md` | The crawler of Common Crawl and `robots.txt`; the example `dramafever.com` | Changed to "It has captures only if the site let its crawler in". The example is removed |
| `sources/web-archives.md` | The number of crawls in a year | The help of `lmt commoncrawl` |
| `sources/web-archives.md` | Arquivo.pt and its `robots.txt` | "Archives that list their captures": "Wait 5 s between requests" |
| `sources/web-archives.md` | `lmt wayback` waits for the rate limit, also when several copies run | The help of `lmt wayback` |
| `sources/web-archives.md` | Give the address with no `http://` and no `www.`; what each value of `--match` finds | The help of `lmt wayback` |
| `sources/web-archives.md` | What Common Crawl is, and what `truncated`, `crawls_failed` and `crawls_not_searched` mean | The help of `lmt commoncrawl`. What to do for each one stays |
| `sources/internet-archive.md` | "Search the metadata first, because the media can already be on the Internet Archive" | Removed: `SKILL.md`, Lens 1, tells it |
| `sources/internet-archive.md` | The `robots.txt` of Discmaster | A plain fact in "Discmaster": send few searches, each for one target |
| `sources/internet-archive.md` | The query syntax and the date trap, in "Traps" | "Search the metadata" in the same file |
| `sources/internet-archive.md` | The trap about the wrong count | "Search the metadata", the entry "The count of results" |
| `sources/internet-archive.md` | The trap about files of the lending library | "Traps", in the trap about `access-restricted-item` |
| `sources/video-sites.md` | Start: "Do not save the output of `-J` or `-j`" | Replaced by the stronger rule: do not run the four options `-J`, `-j`, `--dump-json`, `--dump-single-json` |
| `sources/video-sites.md` | Deleted or private: "Write the message as a draft, and let the user send it" | `SKILL.md`, "People, money and downloads" |
| `sources/video-sites.md` | Deleted or private: the paragraph "A private video is a better lead" | The same section, in the row "Private video" of the table |
| `sources/video-sites.md` | Other video sites: "open it in a browser, when the harness has one, or give the link to the user" | `SKILL.md`, "Blocked pages and web content" |
| `sources/video-sites.md` | Recover: "because people upload a deleted video again" | Removed: a general explanation |
| `sources/video-sites.md` | Captions: the sentence "Then change the file to clean text with times" | The help of `lmt captions` says it; the command line stays |
| `sources/video-sites.md` | "A large host": the trap about a list with `--mime` | `sources/web-archives.md`, "List the captures", "Files of one type" |
| `sources/wikis.md` | Edit history: what the first revision of *The Day the Clown Cried* links to | Removed: an example that is not a command. The `oldid` line stays |
| `sources/wikis.md` | Deleted articles: the example "Fuzz Academy" | Removed: an example. The sign of a redirect (a `size` of some tens of bytes) replaces it |
| `sources/wikis.md` | Deleted articles: `prop=deletedrevisions` gives `permissiondenied` | Removed: the sentence "cannot get the text or the history" is sufficient |
| `sources/wikis.md` | Search: "The results include redirects ... use `generator=search`" | "The Lost Media Wiki", where the line has `redirects=1` |
| `sources/wikis.md` | The Lost Media Wiki: the default of the API is a search of the titles | "Search", one home for the fact. The line with `gsrwhat=text` stays |
| `sources/wikis.md` | Traps: `formatversion=2` gives simpler JSON | Removed: each line has it |
| `sources/wikis.md` | Traps: follow a redirect with `curl -L` | "Fandom wikis", where it is necessary |
| `sources/lost-media-community.md` | "The Lost Media Wiki and the Lost Media Archive": the history of the two wikis | Removed: it does not help a search |
| `sources/lost-media-community.md` | The Cloudflare challenge of the two wikis, and the wiki API | `sources/wikis.md` |
| `sources/lost-media-community.md` | "If you find nothing, tell the user that the investigation starts at the beginning" | `SKILL.md`, "Lens 1: the search maturity" |
| `sources/lost-media-community.md` | "The Lost Media Wiki asks each user to search the wiki before a new article" | Removed: a general explanation |
| `sources/forums-and-old-web.md` | The start: why people talked in small forums, newsgroups and lists | Removed: a general explanation. One line stays: a post can give a date, a name or a link |
| `sources/forums-and-old-web.md` | Usenet: "the main discussion system of the internet from the early 1980s to the early 2000s" | Removed: a general explanation. The years stay in one line |
| `sources/forums-and-old-web.md` | Usenet on the Internet Archive: tell the user the size of a large file before the download | `SKILL.md`, "People, money and downloads". The table of the file sizes stays here |
| `sources/forums-and-old-web.md` | Yahoo Groups: the date on which the service closed, and "Archive Team saved part of it" | Removed: they do not change the search. The date on which the messages went (2019-12-14) stays |
| `sources/forums-and-old-web.md` | Social sites: "Most of them refuse automated readers" | The table of the same section gives the state of each site |
| `sources/forums-and-old-web.md` | The command `curl` for `rec.arts.tv` | Replaced with the same line for `alt.video.tape-trading` (SK1) |
| `sources/file-hosts-and-torrents.md` | "Why these places": the general text and the finds from Uloz.to | Removed: explanation and stories. The country, the language and the form of a file name are entries in "The words of a file name" |
| `sources/file-hosts-and-torrents.md` | "Before a large download, give its size" | `SKILL.md`, "People, money and downloads" |
| `sources/file-hosts-and-torrents.md` | "Before the first torrent command, tell the user about the IP address" | `SKILL.md`, "People, money and downloads". The fact that `lmt torrent info` joins the swarm stays |
| `sources/file-hosts-and-torrents.md` | `index` from 0, `path`, `size`, `flag`, the text form of the list, the long list in `files/` | The help of `lmt torrent info`; the long list: `SKILL.md`, "Run the toolkit" |
| `sources/file-hosts-and-torrents.md` | The wait of 90 s, `no_metadata`, exit code 4 | The help of `lmt torrent info`, without the exit code, which the agent does not need. The skill keeps what to do after `no_metadata` |
| `sources/file-hosts-and-torrents.md` | `--dest`, the limit of 10 GB, `too_large`, the 600 s, `no_peers`, the state, the same line continues | The help of `lmt torrent get`. The skill keeps the approval of the size and the repeated attempts |
| `sources/file-hosts-and-torrents.md` | The file `.lmt-torrent.json` keeps the dates | The help of `lmt torrent get` |
| `sources/file-hosts-and-torrents.md` | `scrape` is advice only, `private`, `archive_item` | The help of `lmt torrent info`. The skill keeps what to do for each |
| `sources/file-hosts-and-torrents.md` | The flags in "Traps" | The table in "Examine a torrent" |
| `sources/file-hosts-and-torrents.md` | The `robots.txt` of Nyaa | Now "Wait 5 s between requests" |
| `sources/file-hosts-and-torrents.md` | "With no user name, curl logs in as the anonymous user" | Removed: the help of `curl` gives it |
| `sources/file-hosts-and-torrents.md` | The two time-outs of Mamont in numbers | One short trap in the table of FTP searches |
| `sources/file-hosts-and-torrents.md` | A magnet link from a hash alone | The help of `lmt torrent info` |
| `sources/file-hosts-and-torrents.md` | "Open web folders": the web search for "index of" | `sources/web-search.md`, "Searches that find lost media", "Open folders on servers" |
| `sources/libraries-and-records.md` | "What these records prove", the general explanation | The table "Which record gives which fact" |
| `sources/libraries-and-records.md` | "Write each record as a finding" | `SKILL.md`, Records |
| `sources/libraries-and-records.md` | "Newspapers", the introduction (what a listing holds, local papers) | The table of facts, and "Search old newspapers" |
| `sources/libraries-and-records.md` | "A subscription is the user's decision", "A fee is the user's decision" | `SKILL.md`, People, money and downloads |
| `sources/libraries-and-records.md` | "Write that request as a draft for the user" | `SKILL.md`, People, money and downloads |
| `sources/libraries-and-records.md` | The number and the filing year of the patent of Panic Pete | Removed: an example. The number stays in the command, and the formal title stays |
| `sources/libraries-and-records.md` | Copyright from the time of fixing, and no notice after 1 March 1989 | Removed: a general explanation. "Registration is voluntary, so no record proves nothing" stays |
| `sources/libraries-and-records.md` | The Virtual Card Catalog of the Copyright Office is offline | Removed: a dead source |
| `sources/libraries-and-records.md` | "Its service behind the page has no public documentation, so do not call it" | Removed: the text sends the agent to the browser or to the user |
| `sources/libraries-and-records.md` | The count of items of `copyrightrecords`, and "more than seven million descriptions" of ArchiveGrid | Removed: counts that do not help to decide |
| `sources/marketplaces.md` | "A purchase is the user's decision, and you spend no money", "A subscription is the user's decision" | `SKILL.md`, "People, money and downloads" |
| `sources/marketplaces.md` | "Search the country of origin" | `sources/marketplaces.md`, "Select the market", in the compact form |
| `sources/marketplaces.md` | "Give the user the link" after each refusal, in long form | `SKILL.md`, "Blocked pages and web content"; the short form stays for each site |
| `sources/marketplaces.md` | The channels of the eBay messages (e-mail, app, text message) | Removed: it does not help to decide |
| `sources/directories.md` | "Dead sites and web archives" | `sources/web-archives.md`: "A site that the Wayback Machine excludes", "Archives that list their captures", "National web archives", "Other web archives" and "Dead sites that somebody saved" |
| `sources/directories.md` | The command that reads a page of the Archive Team wiki | `sources/web-archives.md`, "Dead sites that somebody saved" |
| `sources/directories.md` | "Collections of the Internet Archive" (ML23) | `sources/internet-archive.md`, "Find a collection", with an `ia` line in place of the `curl` line |
| `sources/directories.md` | Wikipedia limits fast requests | `sources/wikis.md`, "Pace, limits and traps" |

## The candidates

| File | ID | Place in the skill, or the reason why it stayed out |
| --- | --- | --- |
| `sources/web-search.md` | DS1 | "Select the search", the entry "Wiby" |
| `sources/web-search.md` | DS2 | Its home is `sources/directories.md`, "Search tools" |
| `sources/web-search.md` | ML20 | Its home is `sources/directories.md`, "Search tools" |
| `sources/web-search.md` | Fact: a built-in search ignores `site:` | "Select the search", the trap of "The built-in web search" |
| `sources/web-archives.md` | E10 | "A site that the Wayback Machine excludes" |
| `sources/web-archives.md` | ML1, ML24, GW1, GW2 | "Dead sites that somebody saved" |
| `sources/web-archives.md` | ML2 | "A site that the Wayback Machine excludes" |
| `sources/web-archives.md` | ML3 | "Archives that list their captures" |
| `sources/web-archives.md` | ML11, SK20, SK21 | "National web archives"; the UK Web Archive is in "Archives that list their captures". No row for Japan |
| `sources/web-archives.md` | ML25 | "Dead sites that somebody saved", one line. It is a list on web archives, so it is not in `sources/directories.md` too |
| `sources/web-archives.md` | SK10, SK11 | "Other web archives" |
| `sources/web-archives.md` | SK23 | "List the captures", "An old web directory" |
| `sources/web-archives.md` | GW25 | "List the captures", "The feed of a site or a blog" |
| `sources/web-archives.md` | TL15, TL19 | "Files from an archive" |
| `sources/web-archives.md` | TL18, TL-J3 | "Read a capture", "Each changed version of a page" |
| `sources/web-archives.md` | TL-J4 | "Media inside an archived site", steps 2 to 5 |
| `sources/web-archives.md` | DS13 | "Other web archives", and step 4 of the section on excluded sites |
| `sources/web-archives.md` | Closed collections of Archive Team | "Dead sites that somebody saved" tells to read the captures with `lmt wayback`; the closed files are in `sources/internet-archive.md` |
| `sources/web-archives.md` | `--mime` on a very large host | "List the captures", the trap of "Files of one type" |
| `sources/web-archives.md` | SK22 (Megalodon) | Not here: it belongs to `regions/japan.md` |
| `sources/internet-archive.md` | SK7 | "Collections by kind": `vhsvault` and its parts |
| `sources/internet-archive.md` | PC5 | "Collections by kind": the collections of commercials and trailers |
| `sources/internet-archive.md` | SK8, FT19 | "Collections by kind": `community_media`, and the row about identifiers with a prefix |
| `sources/internet-archive.md` | FT1 | "Collections by kind": `tvarchive` |
| `sources/internet-archive.md` | MA20 | "Collections by kind": `netlabels`, `hiphopmixtapes` |
| `sources/internet-archive.md` | GW29 | "Collections by kind": `tucows` |
| `sources/internet-archive.md` | SK5 | "Collections by kind": `stage6`, `yahoovideo_rewind` |
| `sources/internet-archive.md` | GW14 | "Discmaster", the entry "Other names of the file" |
| `sources/internet-archive.md` | ML23 | "Find a collection" |
| `sources/internet-archive.md` | `mediahistory` | Its home is `sources/libraries-and-records.md` |
| `sources/video-sites.md` | SK2 | "Dead video sites", "Blip.tv". The index has JSON files, so a `curl` line reads it with no browser |
| `sources/video-sites.md` | SK3 | "Dead video sites": the table, "A large host", and "Justin.tv and Periscope". The closed files of Archive Team are in `sources/internet-archive.md`, "Traps". Viddy stayed out, because no check found a capture of one video |
| `sources/video-sites.md` | SK4 | "Dead video sites", "Veoh" |
| `sources/video-sites.md` | SK5 | "Dead video sites", "The titles of Stage6 and Yahoo Video": a pointer to the collections of the Internet Archive |
| `sources/video-sites.md` | SK19 | "Other video sites", with the row "PeerTube servers" |
| `sources/video-sites.md` | SK27 | "Recover a video when you have its ID", step 5, with a request that gets one video |
| `sources/video-sites.md` | RF12 | "Other video sites", the last entry, with JustWatch for the search by country |
| `sources/video-sites.md` | GW22 | "Videos that hold a part of the media", "Recordings of trade shows" |
| `sources/video-sites.md` | ML9 | "Start yt-dlp": one line on `--list-extractors`. The list has its home in the directory |
| `sources/video-sites.md` | ML18 | "Recover a video when you have its ID", last line: a pointer to the directory of lists |
| `sources/wikis.md` | RF22 | "The Lost Media Wiki", "How other people found media of the same kind" |
| `sources/wikis.md` | RS7 | "The Lost Media Wiki", "Articles of one country" |
| `sources/wikis.md` | GW25 | "Dead wikis", step 3. `/feed/` is a form of blogs and not of MediaWiki, so it is not here |
| `sources/wikis.md` | DS51 | "VIAF: the forms of a name" |
| `sources/wikis.md` | DS108, DS109 | `sources/directories.md`, "Other sites by kind" |
| `sources/wikis.md` | ML21 | `sources/directories.md`, "Film, TV and sound archives" |
| `sources/wikis.md` | E7 | "Page text", "Many pages in one request", and "Pace, limits and traps" |
| `sources/wikis.md` | E1, CP7 | "Search" and "The Lost Media Wiki". The earlier text was correct |
| `sources/lost-media-community.md` | CP14 | "The leads inside an article" |
| `sources/lost-media-community.md` | CP28 | "What the communities do not call lost" |
| `sources/lost-media-community.md` | RF14, CP23, and row 8 of the summary (RA2, RA3, RA4, RA15, RA31, RS1, RS26, RE29) | "Where to check first", step 3, in words; the addresses belong to the region files |
| `sources/lost-media-community.md` | DS101, DS95 | Home in `sources/directories.md`; "Other communities" points to it by the subject |
| `sources/lost-media-community.md` | DS83 | "When Arctic Shift is down", one line by the subject |
| `sources/lost-media-community.md` | E2 | Read a page of the wiki of a subreddit: the line keeps the slashes, and the text gives the reason |
| `sources/lost-media-community.md` | E3 | "When Arctic Shift is down" |
| `sources/forums-and-old-web.md` | SK1 | "Usenet": the table of groups, the entry "The posts of tape traders", the `curl` line, and the table of the mbox files. `alt.tv.commercials`, `rec.video.marketplace` and `alt.video.tape-trading.pal` are there too |
| `sources/forums-and-old-web.md` | GW23 | "Bulletin board systems" |
| `sources/forums-and-old-web.md` | TL17 | "Picture sites, blogs and imageboards", with a tested line |
| `sources/forums-and-old-web.md` | DS106 | "Mailing lists", with the tested form of the search and of the date range |
| `sources/forums-and-old-web.md` | DS94 (E8) | "Social sites", "Old posts of X" |
| `sources/forums-and-old-web.md` | DS93 | `sources/directories.md`, "Other sites by kind" |
| `sources/forums-and-old-web.md` | DS95, DS99 | `sources/directories.md`, "Discord servers, Telegram channels and subreddits". The table of "Social sites" has one short reference by subject for each |
| `sources/forums-and-old-web.md` | E4 | The earlier text was correct: it is a trap in "Yahoo Groups" |
| `sources/file-hosts-and-torrents.md` | SK12, GW12 | "Dead FTP servers" |
| `sources/file-hosts-and-torrents.md` | SK13 | "Dead file hosts" |
| `sources/file-hosts-and-torrents.md` | SK24 | "File hosts": the table, "The API of Webshare", and "The Czech hosts and the law" |
| `sources/file-hosts-and-torrents.md` | SK26 | "Open web folders" |
| `sources/file-hosts-and-torrents.md` | GW24 | "FTP servers", "The server of a company" |
| `sources/file-hosts-and-torrents.md` | TL11 | "Routes for the user", "An old ZIP file with a lost password" |
| `sources/file-hosts-and-torrents.md` | DS83 | "Large data sets as torrents" |
| `sources/file-hosts-and-torrents.md` | DS84 | Its home is the table of `sources/directories.md` |
| `sources/file-hosts-and-torrents.md` | DS89 | "FTP servers", the table |
| `sources/file-hosts-and-torrents.md` | DS91 | "File hosts", the table |
| `sources/file-hosts-and-torrents.md` | ML18 | Its home is `sources/directories.md`, "Search tools" |
| `sources/file-hosts-and-torrents.md` | Too thin: Usenet | "Usenet binaries", with the search address of Binsearch |
| `sources/file-hosts-and-torrents.md` | Too thin: SoulSeek | "Routes for the user": open the full shared folder |
| `sources/file-hosts-and-torrents.md` | Real find 43 | "File hosts", "A file that was on Uloz.to" |
| `sources/file-hosts-and-torrents.md` | Handbook, row 64, Zálohuj.si | Stayed out: `zalohuj.si` now goes to a guide on backups, and not to a file host |
| `sources/file-hosts-and-torrents.md` | GW13 | Not here: it belongs to `media/games-and-web.md` |
| `sources/libraries-and-records.md` | E6, TQ01 | "The catalogue of the Library of Congress" |
| `sources/libraries-and-records.md` | TQ02 | "Copyright deposits" |
| `sources/libraries-and-records.md` | TQ07 | "Copyright deposits" |
| `sources/libraries-and-records.md` | FT10 | "Copyright records", episodes that never aired |
| `sources/libraries-and-records.md` | MA5 | "Copyright records", the writer of a song |
| `sources/libraries-and-records.md` | FT11, TQ05 | "Copyright deposits", the text of a silent or an early sound film |
| `sources/libraries-and-records.md` | FT12, TQ04 | "Film licence files" |
| `sources/libraries-and-records.md` | PC17, ML4, ML13 | Their home is `sources/directories.md`. One line in "Newspaper archives" sends the reader there by the subject |
| `sources/libraries-and-records.md` | PC18, DS57 | "Newspaper archives", Elephind |
| `sources/libraries-and-records.md` | DS55 | "Newspaper archives", the British Newspaper Archive |
| `sources/libraries-and-records.md` | DS58, DS59 | Their home is `sources/directories.md` |
| `sources/libraries-and-records.md` | DS47 | "Library catalogues and archives", KVK |
| `sources/libraries-and-records.md` | DS48 | "Library catalogues and archives", Library Hub Discover |
| `sources/libraries-and-records.md` | RS6 | "Newspaper archives", the two rows of the Global Press Archive |
| `sources/libraries-and-records.md` | FT26 | "Programme guides and trade papers", TV Guide |
| `sources/libraries-and-records.md` | FT6 | "Programme guides and trade papers", Lantern and `collection:mediahistory` |
| `sources/libraries-and-records.md` | MA21, RO13, PC6 | "Programme guides and trade papers", World Radio History, one entry |
| `sources/libraries-and-records.md` | RF19 | "Newspaper archives", the student newspaper; "Microfilm and interlibrary loan", tapes by loan |
| `sources/libraries-and-records.md` | RS5 | One line in "Newspaper archives"; the titles belong to the region files |
| `sources/libraries-and-records.md` | RS39 | Not here: it belongs to the region files |
| `sources/libraries-and-records.md` | RO24, RO34, DS54 | Not here: they belong to the region files |
| `sources/libraries-and-records.md` | DS49 | Not here: it belongs to `regions/uk-and-ireland.md` |
| `sources/libraries-and-records.md` | RF1 | "Copyright deposits". The list of titles that the Library holds belongs to `media/film-and-tv.md` |
| `sources/marketplaces.md` | SK14 | 'A "wanted" advertisement' |
| `sources/marketplaces.md` | SK15 | "The words of the search" (the origin) and "Charity shops, estate sales and local lots" |
| `sources/marketplaces.md` | SK16 | "Charity shops, estate sales and local lots", with the pace of 120 s |
| `sources/marketplaces.md` | SK17 | "Sold and expired listings" |
| `sources/marketplaces.md` | SK18, DS45 | Home in `sources/directories.md`; this file points to it by the subject |
| `sources/marketplaces.md` | RF18 | "The words of the search" |
| `sources/marketplaces.md` | FT9 | "The words of the search" |
| `sources/marketplaces.md` | DS44 | "Auction houses" |
| `sources/marketplaces.md` | WorthPoint route | "Search one site through a search engine" and "Sold and expired listings" |
| `sources/marketplaces.md` | RE10, DS33, DS34 | Home in `sources/directories.md`; "Select the market" points to it by the subject |
| `sources/marketplaces.md` | RA5, RA16, RS17 | Not here: they belong to the region files |
| `sources/directories.md` | ML4, ML13, PC17, DS58, DS59 | "Newspapers" |
| `sources/directories.md` | ML5, ML6, ML12, ML17, ML21, ML22 | "Film, TV and sound archives" |
| `sources/directories.md` | ML14, ML15, ML16 | "Lost films and lost TV" |
| `sources/directories.md` | ML7, ML10 | "Music, games and commercials" |
| `sources/directories.md` | ML8 | "Music, games and commercials", with a complete command |
| `sources/directories.md` | ML9 | "Video sites" |
| `sources/directories.md` | ML18, ML20, DS2 | "Search tools" |
| `sources/directories.md` | ML19 | "Search tools" |
| `sources/directories.md` | ML1, ML2, ML3, ML11, ML24, ML25, DS13 | `sources/web-archives.md`, the one home of the web archives |
| `sources/directories.md` | ML23 | `sources/internet-archive.md` |
| `sources/directories.md` | DS9, DS50, DS71, DS72, DS84, DS93, DS108, DS109, DS115 | "Other sites by kind" |
| `sources/directories.md` | DS34, DS42, DS45, DS46, DS73 | "Markets by country" and "Search over many markets" |
| `sources/directories.md` | DS101 | "Discord servers, Telegram channels and subreddits" |
| `sources/directories.md` | DS94 | `sources/forums-and-old-web.md` has it |
| `sources/directories.md` | DS23 | Not here: it belongs to `media/film-and-tv.md` |

## Facts of the records that a check changed

- TQ01: one answer of the search service of the Library of Congress is not limited to 50 records.
  A request for 300 gave 300.
- FT6: `lantern.mediahist.org` answered a script, and the skill has a line for its search.
  After some requests on the same day, it gave HTTP 403.
- FT19: only some stations use one prefix for their items.
  The items of `wcatv` have random identifiers.
- SK3: the Wayback Machine excludes Justin.tv and Periscope, so it is not a route to their videos.
- SK5: the video files of Stage6 are closed, but their small animated pictures are public.
- SK27: one small request gets the annotations of one video, so no large download is necessary.
- SK24: 4shared and Binsearch give results to a plain request, and Webshare has a documented interface that needs no account.
- SK20: the list of the UK Web Archive answers, but a capture gives HTTP 451.
  The reader must go to a library.
- DS51: the name search of VIAF gives JSON only with the header `Accept: application/json`.
- DS106: a range of dates works only as `date:[20060101 TO 20081231]`.
  Another form gives 0 results and no error.
- E7: one request for many titles works with `prop=revisions`, and not with the full text of `prop=extracts`.
- Arctic Shift is down.
  Its owner wrote on 2026-12-21, in [issue 99](https://github.com/ArthurHeitmann/arctic_shift/issues/99) of the project, that it will probably return, with no date.
  On 2026-12-18 the owner wrote that Reddit blocks a part of the collection.
  So the archive has no posts after 2026-12-17.
- The option `--uniques-only` of `waybackpack` stops with an error, so the skill gives `--collapse digest`.

## Lines with no good live check

The service did not answer, or its answer needs a person.
Each of these needs a check before the release.

- `ia search --fts`: "temporarily unavailable" in each try.
- The table row of BAnQ in Québec: it gave a list one time, and a challenge page after some requests.
- The lines for `lmt commoncrawl`: the index gave HTTP 504.
- `lmt wayback` for `twitter.com/lostmediawiki/status/`, for the feed of `lostmedia.wikia.com`, and for a thread of Reddit: the archive closed the connection.
- Each line for Arctic Shift.
- `lmt search` with `--engines 'google cse'`, and with `date:` on Yandex: the engines refused or gave a time-out.
- Some address forms in the table of dead video sites: V Live, LiveLeak, Vidme, and a user of Plays.tv.
  They come from the wiki and the scripts of Archive Team.
- `lmt torrent info` for the Reddit data set, and the tool bkcrack.
- The result pages of ODCrawler, of the Zippyshare search, of ShopGoodwill and of `quiteaplaylist.com`, which need a browser.
- The text search of a collection of Archive-It, and the player of Vimeo.
