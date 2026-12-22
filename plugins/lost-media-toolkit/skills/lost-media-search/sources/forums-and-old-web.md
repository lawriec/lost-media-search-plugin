# Forums and the old web

This file tells how to find niche forums, Usenet posts, mailing lists and social posts about the media, and how to recover them when the site is dead.

- Find a forum by its software
- Read and recover a forum
- Usenet
- Mailing lists and Yahoo Groups
- Social sites

People talked about media in places that a general search ranks low: small forums, newsgroups and mailing lists.
A post there can give a broadcast date, a name of a person who has a copy, or a link to a file.
Search the places of the era of the media first, because the people who discussed it then used those places.

## Find a forum by its software

Each forum software makes addresses of a fixed form, and most forums show the name of the software at the bottom of each page.
Add one of these marks to the words of the media in the built-in web search, to find forums that you do not know.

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

- Combine the marks of several programs in one query, for example `"<words>" (inurl:viewtopic OR inurl:showthread OR inurl:showtopic)`.
  The built-in web search does not obey each operator, so check that the results are forum threads.
- A forum on a hosted service, such as ProBoards, often has its own sub-domain or its own domain.
  A `site:` search with the domain of the service can miss these forums, so also search with the name of the service as a word.
- When a forum changes its software, it often keeps the numbers of its threads.
  So an old address with a thread number can lead to the new address of the same thread.
- BoardReader (`boardreader.com`) searches the posts of many forums, but it shows its results only in a browser with scripts (checked 2026-12).
  Use it with the browser of the harness, when it has one, or give the user the query.

## Read and recover a forum

When the forum or the thread is dead, use these routes in this order:

1. The archived copy of the thread in the Wayback Machine.
   If you do not know the address, start from the archived home page of the forum, and go to the board and then to the thread.
   Different pages have captures from different dates, so expect gaps.
2. The light version of a vBulletin forum, `archive/index.php/t-<n>.html`.
   It has the full text of a thread on few pages, so the archive often captured it when it did not capture the normal pages.
3. A static mirror.
   A mirror that a copy program made often changes the `?` of an address to `@`, for example `viewtopic.php@p=597709.html`.
   So search the old address with `@` in place of `?`.
4. A scraper copy.
   Some sites copied forum threads to show advertisements next to them.
   They are ugly, but they often keep the full text after the forum is dead.
   Search a distinctive sentence of the thread in quotes, to find such a copy.
   A scraper copy can change the title and the names of the users, and it often drops the images.
   So record that the source is a copy, and find the original date and author in an archived copy when you can.
5. Quotes in other places: a Reddit post, a blog post, or a video about the thread.

A forum can refuse automated readers, or it can disallow them in its `robots.txt`.
Then search it with the built-in web search and `site:<forum domain>`.

## Usenet

Usenet was the main discussion system of the internet from the early 1980s to the early 2000s.
For media of that era, the discussion of collectors and fans is often only there.

These groups hold most discussion of media:

| Group | Subject |
| --- | --- |
| `rec.arts.tv`, `alt.tv.<show>` | Television, with a group for many shows |
| `rec.arts.movies.*` | Film |
| `rec.arts.animation` | Animation |
| `rec.music.*` | Music |
| `rec.games.*`, `comp.sys.*` | Games, computers and their software |
| `alt.binaries.*` | Files; the files are gone, but the posts name them |

### Google Groups

Google Groups holds the old Usenet archive, with posts from 1981.
It stopped new Usenet posts on 2024-02-22, but the old posts stay readable with no account (checked 2026-12).

- Search one group with its search page.
  The operators `before:` and `after:` take a date in the form `YYYY/MM/DD`, and they work in a group search (checked 2026-12):

```bash
curl -sG -A "generic-research-client/1.0" "https://groups.google.com/g/rec.arts.tv/search" --data-urlencode "q=pilot before:1996/01/01"
```

- The result is an HTML page.
  Each thread has an address of the form `https://groups.google.com/g/<group>/c/<thread>`, and a message has `/m/<message>` after it.
- The `robots.txt` of Google Groups allows the pages of a group, but it disallows the search of all groups.
  So search a named group, or use the built-in web search with `site:groups.google.com`, or give the user the query for the search of all groups.
- Many groups are full of spam in their last years, so add `before:` to the query.

Old links to Google Groups often break, because the form of the address changed.
Repair them by hand:

