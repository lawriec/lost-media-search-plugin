# Marketplaces

This file tells how to search current, sold and expired listings, and how to keep watch for a new listing.

- What a listing gives
- The words of the search
- Select the market
- Search one site through a search engine
- Current listings
- Charity shops, estate sales and local lots
- A "wanted" advertisement
- Sold and expired listings
- Auction houses
- Alerts

## What a listing gives

- **The media**: a tape with a recording from the air, a film print, a disc or a script.
- **Evidence**: the photos and the description give a title, a date and a label.
- **A contact**: a seller often has more items of the same source.

Save the page and its photos when you find them, because the seller can end or change a listing at any time.
Give the user the listing, its price, its end date and the reason that it matters.

## The words of the search

- **The title.**
  Search the title of the time, the title of the release, the local title and a misspelling.
- **The names on the label.**
  Search the production company, the studio, the station and the sponsor, because a seller who does not know the media describes only the label.
- **The format.**
  Add "VHS", "Betamax", "U-matic", "16mm", "reel", "script", "press kit" or "promo", in the language of the seller.
- **A recording from the air.**
  Search "recorded from TV", "home recorded", "off-air" and the name of the station.
- **A film print of a TV programme or a commercial.**
  Search "16mm" and "kinescope" with the title, the sponsor or the network.
  Trap: a seller can accept a private offer before the auction ends.
  So tell the user about such a print immediately, and the user decides on an offer.
- **The origin and not the title.**
  Search "worked in the game industry", "former employee", "studio archive" or "DVD-R", because the best lots have no title in the listing.
  A lot from former staff can hold more than one tape with the correct title.
- **A copy for a distributor or the press.**
  Search "screener", "promo", "sample", "not for resale" and the local words for them, in each country that bought the media.
  An incomplete copy from one country can complete the copy from another, so record which parts each copy holds.
- **The photos.**
  Look at each photo of a listing, because a label can show a title that the text does not give.

## Select the market

- **The country of origin.**
  Search the sites of the country where the media was made or aired, in its language.
  A tape of a local broadcast is usually for sale only there.
- **The countries that bought the media.**
  Search their sites too, with the title of the local release.
- **eBay by country.**
  Search the eBay site of the country, such as `ebay.de`, because local sellers list their items there.
- **The other markets of a country.**
  The file of the region gives its auction sites, shops and proxy buyers.
  The directories of this skill have a table of markets by country, and the sites that search many markets at one time.

## Search one site through a search engine

Use this route for a site that refuses a script, and for listings that ended:

```bash
lmt search 'site:worthpoint.com/worthopedia "playhouse" vhs' --json
```

- Replace the site and the words.
- The built-in web search is a second route.
  Trap: it can ignore `site:` and give pages of other sites (checked 2026-12), so limit it to the site with its own setting when it has one.
- An empty answer does not show that the site has no listing.

## Current listings

- **eBay.**
  It refuses a script (HTTP 403, checked 2026-12), so search `site:ebay.com` or the site of the country through a search engine.
  For the full list, give the user a link in this form: `https://www.ebay.com/sch/i.html?_nkw=pee-wee+playhouse+vhs`.
- **Classified sites.**
  They hold the items of private people, and these three answer a script (checked 2026-12):

| Site | Search address | Area |
| --- | --- | --- |
| Craigslist | `https://newyork.craigslist.org/search/sss?query=vhs` | One city of the United States or Canada: change the first word of the address |
| Kijiji | `https://www.kijiji.ca/b-canada/vhs/k0l0` | All of Canada |
| Gumtree | `https://www.gumtree.com/search?q=vhs` | The United Kingdom |

## Charity shops, estate sales and local lots

- **EstateSales.NET** (`https://www.estatesales.net/`).
  It shows many photos of each house clearance in the United States.
  Search `site:estatesales.net` with the format, the city and the origin, for example "tapes", "reels" or "worked at" with the name of the station.
  Its sale pages stay in the index after the sale, so they also give the company that sold the items, which is a contact.
  Trap: a box of tapes often has no text, so look at the photos, or give the link to the user.
- **ShopGoodwill** (`https://shopgoodwill.com/`).
  It sells the goods of charity shops in the United States by auction.
  Give the user a link in this form: `https://shopgoodwill.com/categories/listing?st=vhs`.
  Trap: its results load with scripts (checked 2026-12), so a plain request gives an empty list.
  Wait 120 s between requests.
- **Local shops, house clearances and flea markets.**
  Give the user the city of the station or the studio, the formats and the labels to look for.

## A "wanted" advertisement

- **When.**
  Use it when a local owner is possible, for example for a tape of one station or a prototype of one company.
- **Where.**
  Use the "wanted" section of the classified site of the country, such as `https://newyork.craigslist.org/search/wan?query=vhs`.
  Read the advertisements of other people there first, because one of them can want the same media.
