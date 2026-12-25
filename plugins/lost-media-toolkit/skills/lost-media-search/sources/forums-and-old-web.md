# Forums and the old web

This file tells how to find niche forums, Usenet posts, bulletin boards, mailing lists and social posts about the media.
It also tells how to recover them when the site is dead.

- Find a forum by its software
- Read and recover a forum
- Usenet
- Bulletin board systems
- Mailing lists
- Yahoo Groups
- Picture sites, blogs and imageboards
- Social sites

A post can give a broadcast date, the name of a person who has a copy, or a link to a file.
Search the places of the era of the media first.

## Find a forum by its software

Each forum software makes addresses of a fixed form, and most forums show the name of the software at the bottom of each page.
To find forums that you do not know, use the built-in web search.
Add one of these marks to the words of the media.

| Software | Words at the bottom of a page | Address of a thread | Address of a board |
| --- | --- | --- | --- |
| phpBB | `"powered by phpBB"` | `viewtopic.php?t=<n>`, `viewtopic.php?p=<post>` | `viewforum.php?f=<n>` |
| vBulletin 3 | `"powered by vBulletin"` | `showthread.php?t=<n>`, `archive/index.php/t-<n>.html` | `forumdisplay.php?f=<n>` |
| vBulletin 4 | `"powered by vBulletin"` | `/threads/<n>-<words>` | `/forums/<n>-<words>` |
| XenForo | `"XenForo"` | `/threads/<words>.<n>/`, `/page-2` for the second page | `/forums/<words>.<n>/` |
| Invision (IPB) | `"Invision Community"`, `"Invision Power Board"` | `index.php?showtopic=<n>`, `/topic/<n>-<words>/` | `index.php?showforum=<n>`, `/forum/<n>-<words>/` |
| SMF | `"Powered by SMF"` | `index.php?topic=<n>.0`, where the number after the dot is the first post of the page | `index.php?board=<n>.0` |
| MyBB | `"Powered by MyBB"` | `showthread.php?tid=<n>` | `forumdisplay.php?fid=<n>` |
| ProBoards | `site:proboards.com`, or the name of the forum | `<forum>.proboards.com/thread/<n>/<words>`, `?page=2` for the second page | `/board/<n>/<words>` |
| Discourse | `"Discourse"` | `/t/<words>/<n>` | `/c/<words>` |

- **Many programs in one query.**
  Combine the marks, for example `"<words>" (inurl:viewtopic OR inurl:showthread OR inurl:showtopic)`.
  Trap: the search does not obey each operator, so check that the results are forum threads.
- **A forum on a hosted service, such as ProBoards.**
  Search with the name of the service as a word, and also with `site:` and its domain.
  Trap: a hosted forum can have its own domain, and then `site:` misses it.
- **A forum that changed its software.**
  It often keeps the numbers of its threads, so put the old thread number in the new form of the address.
- **BoardReader (`boardreader.com`).**
  It searches the posts of many forums.
  Trap: it shows its results only in a browser with scripts (checked 2026-12).
  So use a browser.

## Read and recover a forum

When the forum or the thread is dead, use these routes in this order:

1. **The archived copy of the thread in the Wayback Machine.**
   If you do not know the address, start from the archived home page.
   Go to the board, and then to the thread.
   Trap: different pages have captures from different dates, so expect gaps.
2. **The light version of a vBulletin forum**, `archive/index.php/t-<n>.html`.
   It has the full text of a thread on few pages, and an archive often has it when it does not have the normal pages.
3. **A static mirror.**
   A copy program often changes the `?` of an address to `@`, for example `viewtopic.php@p=597709.html`.
   So search the old address with `@` in place of `?`.
4. **A scraper copy**: a site that copied threads to show advertisements next to them.
   Search a distinctive sentence of the thread in quotes.
   Trap: a scraper copy can change the title and the names of the users, and it often drops the images.
   So record that the source is a copy.
   Find the original date and author in an archived copy when you can.
5. **Quotes in other places**: a Reddit post, a blog post, or a video about the thread.

