# The United Kingdom and Ireland

This file gives the archives, the listings, the collectors and the shops for British and Irish media.
It also tells which ITV company and which archive belong to a region.

- Start here
- Missing programmes
- Listings and records of broadcasts
- The BFI
- The BBC and British radio
- The ITV companies
- Regional archives
- Commercials, continuity and idents
- Ireland and Northern Ireland
- Collectors and communities
- Shops
- Terms

Each address answered a script in 2026-12, if its entry does not say something else.

## Start here

1. Find the broadcaster, and for ITV also the region and the company.
2. Look for the title on TV Brain, which tells if an archive has it.
3. Get the exact date from the listings.
4. Search the catalogue of the BFI, then the regional archive.
5. Ask the collectors, and look at the countries that bought the programme.

For a web search, use `lmt search` with no region first, and then with `--region gb` or `--region ie`, which prefers pages of the country.

## Missing programmes

- **Is a British TV programme missing?**
  `https://www.tvbrain.info/tv-archive?showname=<title>&type=lostshow`, with `+` between the words, lists each missing or incomplete episode with its date.
  It also tells when only a home audio recording or some sequences survive.
  Below the list, it links the programmes that exist.
  Trap: it has little on sport, documentaries, religion, quiz shows, reality shows and children's magazine and music shows.
  So an empty result does not prove that the programme survives.
- **An old link to `lostshows.com`.**
  That site is now a general site about old TV, with no database.
  So search for the title on TV Brain.
- **Why the BBC does not have a programme.**
  `https://www.bbc.co.uk/archiveservices/wiped-missing-and-lost` gives each cause, and the cause tells which copies can exist.
- **A British play or drama of the 1950s and 1960s.**
  The Library of Congress in the United States holds the NET collection, more than 20,000 reels of 16 mm film.
  They are from an American educational network that bought British plays.
  Ask its moving image reference librarians for the title, also when the BFI has nothing.
  The companies in it include the BBC, Rediffusion and Thames.

## Listings and records of broadcasts

| Listing | What it covers | Access |
| --- | --- | --- |
| BBC Genome, or the BBC Programme Index | The *Radio Times* listings of BBC TV and radio, 1923 to 2009 | `https://genome.ch.bbc.co.uk/schedules/service_bbc_one_london/1975-06-11` gives one day. It gives a script a human check (HTTP 405). |
| *TV Times*, full text | ITV, 1955 to 1980 | Findmypast and the British Newspaper Archive, both paid. Findmypast gives a script a browser check (HTTP 403). |
| TVTiP, `https://learningonscreen.ac.uk/tvtip/` | The London edition of *TV Times*, 1955-09 to 1985-03, with programmes, staff and performers | A log-in of a university or a member. It refuses a script (HTTP 403). |
| Scans of *TV Times* and *Radio Times* | Single issues, some with the name of the region | The Internet Archive, with the command below |
| *Radio Times*, 1923 to 1926 | Full issues as PDF | `https://www.worldradiohistory.com/UK/BBC-Radio-Times.htm` |

This line finds the scans of *TV Times*:

```bash
uvx --from internetarchive ia search 'title:"TV Times" AND mediatype:texts' -f title
```

- **A page of BBC Genome.**
  Read it with `lmt archive get`, or find it with a web search with `site:genome.ch.bbc.co.uk`.
  The live page gives a script and a browser a check for a person (checked 2026-12).
  So give the user its link.
- **A listing gives the plan, and not the broadcast.**
  A strike, a sports event or a news event changed the schedule.
  *TV Times* also has gaps and emergency editions from print strikes, from the late 1950s to the early 1980s.
- **BBC and ITV are in different magazines.**
  Before 1991-03-01, *Radio Times* has only the BBC, and *TV Times* has only ITV and, from 1982, Channel 4.
- **A regional programme is only in its regional edition.**
  Add the company or the region to the search for a scan: "YTV", "ATV", "Central", "Tyne Tees", "London".
  RadioCircle, below, has regional issues of *Radio Times* with facts that are not on Genome.
- **What the BBC really sent.**
  The "Programmes as Broadcast" records of the BBC Written Archives give the exact broadcast, on microfilm.
  Use them when a film can has no date: the scripts give the range, and the records give the day.
  See the access rules in the section on the BBC.
- **Names of staff and companies of ITV and local radio.**
  The yearbooks of the regulator, from 1970 to 1988, are at `https://www.worldradiohistory.com/Television-and-Radio-Independent-UK.htm`.

## The BFI