- **How.**
  Write a draft with the exact title, the format, the years and the station, and the user posts it.
- **The test for a scam.**
  Trap: such a post also draws people who do not have the item.
  Before the user pays, ask for a new photo that is not online, for example the item next to a paper with the date.
  Search each photo by image, because a false seller can send a picture from a wiki article.
  Look at the age and the sales of the account.

## Sold and expired listings

- **eBay, about the last 90 days** (checked 2026-12).
  Give the user the link with the sold filter: `https://www.ebay.com/sch/i.html?_nkw=pee-wee+playhouse+vhs&LH_Sold=1&LH_Complete=1`.
- **eBay, about the last 3 years** (checked 2026-12).
  Product research of eBay is free, but it needs a seller account with at least one sale, so it is a step of the user.
- **WorthPoint: sold items of eBay and of auction houses, for many years.**
  Search `site:worthpoint.com/worthopedia "<title>"` with the route above, which gives the title and a part of the description (checked 2026-12).
  Trap: the site refuses a script (HTTP 403, checked 2026-12), and it shows its full data only to subscribers.
- **Popsike: sold records of eBay from 2004.**
  Use it to prove that a pressing, a test pressing or an acetate exists.
  Search `site:popsike.com` with the artist, the title or the label number, because the site closed the connection of a script (checked 2026-12).
  Give the user the link `https://www.popsike.com/php/quicksearch.php?searchtext=<words>`.
  Trap: it has only sales of about 20 USD or more, and no lots and no tapes.
  A guest has a daily limit, and a reader waits 10 to 60 s between requests.
- **An ended auction in a search engine.**
  The page often stays in the index.
  Search the title with the notice of the site, for example "このオークションは終了しています" ("this auction has ended") for Yahoo Japan.
- **A listing address that is gone.**
  Read its archived copy, and list the other archived pages of the same seller or search, for example with `lmt wayback 'ebay.com/itm/<number>' --match prefix`.
  Trap: an archived listing often has no photos, because the site keeps them on a different host, so look up each photo address too.

## Auction houses

Auction houses sell production material that rarely goes to eBay: original art, cels, scripts, props, prints and the archive of a studio.
Their past lots keep the photos and the descriptions.
Search the production company, the studio and the artist, and not only the title.

- **LiveAuctioneers**: past lots of many houses, most of them in the United States.
  Its search page answers a script (checked 2026-12): `https://www.liveauctioneers.com/search/?keyword=pee-wee%27s+playhouse&status=archive`.
  The JSON data in the page gives the title (`title`), the sale price (`salePrice`) and the date (`saleStartTs`, in seconds from 1970-01-01) of each lot.
  A sale price of 0 usually means that the lot did not sell.
  Trap: a lot page refuses a script with a bot check (checked 2026-12), so give the lot links to the user.
- **Invaluable**: past lots of many houses, with production cels, also of commercials.
  Search `site:invaluable.com` with the words, and read the lot page, which answers a script (checked 2026-12).
  Trap: its own search page loads the results with scripts, and the sale price needs an account.
- **Heritage Auctions**: a large archive of animation art and film and TV material.
  Search `site:ha.com` with the title, the studio or the production company.
  Trap: it refuses a script (HTTP 403, checked 2026-12), so give the lot links to the user, who sees the sale price with a free account.
- **Bonhams**: scripts, designs and puppets from the estates of actors and artists.
  Search `site:bonhams.com` with the words, and read the lot page, which answers a script and gives the sale price (checked 2026-12).
- **eMoviePoster**: sold posters, stills, lobby cards and promotional items, with the date of the sale.
  Search `site:emovieposter.com` with the title, and read the item page, which answers a script (checked 2026-12).
  Use its photos to prove a release title, a date or a distributor of a film.
- **Small houses**: the directories of this skill have a search over many of them.

## Alerts

An alert needs an account or the e-mail address of the user, so give the user the steps and the exact search words.

- **eBay**: search on the site of the country, select "Save this search", and turn on the messages (checked 2026-12).
- **Craigslist**: sign in, save the search, and select the "alert" box on the page of saved searches (checked 2026-12).
  Trap: a saved search covers one city, so save one for each city of the media.
- **Kijiji**: search, and select "Notify me when new ads are posted" (checked 2026-12).
- **EstateSales.NET**: sign up at `https://www.estatesales.net/sign-up-sale-notifications` for the messages about sales in one area (checked 2026-12).
  Trap: this is an alert for a place, and not for a word.
- **Invaluable**: select "Notify Me" on the page of a similar lot (checked 2026-12).
- **The words**: make one alert for each form of the title, and one for the title with the format word.
- **The record**: write the alerts in the state of the investigation, so that a later session knows them.