When a live forum refuses a script, also search it with `site:<forum domain>`.

## Usenet

Usenet has posts from 1981, and most of its discussion of media is from before about 2003.
These groups hold most of that discussion:

| Group | Subject |
| --- | --- |
| `alt.video.tape-trading`, `alt.video.tape-trading.pal` | Traders of home recordings of TV, with "wanted" posts and trade lists |
| `rec.video.marketplace` | Video tapes and video equipment for sale and "wanted" |
| `rec.arts.tv`, `alt.tv.<show>` | Television, with a group for many shows |
| `alt.tv.commercials` | Commercials |
| `rec.arts.movies.*` | Film |
| `rec.arts.animation`, `alt.animation.*` | Animation |
| `rec.music.*` | Music |
| `rec.games.*`, `comp.sys.*` | Games, computers and their software |
| `alt.binaries.*` | Files; the files are gone, but the posts name them |

- **The posts of tape traders.**
  Search `alt.video.tape-trading` for the title, and for `wanted`, `WTD`, `"for trade"` and `"trade list"`.
  A trade list proves that a home recording existed, and it often gives the generation and the format of the tape.
  The trader is a contact, so look for the current address of the person.
  Many posts give only a link to a trade list on a personal page, so read that page in a web archive.

### Google Groups

Google Groups holds the old Usenet posts, and it stopped new ones on 2024-02-22.
You can read them with no account (checked 2026-12).

- **Search one group.**
  The operators `before:` and `after:` take a date in the form `YYYY/MM/DD`, and they work in a group search (checked 2026-12):

```bash
curl -sG -A "lost-media-toolkit" "https://groups.google.com/g/alt.video.tape-trading/search" --data-urlencode 'q="trade list" before:2002/01/01'
```

- **Read the result.**
  It is an HTML page of about 1 MB with 30 threads.
  Save it, and `lmt text <HTML file>` gives the first lines and the address of each thread.
  A thread has the address `https://groups.google.com/g/<group>/c/<thread>`, and a message has `/m/<message>` after it.
- **Search all groups.**
  This search sends a reader with no account to the log-in page (checked 2026-12).
  So search a named group, search with `site:groups.google.com`, or give the user the query.
- **Spam.**
  Many groups are full of spam in their last years, so add `before:` to the query.
- **An old link that does not open.**
  Change it to the new form:

| Old form | New form |
| --- | --- |
| `groups.google.com/forum/#!topic/<group>/<thread>` | `groups.google.com/g/<group>/c/<thread>` |
| `groups.google.com/forum/#!msg/<group>/<thread>/<message>` | `groups.google.com/g/<group>/c/<thread>/m/<message>` |
| `groups.google.com/forum/#!forum/<group>` | `groups.google.com/g/<group>` |

- **An older link**, such as `groups.google.com/group/<group>/browse_thread/thread/<id>` or a Deja News link.
  It has a different kind of ID, so search an exact sentence of the post in the group.

### Usenet on the Internet Archive

Use these copies when Google Groups does not have a group, or for a full pass with a text search.
They are mbox files, which are plain text.

- **The collection `usenethistorical`.**
  It has one item for each top-level name, with one file for each group.

| Item | File | Size (checked 2026-12) |
| --- | --- | --- |
| `usenet-alt` | `alt.video.tape-trading.mbox.zip` | 113 MiB |
| `usenet-alt` | `alt.tv.commercials.mbox.zip` | 25 MiB |
| `usenet-rec` | `rec.video.marketplace.mbox.zip` | 32 MiB |
| `usenet-rec` | `rec.arts.tv.mbox.zip` | 157 MiB |

- **Get and search a file.**
  These lines search the posts of the group on commercials (checked 2026-12):

  ```bash
  uvx --from internetarchive ia download usenet-alt alt.tv.commercials.mbox.zip --destdir files
  unzip -p files/usenet-alt/alt.tv.commercials.mbox.zip | grep -a -i -B2 -A8 "<words>"
  ```

- **The collection `giganews`.**
  It has items such as `usenet-rec.arts`, with dated `.mbox.gz` files for each group (checked 2026-12).