- **The catalogue.**
  Start at `https://collections-search.bfi.org.uk/web`, and search in "Film and Television Works".
  The search is a form, so use a browser.
  Trap: the address without `/web` shows an empty server page.
  Trap: less than half of the titles are in the collection, so a result does not prove that the BFI has a copy.
  Read the symbols of the record.
  One symbol means "held", one means "no film or video materials are held", and one means "viewable at the Mediatheque".
  Trap: the site reports faults, so ask `archive.access@bfi.org.uk` when a search fails.
- **Recordings from the air.**
  The BFI recorded selected ITV and Channel 4 programmes from 1985-01-01.
  It recorded all of BBC1 and BBC2 from 1990-09, and Channel 5 from its start in the 1990s.
  The recordings also hold the commercials, trailers, announcements, idents and faults around a programme.
  So ask for a British commercial or promo after 1985 by its channel, date and time.
- **The Mediatheque, at BFI Southbank in London.**
  More than 180,000 titles, free, and most of them are not online for reasons of rights.
  It is closed on Mondays.
- **The Research Viewing service.**
  For a title with the status "Viewing" that is not available in another way.
  It is for students and non-commercial researchers, by appointment, with a fee and with no copies: `https://www.bfi.org.uk/bfi-national-archive/search-bfi-archive/research-viewing-service`.
  It also shows the TV archive of the BBC on request.
- **BFI Replay**, free films and TV from the BFI and the regional archives: `https://replay.bfi.org.uk/search?q=<words>`.
  Trap: many titles play only in a public library, and the search can give nothing for them.
  So also read `https://replay.bfi.org.uk/collections`, and give the user the list of libraries at `https://replay.bfi.org.uk/about/where-to-find-bfi-replay`.

## The BBC and British radio

- **The BBC Written Archives Centre**, for scripts, contracts, letters and broadcast records: `https://www.bbc.co.uk/archiveservices/written-archives-centre`.
  It answers commissioned writers, accredited academic researchers and commercial projects, by appointment.
  Trap: it does not answer a personal enquiry and sends no copies, so look for a researcher who has access.
- **A copy for a person in the programme.**
  A named or featured contributor can sometimes buy a copy for personal use from the BBC.
  So a cast or crew member is a good contact.
  The rules are at `https://www.bbc.co.uk/archiveservices/archive-access-for-non-commercial-use`.
- **The sound collection of the British Library.**
  It has radio recorded from the air since 1963, and BBC recordings.
  The catalogue is at `http://sami.bl.uk/`, and it needs cookies.
  Its first page asks for a click on "OK" (checked 2026-12), so use a browser that can click, or give the user the link.
  A person listens in the reading room, by appointment.
  Trap: since the cyber-attack of 2023, some items are not available.
  Examples are video, and national radio with a shelfmark that starts with BNR, BNT or NRA.
  The list is at `https://bl.libguides.com/reference-services/sound-and-vision/what-material-is-unavailable`.
- **RadioCircle**, `https://radiocircle.org.uk/`, collectors who look for missing BBC radio.
  Ask them to identify a recording or to find a date.
  Tell them about reels and cassettes, because they copy most formats.
  They give finds to the BBC, and TV finds to partners.
  Trap: they give copies only to the owner of the rights.
- **British radio in other countries**: many programmes were sold abroad, so ask foreign stations and collectors.

## The ITV companies

ITV was a network of regional companies, and each one made and kept its own programmes.
The credits, the ident and the region tell the company, and the company tells the archive.
Before 1968-09-21, some regions had their own listings magazine.
"ITV" in the last column means that ITV plc owns the company now.
Look in the catalogue of the BFI first, and then ask ITV.

