# Games and web works

This file tells where video games, apps, Flash works and other web works survive, and which databases show that a copy exists.

- Is there a dump
- Proof that a game existed
- Released games
- Sites by country and by machine
- Prototypes and cancelled games
- Delisted games and mobile apps
- Phone games before the app stores
- Flash works and web games
- Names of missing files
- Levels, mods and demos
- Files that the user runs
- Board games

Each address below answered a script (checked 2026-12), if its entry does not say something else.

## Is there a dump

A dump is a file with the data of a cartridge, a disc or a circuit board.
Look for a dump first, because the answer changes the next step:

| What the databases say | What it means | Next step |
| --- | --- | --- |
| An entry, with no mark | A dump exists, and other people have it. | Search for the exact file name and for the hash. |
| An entry with the mark "MIA" | A person made a dump, but the file is not public. | Look for the person who dumped it, and contact that person. |
| No entry | Probably nobody made a dump. | Look for a copy: a sale, a collector, the maker. |

- **Cartridges and other games with no disc.**
  The MIA report of No-Intro is one page with all systems.
  This line gives the system and the name of each game that fits:

```bash
curl -sL -A "lost-media-toolkit" "https://datomatic.no-intro.org/report_mia.html" | awk 'tolower($0) ~ /<h1>/ {s = $0} tolower($0) ~ /<h3>.*arkanoid/ {print s; print}'
```

- **Games that nobody dumped.**
  `https://wiki.no-intro.org/index.php?title=Undumped_Lists` has a list for each system, also for Leapster, V.Smile, N-Gage and Palm OS.
  Wait 10 s between requests to this site.
  Trap: some systems say only "All" or "Not yet created", and the lists can be out of date.
  So a game that is not in a list can still have no dump.
- **Discs, also CD-i, Video CD and Photo CD.**
  Search the title in Redump at `https://redump.info/discs?q=<title>`.
  A disc page gives the serial number, the barcode, the ring codes, the hashes and the name of the dumper, who is a contact.
  Trap: the old address `redump.org` gives no answer (checked 2026-12), and many pages still link to it.
- **A game on the disc of a magazine or a brand.**
  Redump also searches its notes on the contents of each disc: `https://redump.info/discs?advanced=1&contents=<title>`.
  Trap: the normal search does not read these notes.
- **Old computers.**
  TOSEC, `https://www.tosecdev.org/`, gives data files with the names and the hashes of software images.
- **Arcade games.**
  Search the title at `https://adb.arcadeitalia.net/lista_mame.php?lang=en&ricerca=<title>`.
  The database has the history, the flyer, the pictures and the clones of each game in the emulator MAME.
  With the short name from the result, get the data as JSON:

```bash
curl -sL --compressed -A "lost-media-toolkit" "https://adb.arcadeitalia.net/service_scraper.php?ajax=query_mame&game_name=pacman"
```

- **One machine at one place.**
  Some arcade prototypes are playable at one arcade only, such as the Galloping Ghost Arcade in Illinois.
  Read its list of games from `https://www.gallopingghostarcade.com/`, and ask for a recording of the screen.
- **An owner who does not permit a dump.**
  Record the refusal and its reason, and do not push, because a conflict can close a collection to all researchers.

## Proof that a game existed

- **A rating.**
  A rating shows that a publisher gave a build or a recording of the game to the board.
  With a rating, the status is "lost" and not "existence unconfirmed".
  The rating summary can describe scenes that no other source has.

| Board | Search address |
| --- | --- |
| ESRB, North America | `https://www.esrb.org/search/?searchKeyword=<title>` |
| PEGI, Europe | `https://pegi.info/search-pegi?q=<title>` |
| USK, Germany | `https://usk.de/?s=<title>` |
| CERO, Japan, from April 2004 | `https://www.cero.biz/search/search.cgi?name=<title>`, in the character set EUC-JP |
| Australia | `https://www.classification.gov.au/` gave a script no answer (checked 2026-12), so give the link to the user. |