## Bulletin board systems

Some bulletin board systems still run, and some hold file areas from the 1990s.
Use them for old software, shareware, demos and text files.

- **The Telnet BBS Guide.**
  `https://www.telnetbbsguide.com/bbs/list/brief/` gives the name and the telnet address of each system that runs (checked 2026-12).
  Give the user the addresses of the systems that fit the computer and the era of the media.
  The user connects with a telnet program, makes an account, and looks in the file areas.
  Trap: a file area can hold illegal copies and malware, so tell the user this risk before the user connects.

## Mailing lists

- **The Mail Archive (`https://www.mail-archive.com/`).**
  It searches the posts of many lists, with some Google Groups, for example lists about TV and experimental film (checked 2026-12).
  `l=all` searches all lists, and `l=<list>@<domain>` searches one list.
  The query also takes `subject:`, `from:` and a range of dates:

  ```bash
  curl -sG -A "lost-media-toolkit" https://www.mail-archive.com/search --data-urlencode l=all --data-urlencode 'q="unaired pilot" date:[20060101 TO 20081231]'
  ```

  Trap: another form of the range, such as `20060101..20081231`, gives 0 matches and no error.

- **The archive of one list on Mailman.**
  Guess its address on the site of the project or the fan club: `/pipermail/<list>/` (Mailman 2) or `/archives/list/<list>@<domain>/` (Mailman 3).

- **The archive of a list from one of its messages.**
  Read the `List-Archive` header of the message, which gives the address.

- **Groups.io.**
  It sends a script to a check page (checked 2026-12), so search with `site:groups.io`, or use a browser.

## Yahoo Groups

Use it for fan mailing lists from about 1998 to 2010.
Yahoo removed all messages on 2019-12-14.

- **The web pages of a group in the Wayback Machine.**
  Look for archived addresses under `groups.yahoo.com/neo/groups/<group>/` and under the older form `groups.yahoo.com/group/<group>/`.
  A message has the address `groups.yahoo.com/neo/groups/<group>/conversations/messages/<n>`.
  Trap: for many groups, the archive holds only the page `info`.
- **The raw captures.**
  The collection `archiveteam_yahoogroups` on the Internet Archive holds them, for archive tools.
  The title of an item is a date and not a group, so use the archived web pages first.
  Trap: the files of the item `Yahoo_Groups_Metadata` are private, so you cannot search the group names there (checked 2026-12).
- **A former member.**
  Members got exports of their groups before the end, and these are not public.
  So a former member of the group is a possible contact.

## Picture sites, blogs and imageboards

Use these indexes for a picture, such as a scan, a photo of a set or fan art.
Select the ones that fit the media.
In a web address, write the words in URL form.

| Index | Address | Answer | Trap | Checked |
| --- | --- | --- | --- | --- |
| Openverse: free pictures, most of them from Flickr | `https://api.openverse.org/v1/images/?q=<words>&page_size=10` | JSON, with the title, the author and the page of each picture. `&page=2` gives the next results. | A larger page can cut the answer in a fetch tool. | 2026-12-23 |
| Flickr: photos of places, studios and shops, and scans | `https://www.flickr.com/search?text=<words>` | HTML, with about 25 titles in the data of a script | The text of the page has no titles, so read its source, or use a browser. | 2026-12-23 |
| Wikimedia Commons: photos of places, people and objects, and scans, with a free licence | `lmt wiki search commons.wikimedia.org 'filetype:bitmap <words>' --namespace 6` | The title and the page of each file | The search can be too busy, with the error `cirrussearch-too-busy-error`: repeat it later. | 2026-12-23 |
| Pixiv, Japan: fan drawings | `https://www.pixiv.net/ajax/search/illustrations/<words>?word=<words>&order=date_d&mode=all&p=1&s_mode=s_tag_full` | JSON, with about 60 drawings and the total. The page of a drawing is `https://www.pixiv.net/artworks/<id>`. | It searches full tags, so use the Japanese title. A fetch tool can cut the long answer. | 2026-12-23 |
| DeviantArt: fan art, and art of people in the industry | `https://www.deviantart.com/search?q=<words>` | HTML, with 24 links | The next page needs an account. | 2026-12-23 |
| ArtStation: art of cancelled games and films, by the artist | `https://www.artstation.com/api/v2/search/projects.json?query=<words>&page=1&per_page=20` | JSON, with the total and the page of each work | Many results have only one of the words. | 2026-12-23 |
| Pinterest: copies of pictures whose first page is gone | `lmt search '<words>' --site pinterest.com` | The results of the web search | The site refuses a script (HTTP 403). | 2026-12-23 |