| Old form | New form |
| --- | --- |
| `groups.google.com/forum/#!topic/<group>/<thread>` | `groups.google.com/g/<group>/c/<thread>` |
| `groups.google.com/forum/#!msg/<group>/<thread>/<message>` | `groups.google.com/g/<group>/c/<thread>/m/<message>` |
| `groups.google.com/forum/#!forum/<group>` | `groups.google.com/g/<group>` |

An older link, such as `groups.google.com/group/<group>/browse_thread/thread/<id>` or a Deja News link, has a different kind of ID.
For such a link, search an exact sentence of the post in the group.

### Usenet on the Internet Archive

The Internet Archive holds copies of many groups as mbox files, which are plain text.
Use them when Google Groups does not have a group, or for a full pass with a text search.

- The collection `usenethistorical` has one item for each top-level name, with one file for each group.
  For example, the item `usenet-rec` holds `rec.arts.tv.mbox.zip`, which is 157 MiB (checked 2026-12).
- The collection `giganews` has items such as `usenet-rec.arts`, with dated `.mbox.gz` files for each group (checked 2026-12).
- A file of a large group is large, so tell the user its size before you download it.
  Then search the text of the file for the words of the media.

## Mailing lists and Yahoo Groups

- A list on Mailman keeps its archive at `/pipermail/<list>/` (Mailman 2) or at `/archives/list/<list>@<domain>/` (Mailman 3).
  Guess these addresses on the site of the project or the fan club.
- Each message of a list has a `List-Archive` header, which gives the address of its archive.
- Groups.io sends automated readers to a check page (checked 2026-12).
  So find its posts with the built-in web search, `site:groups.io`, or give the link to the user.

Yahoo Groups was the main host of fan mailing lists from about 1998 to 2010.
Yahoo removed all messages on 2019-12-14 and closed the service on 2020-12-16.
Archive Team saved part of it (checked 2026-12):

- The capture of the web pages from 2019 plays back in the Wayback Machine.
  Look for archived addresses under `groups.yahoo.com/neo/groups/<group>/` and under the older form `groups.yahoo.com/group/<group>/`.
  A message has the address `groups.yahoo.com/neo/groups/<group>/conversations/messages/<n>`.
  For many groups, the archive holds only the page `info`, so a group name is not always a lead to its messages.
- The collection `archiveteam_yahoogroups` on the Internet Archive holds the raw files of these captures, for archive tools.
- The files of the item `Yahoo_Groups_Metadata` on the Internet Archive are private, so you cannot search the group names there (checked 2026-12).
- The exports that members got from Yahoo before the end are not public.
  A former member of the group can still have the messages, so a member is a possible contact.

## Social sites

Social sites often keep copies of media that the first host deleted, because users shared it again.
Most of them refuse automated readers.

| Site | State for an automated reader (checked 2026-12) | Route |
| --- | --- | --- |
| Tumblr | Its `robots.txt` disallows the crawlers of AI companies. | The built-in web search with `site:tumblr.com`, an archived copy, or the user |
| Facebook | It sends a reader to the login page. | The built-in web search with `site:facebook.com`; the user searches the groups |
| X | Its search gives no results without a login. | The built-in web search with `site:x.com`, an archived copy, or the user with the exact queries |
| Instagram | Its `robots.txt` disallows all readers. | The built-in web search with `site:instagram.com`, or the user |
| Discord | Each server needs a login. | The user joins and asks |
| Telegram | A public channel has a web preview, with no login. | Read the preview; the user searches for channels in the app |

- Tumblr: a reblog copies the post, with its text and its media, to the blog of the person who reblogs it.
  So a post often survives in reblogs after its author deleted it or closed the blog.
  Search a distinctive sentence of the post, or the name of the first blog, to find a reblog.
  Nostalgia and collector blogs on Tumblr also link to photo albums and personal sites that a general search does not show.
- Facebook: many groups for old local TV and for the nostalgia of an era are only on Facebook.
  A closed group needs the user to join, and the user writes the reason in the join request.
- X: the Wayback Machine has old posts under the old name of the site, `twitter.com`.
  List the captured posts of an account, here `lostmediawiki` (checked 2026-12):

```bash
lmt wayback "twitter.com/lostmediawiki/status/" --match prefix --collapse urlkey
```

- Telegram: read the preview of a public channel at `https://t.me/s/<channel>`.
  The parameter `q` searches the posts of the channel, and `before=<post number>` gives older posts:

```bash
curl -sG -A "generic-research-client/1.0" "https://t.me/s/telegram" --data-urlencode "q=stories"
```

- In the Telegram result, each post has the attribute `data-post` with the channel and the post number, and its date is in the `time` element.