Trap: a site does not show each old rating.
So ask the support of the board about a game that has no page.

- **The credits and the releases by region.**
  MobyGames, `mobygames.com`, names the developers, who are contacts.
  It refuses a script (checked 2026-12), so read an archived copy, or give the link to the user.
- **Magazines, press material and papers of developers.**
  The Video Game History Foundation has a full-text search at `https://archive.gamehistory.org/search?q=<words>`.
  Trap: a script gets the count of the results, but not their titles.
  Open the page in the browser of the harness, or give the link to the user.
- **Press discs.**
  They hold screenshots and clips of early builds, and of games that never came out.
  The foundation has 751 discs of the magazine *GamePro* from about 1995 to 2004, with disc images for download: `https://library.gamehistory.org/repositories/2/resources/219`.
  The Internet Archive has the collection `gamepresskits`:

```bash
uvx --from internetarchive ia search 'collection:gamepresskits AND zelda' -f title
```

## Released games

- **A game that the user cannot name.**
  Search the old posts of r/tipofmyjoystick for the machine, the year, the view and one unusual detail.
  The file about the lost media community tells how to search a subreddit.
  Then the user can post there.
- **Software on the Internet Archive.**
  Search with `mediatype:software`, because many of these items play in the browser.
- **Magazine discs.**
  A coverdisc or a covermount holds demos, shareware and early versions that are not available elsewhere.
  Search the Internet Archive for "coverdisc" or "covermount" with the name of the magazine.
  Search also the files inside its disc images, as the file about the Internet Archive tells.
- **Promotional discs.**
  A brand put its web game or its trailers on a DVD, a disc in a cereal box or a magazine disc.
  Such a disc has the full game when the site has only a part of it.
  Search the markets and Redump for the brand, and not for the game.
- **Trial versions.**
  An archived download site often holds the installer of a timed trial, which can contain the full game.
  Trap: an online installer gets its data from a server that is gone.
  So look for the offline installer, which is a much larger file.
  A change from a trial to a full game has a legal risk, so the user decides.
- **A game of a clone console.**
  The Bootleg Games Wiki, `bootleggames.fandom.com`, records bootleg games, "N-in-1" cartridges and cheap handhelds.
  Its pages refuse a script (HTTP 403, checked 2026-12), but its wiki API answers: `https://bootleggames.fandom.com/api.php`.
- **An online game.**
  The client can survive without its server.
  When the client does not start a game, record it as one part of the game.
  Then look for a group that makes a new server.

## Sites by country and by machine

A game that is lost in English can be on one of these sites.
Their copies usually have no licence, so tell the user.

| Place or machine | Site | Search |
| --- | --- | --- |
| Russia | `https://www.old-games.ru/` | Its search needs scripts: search with `site:old-games.ru`, also with the Russian title. |
| France | `https://www.abandonware-france.org/` | The line below |
| Spain, home computers and PC | `https://computeremuzone.com/` | Its search needs scripts: search with `site:computeremuzone.com`. It also has a list of wanted material. |
| Spain, arcade machines | `https://www.recreativas.org/` | The line below. It has flyers and manuals too. |
| ZX Spectrum | `https://spectrumcomputing.co.uk/` | `https://spectrumcomputing.co.uk/list?inc_xrt=0&quick=s&text=<title>` |

```bash
curl -sL -A "lost-media-toolkit" -d search=1 --data-urlencode "keywords=A320" "https://www.abandonware-france.org/ltf_abandon/ltf_listes_jeux.php"
curl -sL -A "lost-media-toolkit" --data-urlencode "fnombre=gaelco" "https://www.recreativas.org/buscar"
```

## Prototypes and cancelled games