- **gallery-dl, for the pictures of a public page.**
  Use it when `yt-dlp` does not read the site.
  It is for a blog, a photo album or a thread with many scans or frames.
  It read a blog of Blogger, an account of Flickr, a gallery of Listal and a thread of `desuarchive.org` (checked 2026-12).
  List the addresses of the first pictures before you download, here of a blog:

  ```bash
  uvx gallery-dl --config-ignore --no-input -a "lost-media-toolkit" -g --range 1-20 "blogger:https://fourcolorshadows.blogspot.com/"
  ```

  `uvx gallery-dl --list-extractors` gives the sites with an example of each address.
  Put `blogger:` only before the address of a blog of Blogger.
  Use it with no log-in and no cookies, and only on a site that answers a plain request.
  Trap: with no `-a`, it sends the name of a browser.

- **Old threads of 4chan.**
  Read a thread or the first page of a board at `https://desuarchive.org/`, for example `/co/` for cartoons and comics.
  Trap: its search gives a challenge page, and gallery-dl gave no result for a full board in 60 s (checked 2026-12).
  So search with `site:desuarchive.org`, and give gallery-dl the address of one thread.

## Social sites

A copy of deleted media can survive here, because users shared it again.

Search first with `site:` and the domain, for example `site:x.com`, and then use these techniques.
The file about blind spots tells what you cannot read on each site, and what the user can do there.

- **A known post of X or Bluesky.**
  The official oEmbed address gives the text, the author and the date (checked 2026-12): `https://publish.x.com/oembed?url=<address of the post>` and `https://embed.bsky.app/oembed?url=<address of the post>`.
  Trap: a long post can be cut.
- **Tags of Mastodon.**
  `https://mastodon.social/api/v1/timelines/tag/<tag>?limit=20` gives the newest posts with a tag, and it needs no key (checked 2026-12).
  Use one word, such as `lostmedia`.
  Trap: it has only the posts that this server knows.
- **Archived posts of a public Facebook group or a TikTok account.**
  The Wayback Machine has some pages that a log-in wall hides now (checked 2026-12).
  List them with `lmt archive list "facebook.com/groups/<name>/" --match prefix --collapse urlkey`.
  For TikTok, use the address `tiktok.com/@<name>/video/`.
  The text of a post or the caption of a video is in the data of the page.
- **A deleted post of Tumblr.**
  A reblog copies the post, with its text and its media, to another blog, and it survives when the first blog closes.
  Search a distinctive sentence of the post, or the name of the first blog.
- **Collector blogs on Tumblr.**
  Follow their links to photo albums and personal sites that a search does not show.
- **Groups on Facebook for old local TV or the nostalgia of an era.**
  Many are only there.
  For a closed group, the user joins, and gives the reason in the join request.
- **Old posts of X.**
  The web archives have them under the old name of the site, with addresses such as `twitter.com/<account>/status/<number>`.
  List the captured posts of an account, here `lostmediawiki`:

```bash
lmt archive list "twitter.com/lostmediawiki/status/" --match prefix --collapse urlkey
```

- **The posts of a public channel of Telegram.**
  Read the preview at `https://t.me/s/<channel>`.
  The parameter `q` searches the posts of the channel, and `before=<post number>` gives older posts:

  ```bash
  curl -sG -A "lost-media-toolkit" "https://t.me/s/telegram" --data-urlencode "q=stories"
  ```

  Each post has the attribute `data-post` with the channel and the post number, and its date is in the `time` element.