| Region | Company and years | Where the programmes or the listings are |
| --- | --- | --- |
| London, weekdays | Associated-Rediffusion, later Rediffusion, 1955 to 1968 | The BFI holds the surviving titles and sells them for the owner, Archbuild. Much of the library was destroyed. |
| London, weekdays | Thames, 1968 to 1992 | Fremantle owns the programmes. |
| London, weekdays | Carlton, from 1993 | ITV |
| London, weekends | ATV, 1955 to 1968, then London Weekend Television | ITV |
| Midlands | ATV on weekdays and ABC at weekends, 1956 to 1968; ATV, 1968 to 1981; Central, from 1982 | MACE holds the regional news and some regional programmes, and ITV owns the network programmes of ATV. For ABC, start with TV Brain and the BFI. Listings: *TV World*, 1964 to 1968. |
| North of England | Granada on weekdays and ABC at weekends, 1956 to 1968 | ITV for Granada. For ABC, start with TV Brain and the BFI. |
| North West | Granada, from 1968 | ITV. No regional archive names a Granada collection. |
| Yorkshire | Yorkshire Television, from 1968 | ITV |
| North East | Tyne Tees, from 1959 | The North East Film Archive holds news, drama and documentaries to the mid-1990s. Listings: *The Viewer*. |
| South and South East | Southern, 1958 to 1981 | Renown Pictures, which shows them on Talking Pictures TV and at `https://www.tptvencore.co.uk/`. EuroArts has the music and opera. |
| South and South East | TVS, 1982 to 1992 | Disney possibly owns most of it, but no good source confirms this. The place of many tapes is not known. |
| South West | Westward, 1961 to 1981; TSW, 1982 to 1992 | The Box in Plymouth holds both libraries. Listings: *Look Westward*. |
| Wales and West of England | TWW, 1958 to 1968; Teledu Cymru, 1962 to 1964; Harlech or HTV, from 1968 | The Wales Broadcast Archive. Listings: *Television Weekly*, *Wales TV* and *Teledu Cymru*. |
| East of England | Anglia, from 1959 | The East Anglian Film Archive holds about 7,500 hours, 1959 to 2000, which is a small part of the output. |
| Central Scotland | Scottish Television, from 1957 | The Moving Image Archive of Scotland holds a part. Listings: *TV Guide* to 1962, then *The Viewer* to 1965. |
| North of Scotland | Grampian, from 1961 | The Moving Image Archive of Scotland holds about 2,000 tapes and 2,500 film cans. |
| The Borders and the Isle of Man | Border, from 1961 | ITV |
| Northern Ireland | Ulster Television, from 1959 | PRONI in Belfast. Listings: *TV Post*. |
| Channel Islands | Channel Television, from 1962 | Listings: *Channel Viewer*, to 1991. |
| All regions, breakfast | TV-am, 1983 to 1992 | The BFI |

- **A programme of ITV itself.**
  The address for clips is `clipsales@itv.com`, so ask there if ITV has the programme.
- **Search for each company of the period.**
  A network programme can have the name of the company that showed it in a home recording, and not of the company that made it.
- **Search the magazine with the name of the region.**
  "TV World" and "The Viewer" are also the names of other magazines.

## Regional archives

A regional programme was not on the network, so its best place is the archive of the region.
The regional archives also hold local BBC news, amateur films and the films of local companies.

| Area | Archive | Holdings and access |
| --- | --- | --- |
| Midlands | MACE, `https://www.macearchive.org/` | More than 75,000 titles. The search on the site needs a browser. |
| Yorkshire and the North East | Yorkshire and North East Film Archives, `https://www.yfanefa.com/search/results?query=<words>` | Also regional BBC news, 1957 to 1991. The results load with scripts, so use a browser. Trap: the page drops the words of this address (checked 2026-12). So type them there with the harness browser, or give the user the link. |
| North West | North West Film Archive, `https://www.mmu.ac.uk/north-west-film-archive/search-the-catalogues` | BBC North West from 1966 to 1986: more than 15,000 news items and almost 700 documentaries. The catalogues open only inside the university, so the user asks the archive. |
| East of England | East Anglian Film Archive, `https://eafa.org.uk/` | Anglia. It gives a script a human check (HTTP 405). |
| South West | The Box, `https://theboxplymouth.com/collections/moving-image/` | Westward and TSW. Trap: `swfta.co.uk`, the old address, is a domain for sale. |
| South East | Screen Archive South East, `https://screenarchive.brighton.ac.uk/?s=<words>` | Local and amateur films |
| Hampshire, Berkshire, Oxfordshire, Buckinghamshire | Wessex Film and Sound Archive, `https://www3.hants.gov.uk/wfsa.htm` | It refuses a script (HTTP 403). |
| London | London's Screen Archives, `https://www.londonsscreenarchives.org.uk/browse/` | The films of more than 70 organisations |
| Wales | Wales Broadcast Archive, `https://watch-listen.library.wales/search?terms=<words>` | See below. |
| Scotland | Moving Image Archive, `https://movingimage.nls.uk/` | A reference with T is Scottish Television, and one with N is Grampian. It gives a script a human check (HTTP 405). More is on the computers at Kelvin Hall, Glasgow. |
| Northern Ireland | Digital Film Archive, `https://digitalfilmarchive.net/` | See the section on Ireland. It refuses a script (HTTP 403). |
| Wars and the armed forces | Imperial War Museums, `https://film.iwmcollections.org.uk/` | Films of conflicts with British or Commonwealth forces |

- **The Wales Broadcast Archive.**
  About 550,000 broadcasts of BBC Wales, ITV Wales and S4C, also TWW, Harlech and HTV, in one search.
  More than 13,000 play online, and the others play at the "Clip Corners" in Wales: `https://www.library.wales/wales-broadcast-archive/clip-corners`.
  Trap: the search gives results that hold only one of the words.
  Read the first pages only, and use the title in Welsh and in English.