| Project | What it holds |
| --- | --- |
| Hidden Palace, `hiddenpalace.org` | Prototypes, source code, development hardware and artwork, with one page for each prototype. Its wiki API is at `https://hiddenpalace.org/w/api.php`. |
| Redump | Discs with the tag for prototypes: `https://redump.info/discs?tag=Preproduction&q=<title>` |
| Unseen64, `unseen64.net` | Cancelled games, beta versions and removed content, with pictures and videos, mainly for consoles up to the seventh generation: `https://www.unseen64.net/?s=<title>`. The search refuses a script (HTTP 403, checked 2026-12): search the web with `site:unseen64.net`, or give the link to the user. |
| Games That Weren't, `gamesthatwerent.com` | Cancelled games for home computers such as the Commodore 64, the Amiga and the Atari ST. Each entry tells if a download exists: `https://www.gamesthatwerent.com/?s=<title>` |
| Lost Levels, `lostlevels.org` | Articles and a forum about games that were never sold, with no news after 2015 (checked 2026-12) |
| The Cutting Room Floor, `tcrf.net` | Unused content, debug menus, and the differences between prototypes and releases. It refuses a script (HTTP 403, checked 2026-12): read an archived copy, or give the link to the user. |

- **The person who found a prototype.**
  The page of a prototype names the person or the group.
  That person is a contact for other builds of the same game.
- **Traces in a released game.**
  Unused files, menus or levels can come from a cancelled game of the same studio.
  Search for the title with the words "unused content", "beta" or "prototype".
- **Recordings of trade shows.**
  A recording of a show floor can show a cancelled game for some seconds.
  The file about video sites tells how to search for them.
- **Development kits and test consoles.**
  A studio sells its kits when it closes, and the hard disk of a kit can hold a cancelled game.
  Find who sold the equipment of the studio, and who bought the kits.
  Search the markets for the console with the words "devkit", "debug", "test unit" or "development kit".

## Delisted games and mobile apps

1. Look up the game at `https://delistedgames.com/?s=<title>`, which gives the date and the stores.
2. Ask the user for the purchase history of each account in the family.
   These are the accounts at Apple, Google Play, Steam and the console stores.
   A store often lets a buyer download a delisted game or app again.
3. Ask for old phones, tablets and consoles, because a device that nobody updated can still have the app.
   Tell the owner not to update, reset or delete anything before a copy exists.
4. Look for the package file of the app:

| System | Where | Trap |
| --- | --- | --- |
| Android (`.apk`) | The version history on APKPure, `apkpure.com`, and Uptodown, `uptodown.com` (checked 2026-12) | It is not an official copy, and it can have changes: tell the user. |
| iOS (`.ipa`) | The index of the files on the Internet Archive, with the line below | A copy from a store is encrypted, and does not run without decryption. |

- **Search the names and the bundle IDs of iOS apps.**
  The user can search the same index at `https://stuffed18.github.io/ipa-archive-updated/`.
  For a newer upload, search the collection `ipaarchive` of the Internet Archive too.
  The item `iOSObscura` has its own list of names in `IPAList.txt`.
  These lines give the name, the version, the bundle ID and the address of each file:

```bash
curl -sL --compressed -A "lost-media-toolkit" "https://stuffed18.github.io/ipa-archive-updated/data/urls.json" > files/ipa-urls.json
curl -sL --compressed -A "lost-media-toolkit" "https://stuffed18.github.io/ipa-archive-updated/data/ipa.json" | jq -r --slurpfile u files/ipa-urls.json '.[] | select((.[3] + " " + .[4]) | test("alphabetty"; "i")) | "\(.[3]) | \(.[5]) | \(.[4]) | \("\($u[0][.[6] | tostring])/\(.[7])" | gsub(" "; "%20"))"'
```

- **Test versions of iOS apps, 2011 to 2015.**
  `https://syrupyy.dev/testflight/?q=<name>` searches 142,559 builds from TestFlight, and gives the bundle ID, the version, the date and the hashes.
  Use it as proof of an unreleased app, and then search for the bundle ID and the hash.
  Trap: its page says that all download links are down (checked 2026-12), and the Wayback Machine blocks the old addresses of the files.
