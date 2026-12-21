# Marketplaces

This file tells how to search current, sold and expired listings on auction and classified sites, and how to keep watch for a new listing.

- What a listing gives
- Search the country of origin
- Current listings
- Sold and expired listings
- Auction houses
- Alerts

## What a listing gives

Old tapes, film reels, scripts, press kits and promotional items come up for sale.
A listing can help in three ways:

- The item can hold the media itself, such as a tape with a recording from the air.
- The photos and the description are evidence that the media existed, with its title, its date and its label.
- The seller is a possible contact, because a seller often has more items of the same source.

A purchase is the user's decision, and you spend no money.
Give the user the listing, its price, its end date and the reason that it matters.
Save the evidence when you find it, because the seller can end or change a listing at any time.

## Search the country of origin

Search the sites of the country where the media was made or aired, in the language of that country.
A local item, such as a tape of a regional broadcast, is usually for sale only in its own country.
Its seller writes the local title and the local words for "tape", "recording" or "script", and not the English words.

- eBay has a site for each country, such as `ebay.com`, `ebay.co.uk`, `ebay.de`, `ebay.fr`, `ebay.com.au` and `ebay.ca`.
  Search the site of the country of origin, because local sellers list their items there.
- Classified sites hold items that private people sell, such as Craigslist in the United States and Canada, and Kijiji in Canada.
- Each region has its own auction sites, shops and proxy buyers.
  Use the sites of the region of the media, with the terms of its language.

## Current listings

- eBay refuses a script (HTTP 403, checked 2026-12).
  Use the built-in web search with `site:ebay.com` or the site of the country, and the title.
  For a full list, give the user a search link in this form: `https://www.ebay.com/sch/i.html?_nkw=pee-wee+playhouse+vhs`.
- Search many forms of the title: the title of the time, the title of the release, a misspelling, and the name of the company or the station.
  A seller who does not know the media often describes only what is on the label.
- Search the format words too, such as "VHS", "Betamax", "U-matic", "16mm", "reel", "script", "press kit" and "promo".
  For a commercial or a broadcast, also search "recorded from TV", "off-air" and the name of the station.
- Look at the photos of each listing, because a label in a photo can show a title that the text does not give.

## Sold and expired listings

A sold or expired listing still holds evidence, and its seller can still be a contact.

- eBay shows the sold listings of about the last 90 days (checked 2026-12).
  Give the user the link with the sold filter: `https://www.ebay.com/sch/i.html?_nkw=pee-wee+playhouse+vhs&LH_Sold=1&LH_Complete=1`.
- An auction or a listing often stays in the indexes of search engines after it ends.
  For example, the built-in web search finds ended auction pages of Yahoo Japan with the notice "このオークションは終了しています" ("this auction has ended", checked 2026-12).
- When a search finds a listing address that no longer works, read the archived copy of the listing in the Wayback Machine.
  Also list the archived addresses of the item pages of a seller or of a search, because the archive can hold listings that no search engine still shows.
- An archived listing often has no photos, because the site keeps its photos on a different host.
  Look for the archived copy of each photo address too.
- Older sold prices are in price databases.
  - eBay Product research keeps about 3 years of eBay sales (checked 2026-12).
    It is free, but it needs an eBay seller account with at least one sale, so it is a step of the user.
  - WorthPoint keeps sold items with photos from eBay and from auction houses for many years.
    It is a paid subscription, and it refuses a script with a captcha (HTTP 403, checked 2026-12).
    A subscription is the user's decision.

## Auction houses

Auction houses sell production material that rarely goes to eBay: original art, scripts, props, prints and archive items of a studio.
Their past lots keep the photos and the descriptions, so they are evidence after the sale.

- **LiveAuctioneers** shows the past lots of many auction houses, mostly in the United States, and some in Europe and Asia (checked 2026-12).
  Its search page works with a plain client, and the page holds the lot data (checked 2026-12).
  This line lists the past lots, with the address, the sale price and the title of each lot:

```bash
curl -s -A "generic-research-client/1.0" "https://www.liveauctioneers.com/search/?keyword=pee-wee%27s+playhouse&status=archive" | uv run --no-project python -I -c 'import re,sys; [print(f"https://www.liveauctioneers.com/item/{m[0]}_{m[2]}", m[1], m[3], sep=" | ") for m in re.findall(r"\"itemId\":(\d+),[^{}]*?\"salePrice\":([\d.]+),[^{}]*?\"slug\":\"([^\"]*)\"[^{}]*?\"title\":\"([^\"]*)\"", sys.stdin.read())]'
```

- A sale price of 0 usually means that the lot did not sell.
- A LiveAuctioneers lot page refuses a script with a bot check (checked 2026-12).
  Give the lot address to the user, or read an archived copy.
- **Heritage Auctions** (`ha.com`) keeps a large archive of past lots, with photos and descriptions, also of animation art and film and TV material.
  - The archive shows the sold price only to a person with a free account (checked 2026-12).
  - It refuses a script with a captcha (HTTP 403, checked 2026-12).
  - Search engines index its lot pages, so use the built-in web search with `site:ha.com` and the title, the studio or the production company.
    Then give the lot links to the user.
- Search the name of the production company and of the studio, and not only the title.
  A lot of production art often names the studio and the year.

## Alerts

An alert sends a message when a new listing matches a search, so that the user does not miss a sale.
An alert needs an account or the e-mail address of the user, so tell the user how to set it, and give the exact search words.

- **eBay**: do the search on the site of the country, select "Save this search", and turn on the messages (checked 2026-12).
  The messages come by e-mail, in the app, or by text message.
- **Craigslist**: sign in, do the search, save it, and select the "alert" box on the page of saved searches (checked 2026-12).
  A saved search covers only one city site, so save one search for each city of the media.
- **Kijiji**: do the search, and select "Notify me when new ads are posted" (checked 2026-12).
- Give the user one alert for each form of the title, and one with the format word, such as the title and "VHS".
- Write the alerts in the state of the investigation, so that a later session knows that they exist.