## Commercials, continuity and idents

These sites hold home recordings, with a channel and a date.
Use them to date a clip by its ident.
Use them also to find a person who has more of the same tape.

| Site | Search address | What it has |
| --- | --- | --- |
| TVARK | `https://tvark.org/?s=<words>` | About 40,000 clips: idents, titles, promos, commercials, public information films. It has a forum. |
| Rewind and The TV Room | `https://thetvroom.com/pp/search/?q=<words>` | Continuity, promos and commercials of UK and Irish TV, with exact dates: `https://rewind.thetvroom.com/topic/advertisements/` |
| TV Whirl | `https://www.tvwhirl.co.uk/` | Presentation of BBC, ITV and other channels. It has no text search, so use its menu of channels. |
| Transdiffusion | `https://transdiffusion.org/?s=<words>` | Articles and house magazines about the ITV companies and the BBC, with names of staff |

- **An old link to `tv-ark.org.uk`** goes to a different company, so search for the clip on `tvark.org`.
- **Irish TV commercials**: `https://ifiarchiveplayer.ie/adverts/`, from 35 mm film of the 1960s to the 1980s.
- **Guinness commercials**: `https://ifiarchiveplayer.ie/guinness-ads/`, from the 1950s to the 1990s.

## Ireland and Northern Ireland

- **RTÉ Archives**, `https://www.rte.ie/archives/`, clips of Irish TV and radio.
  The search, `https://www.rte.ie/archives/search/?q=<words>`, loads with scripts, so use a browser, or a web search with `site:rte.ie/archives`.
  The clips are a small part of the archive, so ask RTÉ Archives for a programme that is not online.
- **The IFI Archive Player**, `https://ifiarchiveplayer.ie/?s=<words>`, free films of the Irish Film Institute: newsreels, amateur films, tourist films and commercials.
- **The UTV archive**, 1959 to 1993, is at the Public Record Office of Northern Ireland (PRONI) in Belfast.
  Look first in the Digital Film Archive.
  Then the user sends the request form that `https://www.proni.gov.uk/accessing-utv-archive` links.
  Trap: most of it is not digitised, and UTV gives the cost of a transfer.
- **A programme that RTÉ does not have**: ask PRONI for it too, because the UTV archive can hold a copy.
- **Irish newspapers**: `https://www.irishnewsarchive.com/`, paid.
  It gives a script and a browser a check for a person (checked 2026-12).
  So give the user the link.
- **Search in Irish too**: "clár" (programme), "fógra" (commercial), "cartlann" (archive), and the titles of TG4 and Raidió na Gaeltachta.

## Collectors and communities

- **Film is Fabulous!**, `https://filmisfabulous.org.uk/contact/`, a trust that works with film collectors and with the families of collectors who died.
  Ask it about a British TV programme or film that can survive on 16 mm or 35 mm film.
  Trap: it has no public list, and it gives each find to the owner of the rights, so it lends nothing.
- **Kaleidoscope**, the owner of TV Brain, `https://www.tvbrain.info/`, takes reports of a found programme.
  The user reports a recording of a missing programme there, also when it is only sound.
- **The Missing Episodes forum**, `https://missingepisodes.proboards.com/`.
  It has boards for general TV, *Top of the Pops* and music shows, radio, and *Doctor Who*.
  Search it with `site:missingepisodes.proboards.com` before you call a programme lost.
  A member uses a real name there, so tell this to the user before a post.
  Trap: the forum calls itself `www.missing-episodes.com`, but that address is a parked domain.

## Shops

| Site | Access |
| --- | --- |
| Gumtree, `https://www.gumtree.com/search?q=<words>` | It answers a script. |
| Adverts.ie, `https://www.adverts.ie/for-sale/q_<words>/` | It gives a script and a browser a check for a person (checked 2026-12). So give the user the link. |
| DoneDeal, Ireland, `https://www.donedeal.ie/all?words=<words>` | It gives a script a security check (HTTP 403), so use a browser. |

## Terms

Use the British word in a search, because uploads and catalogues use it.

| Meaning | Search words |
| --- | --- |
| Commercial | advert, ad break |
| A programme made of commercials, before 1963 | admag, advertising magazine |
| Season | series: "series 2" is the second season |
| Promo | trailer, trail, promo, continuity |
| Station logo and announcer | ident, clock, in-vision continuity, closedown, start-up |
| Kinescope | telerecording |
| Public service announcement | public information film, PIF |
| Erased | wiped, junked, "missing believed wiped" |
| Home recording from the air | off-air recording |
| School programmes | schools programmes, "for schools and colleges" |