- **Examine a package.**
  An `.apk` and an `.ipa` are ZIP archives, so you can list and extract their pictures, sounds and text.
- **An app that needs its server.**
  It can start and then stop at the log-in.
  So a package file alone is not the full game, and the status must say so.

## Phone games before the app stores

- **Java phone games (J2ME, `.jar`) and Symbian.**
  The item `phoneky_dump` of the Internet Archive is a copy of a large download site.
  Its lists give the file names, the titles and the makers.
  The line below searches the Java games.
  The lists `Phoneky-J2ME-Apps-list.txt`, `Phoneky-Symbian-Games.csv` and `Phoneky-Symbian-Apps.csv` hold the other parts.
  Trap: the archive with the games has 63 GB.
  So take the number of the game from the list, and give the user its page `https://phoneky.com/games/?id=j1j<number>`.
  That page gives a script a browser check (checked 2026-12).
  Its archived copy has the description: `lmt wayback "https://phoneky.com/games/?id=j1j<number>" --get latest --text`.

```bash
uvx --from internetarchive ia download phoneky_dump Phoneky-J2ME-Games-list.txt --stdout | grep -i "rayman"
```

- **Kahvibreak, a package of about 5,600 Java phone games, with two lists.**
  The list of its games gives the maker and the publisher.
  The list of wanted games is also for Symbian, BREW, ExEn and Japanese phones.
  Use it to prove that a lost phone game existed, because it links screenshots and archived pages.
  To play a game, the user downloads the package of 1.9 GB from `https://bluemaxima.org/kahvibreak/`.
  Trap: the project stopped, so the lists are from 2023.
  Trap: the live lists refuse a script (HTTP 403, checked 2026-12), so read the archived copies, as below.
  Trap: the colour of a row gives the state of a wanted game, and the text has no colours.
  So read the colours in the HTML file, which the command also writes: a key at its top explains them.

```bash
lmt wayback "https://bluemaxima.org/flashpoint/datahub/Kahvibreak_Game_List" --get latest --text
lmt wayback "https://bluemaxima.org/flashpoint/datahub/Kahvibreak_Wanted_Games" --get latest --text
```

- **More `.jar` files.**
  `dedomil.net` is still online, with a list of games by maker, phone and screen size.
  When it removed a game, list its archived files by extension.
  The section "Flash works and web games" gives the line.
- **Games of Japanese phones, such as i-mode, EZweb and S!-Appli.**
  Keitai Archive has the names of the games that people saved, with the carrier, in one file, which the line below searches.
  To play one, the user runs its launcher for Windows, from `https://keitaiarchive.org/downloads.html`.
  Read about a game with the wiki API `https://keitaiwiki.com/w/api.php`.
  A game that neither has is usually only on a phone or an SD card.
  Find the phone models that had the game, and look for them on the Japanese markets.

```bash
curl -sL -A "lost-media-toolkit" "https://keitaiarchive.org/searchable_media.csv" | grep -i "arkanoid"
```

## Flash works and web games

Use this order:

1. Search Flashpoint Archive, `https://flashpointarchive.org/search?query=<title>`.
   It has Flash, Shockwave, Unity, Java, HTML5 and many other formats.
   It hides adult entries until the option "Show NSFW Entries" is on.
   For a game that it does not have, give the user its wiki, `https://flashpointarchive.org/datahub/Main_Page`.
   The wiki has the request form and the list of wanted games, and it refuses a script (HTTP 403, checked 2026-12).
2. Search Newgrounds, `newgrounds.com`.
   It still hosts its Flash games and movies, and plays most of them in the browser.
   It refuses a script (checked 2026-12), so give the link to the user.
