# Games and web works

This file tells where video games, apps, Flash works and web games survive, why they get lost, and which preservation projects hold them.

- Why games and web works get lost
- Released games
- Unreleased and cancelled games
- Delisted games and mobile apps
- Flash works and web games
- Files that the user runs
- Board games

## Why games and web works get lost

Find the cause of the loss first, because the cause tells you which copies can still exist.

- A store delists a game when a licence ends, for example for music, a brand, a car or a sports league.
  The owners of a copy can often still play it, but nobody can buy it.
- A full store can close.
  For example, the Wii Shop Channel closed in 2019, and the stores of the Nintendo 3DS and the Wii U stopped sales in 2023.
  Then nobody can buy the games and add-ons that only such a store sold.
- An online game or a mobile game needs its server.
  When the server stops, the client can survive while the game cannot run.
- Adobe ended Flash Player at the end of 2020, so many web games and animations stopped in normal browsers.
- A prototype or a cancelled game was never sold, so only the developers, the testers and the press had copies.
- Some games exist on one machine at one place only.
  For example, the Galloping Ghost Arcade in Illinois holds arcade prototypes that the public can play only there.
- An owner can refuse to copy ("dump") a unique game, so that the item keeps its value.
  For example, the owners of the three known cabinets of the Atari prototype *Akka Arrh* did not dump it.
  A dump from an anonymous person came out in 2019, and people argued that someone took it without permission.
  Atari then released the original prototype officially in its 2022 collection *Atari 50*.
  Such a conflict can close a collection to all researchers, so record a refusal and its reason, and do not push.

## Released games

- The Internet Archive has a software library, at `archive.org/details/software`, and many items play in the browser (checked 2026-12).
- Computer and game magazines in Europe often came with a coverdisc or a covermount.
  The disc images on the Internet Archive hold demos, shareware and early versions of games that are not available elsewhere.
  Search the Internet Archive for "coverdisc" or "covermount" with the name of the magazine.
- MobyGames, `mobygames.com`, gives the credits and the releases of each game by platform and region.
  The credits name the developers, who are possible contacts.
  It refuses automated readers (checked 2026-12), so give the link to the user, or read an archived copy.
- The Bootleg Games Wiki, `bootleggames.fandom.com`, records bootleg games and clone consoles, such as "N-in-1" cartridges and cheap handhelds (checked 2026-12).
  Use it for a game that the user remembers from a clone console.

## Unreleased and cancelled games

| Project | What it holds |
| --- | --- |
| Hidden Palace, `hiddenpalace.org` | A wiki of development media: prototypes, source code, hardware and artwork, with one page for each prototype and pages by system (checked 2026-12) |
| Unseen64, `unseen64.net` | Articles about cancelled games, beta versions and removed content, with screenshots, videos and scans, mainly for consoles up to the seventh generation (checked 2026-12) |
| Lost Levels, `lostlevels.org` | Articles and a forum about games that were never sold; its news stopped in 2015, but the articles stay useful (checked 2026-12) |
| Games That Weren't, `gamesthatwerent.com` | Cancelled and unreleased games for home computers such as the Commodore 64, the Amiga and the Atari ST, with development history; each entry tells if a download of the game is available (checked 2026-12) |
| The Cutting Room Floor, `tcrf.net` | Unused content, debug menus and differences between prototypes and releases, with one page for each game and each prototype |

- The Cutting Room Floor refuses automated readers (checked 2026-12), so read an archived copy, or give the link to the user.
- A page about a prototype names who found it and where.
  That person or group is a contact for other builds of the same game.
- A cancelled game often left traces in released games: unused files, menus or levels.
  Search for the title with the words "unused content", "beta" or "prototype".

## Delisted games and mobile apps

1. Look up the game on delistedgames, `delistedgames.com`.
   It records the games that left the stores, with the date and the stores (checked 2026-12).
2. Ask the user to look at the purchase history of their accounts: Apple, Google Play, Steam and the console stores.
   A store often lets a buyer download a delisted game or app again, so look there before you call it lost.
3. For an Android app, look for old versions on APKPure, `apkpure.com`, and Uptodown, `uptodown.com` (checked 2026-12).
   They keep the version history of many apps that left Google Play.

- An APK from a mirror site can have changes, so tell the user that it is not an official copy.
- An APK is a program.
  You can open it as a ZIP archive and examine its images, sounds and text, but the user installs and runs it.
- Extract an APK, an `.osz` or a SWF file only to examine its contents, and run nothing from it.
  A downloaded program can hold harmful code.
- A mobile game that needed a server can start and then stop at the login.
  So a surviving APK is not the full game, and the status must say so.

## Flash works and web games

Use this order for a Flash work or a web game.

1. Search Flashpoint Archive, at `flashpointarchive.org/search` (checked 2026-12).
   It preserves more than 200,000 web games and animations, for Flash, Shockwave, HTML5 and other web platforms.
2. Search Newgrounds, `newgrounds.com`.
   It still hosts its Flash games and movies, and plays most of them with Ruffle in the browser.
   It refuses automated readers (checked 2026-12), so give the link to the user.
3. Search Flash Museum, `flashmuseum.net`, a second collection of Flash games and animations that plays in the browser (checked 2026-12).
4. Look in web archives for the page that held the work, and for the `.swf` file itself.
   An archived page often shows only an empty box, but the capture of the `.swf` address can hold the file.

- A `.swf` file often loads other files when it runs: levels, music or the next part of an animation.
  Find their names in the file, then look for those addresses in web archives too.
  Without them, the work is only partially found.
- A `.swf` file starts with `FWS` when it is not compressed, `CWS` when the data after byte 8 is zlib data, and `ZWS` for LZMA data.
  Decompress a `CWS` file and search its text for addresses and file names.
- A web game that used a server for scores, saves or multiplayer can run only in part.

## Files that the user runs

These tools are programs.
Do not run them yourself, because you do not run a downloaded program.
Give the user the name and the purpose, and examine the files that the user gives back.

- Ruffle, `ruffle.rs`, is a Flash Player emulator (checked 2026-12).
  The user runs it as a browser extension or a desktop program to play a `.swf` file.
- The Flashpoint launcher is a program that the user installs to play Flashpoint titles.
- JPEXS Free Flash Decompiler, `github.com/jindrapetrik/jpexs-decompiler`, extracts images, sounds, text and ActionScript from a `.swf` file (checked 2026-12).
  The user runs it, and gives you the extracted files.
- An emulator of a console or an arcade machine is a program that the user runs, with a game image that the user has the right to use.

## Board games

A video tape, an audio tape or a disc that came with a board game is media.
BoardGameGeek, `boardgamegeek.com`, holds photos and files that users add for each game.
A scan of the box or the rules is a picture.
It refuses automated readers (checked 2026-12), so give the link to the user.