3. Search Flash Museum, `flashmuseum.net` (checked 2026-12).
4. List the game files of the site in the web archives, as below.
5. Look on the first host, on the site of the developer, and on discs of the brand.

- **List the files by type.**
  An archived page often shows an empty box, but the archive can have the file.
  For Flash, use `application/x-shockwave-flash`.
  Trap: the archive gives many game files a wrong type, such as `text/plain` for a `.cct` file.
  So list them by extension too.

```bash
lmt wayback "candystand.com" --match domain --mime application/x-director --status 200 --collapse urlkey
```

- **List the files by extension.**
  Give one folder of the site.
  A list of a full domain can give no answer in two minutes (checked 2026-12).
  Trap: a game file with the type `text/html` and a size of some KB is usually an error page.
  Trap: this line does not share the wait time of `lmt wayback`, so do not run the two at the same time.

```bash
curl -sG -m 120 -A "lost-media-toolkit" https://web.archive.org/cdx/search/cdx --data-urlencode "url=candystand.com/games/" --data-urlencode "matchType=prefix" --data-urlencode 'filter=original:.*\.(dcr|dxr|cct|cxt|cst|unity3d|class|jar).*' --data-urlencode "filter=statuscode:200" --data-urlencode "collapse=urlkey" --data-urlencode "limit=400"
```

| Work | Files to look for |
| --- | --- |
| Flash | `.swf`, with `.flv`, `.mp3` and `.xml` files |
| Shockwave and Director | `.dcr` and `.dxr` for a movie, `.cct`, `.cxt` and `.cst` for its parts |
| Unity Web Player | `.unity3d` |
| Java applet | `.class` and `.jar`. The `codebase` and `archive` parts of the `<applet>` tag give the folder and the file. |
| 3D Groove and other plug-ins | The `src`, `data` and `<param>` values of the `<embed>` or `<object>` tag give the file |

- **A loader is not the game.**
  The most frequent failure is a capture of the loader only: a small `.swf` or `.dcr` that gets the content from a second file.
  The names often show the pair, such as `cncfload11.dcr` and `CNCFMain11.dcr`.
  Read the names in the loader, as in the next section, and list its folder in the web archives.
  Compare the size with the size that an old page gives.
  Without the content, the status is at most "partially found".
- **A game on a portal.**
  A portal often copied only the loader, and the content came from the first host.
  Find the first host in the loader or in the HTML, and search there.
- **The server of the developer or the agency.**
  A brand ordered its web game from an agency, which often keeps the game on its own server with no link.
  Find the agency in the credits or in its portfolio.
  Then list the files of its domain in the web archives, and test the addresses on the live site.
- **The browser cache of a player.**
  Files that no archive has can be on an old computer.
  Ask the players of that time to search the folder "Temporary Internet Files", or the cache folder of their browser.
  Give the exact names of the missing files in the post, and not only the title.
  Trap: Internet Explorer adds a number to each name, such as `level1[1].swf`, so ask for the start of the name.
- **A file with no title.**
  Search the file names of swfchan at `https://eye.swfchan.com/search/?q=<words>`.
  Its pages also give the text in each file.
  The item `swfchanswfpages` of the Internet Archive has these pages for about 261,000 files.
  Trap: the item is one archive of 1 GB that needs 23 GB on the disk.
  The site also has adult content, so tell the user.

## Names of missing files

A game gets levels, music and its next parts from other files when it runs.
This block prints the addresses and the file names in a `.swf`, a Shockwave or a `.class` file.
It reads the file as data, also when the end of the file is missing:

```bash
uv run --no-project python -I - "files/game.swf" <<'EOF'
import lzma, re, struct, sys, zlib

data = open(sys.argv[1], "rb").read()
parts, left = [data], 200_000_000
try:
    if data[:3] == b"ZWS":
        size = max(struct.unpack("<I", data[4:8])[0] - 8, 0)
        stream = data[12:17] + b"\xff" * 8 + data[17:]
        parts.append(lzma.LZMADecompressor(lzma.FORMAT_ALONE).decompress(stream, min(left, size)))
        left -= len(parts[-1])
except (lzma.LZMAError, struct.error) as error:
    print("LZMA data not read:", error, file=sys.stderr)
for match in re.finditer(rb"x[\x01\x5e\x9c\xda]", data):
    if left <= 0:
        break
    try:
        parts.append(zlib.decompressobj().decompress(memoryview(data)[match.start():], left))
        left -= len(parts[-1])
    except zlib.error:
        pass
names = rb"https?://[!-~]+|(?<![\w%./-])[\w%./-]+\.(?:swf|dcr|dxr|cct|cxt|cst|flv|f4v|mp3|mp4|xml|json|txt|php|asp|cgi|jpg|png|gif|dat|zip)"
for name in sorted({name for part in parts for name in re.findall(names, part, re.I)}):
    print(name.decode("ascii"))
EOF
```

1. Make the full address of each name from the folder of the file or of the page.
2. Look for each address in the web archives, then on the live site.
3. Record each file that is missing.
4. List the folder of the loader in the web archives, and try the numbers after a file that you found.
5. When the block prints nothing, the user can open the file with a program of the section "Files that the user runs".

Trap: a game can make a name from parts, such as `CNCFMain11` and `.dcr`, or `level` and a number.
The block does not show such a name.
Trap: a name can have one wrong character at its start or its end.
Trap: for a name with a space, such as `my song.mp3`, the block shows only `song.mp3`.

## Levels, mods and demos

- **Levels of *Super Mario Maker*.**
  The item `smm_levels` of the Internet Archive holds the levels of the first game, in archives by number range.
  Trap: the full item has 528 GB, and each archive has some GB.
- **Addons of *Garry's Mod*.**
  The number of the addon in the Steam Workshop finds its item:

```bash
uvx --from internetarchive ia search 'identifier:gmod_addons_2937574904_*'
```

- **A demo, an intro, a disk magazine or its music.**
  Search the demoscene database at `https://www.pouet.net/search.php?what=<title>&type=prod`, and get one entry as JSON from `https://api.pouet.net/v1/prod/?id=<number>`.
  Search the files of parties and groups at `https://files.scene.org/search/?q=<name>`.
  A second database, `demozoo.org`, refuses a script (HTTP 403, checked 2026-12), so give the link to the user.

## Files that the user runs

Give the user the name and the address, and examine the files that the user gives back.

| Program | Purpose | Address |
| --- | --- | --- |
| Ruffle | Plays a `.swf` file, in the browser or on the desktop | `ruffle.rs` |
| Flashpoint launcher | Plays the entries of Flashpoint Archive | `https://flashpointarchive.org/downloads` |
| JPEXS Free Flash Decompiler | Extracts the pictures, sounds, text and code of a `.swf` file | `github.com/jindrapetrik/jpexs-decompiler` |
| ProjectorRays | Opens protected Shockwave and Director files (`.dcr`, `.dxr`, `.cct`), and gives the code and a file that Director can open | `https://github.com/ProjectorRays/ProjectorRays` |
| DirPlayer | Plays a Shockwave file with no plug-in | `https://github.com/igorlira/dirplayer-rs` |
| Siegfried | Names the format of a file that has a wrong extension or none. Trap: PyPI has another project with this name. | `https://github.com/richardlehane/siegfried` |
| Deark | Opens many old picture, archive and disk formats, also the thumbnail files of Windows | `https://github.com/jsummers/deark` |
| An emulator | Runs a game image that the user has the right to use | The site of the project for the console or the machine |

## Board games

A video tape, an audio tape or a disc that came with a board game is media.
A scan of the box or the rules is a picture.
BoardGameGeek, `boardgamegeek.com`, holds photos and files that users add for each game.
It refuses a script (checked 2026-12), so give the link to the user.
