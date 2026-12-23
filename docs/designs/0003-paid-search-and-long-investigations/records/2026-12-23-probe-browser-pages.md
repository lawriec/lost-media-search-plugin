# 2026-12-23: probe of 15 pages with a plain request and a browser

The report of a probe for PRD 0003, in two parts.
An agent that the design session started did the first part.
Its report is the section "Browser test: plain request and browser", word for word apart from the format.
In the first part, the browser did not start.
Then the maintainer approved the install of Chromium, and the design session did the second part with a script.
The design session wrote the section "The second part" from the data files of that script.
The data files and the scripts were in a temporary folder, and they are not in the repo.
[PRD 0003](../prd.md) holds the decisions that are in force.

## Browser test: plain request and browser

### 1. Conditions

- Date: 2026-12-23, 12:24 to 12:26 UTC.
- Arm P: `curl` with the client name `lost-media-toolkit/2.0.0`.
  It sends one request for each page.
- **Arm B did not run.**
  The Playwright tools load, but the browser does not start.
  The error is: `Chromium distribution 'chrome' is not found at /opt/google/chrome/chrome`.
  The rules of the test do not permit an install or a change of the browser configuration.
- The user agent of the browser, `navigator.webdriver` and the mode (headless or visible) are not known.

### 2. Results

"Not known" means that Arm B did not run.

| # | Page | Arm P: status, bytes | Arm P: class | Arm B | Does the browser add content? |
|---|---|---|---|---|---|
| 1 | Filmot, search | 403, 5116 | challenge (Cloudflare) | not run | not known |
| 2 | Discogs, release | 403, 5103 | challenge (Cloudflare) | not run | not known |
| 3 | Discogs, search | 403, 5242 | challenge (Cloudflare) | not run | not known |
| 4 | IMDb, title | 202, 0 | other: empty body | not run | not known |
| 5 | Lost Media Wiki, `/Home` | 403, 4942 | challenge (Cloudflare) | not run | not known |
| 6 | Lost Media Wiki forum | 406, 0 | refusal, empty body | not run | not known |
| 7 | Fandom, search | 403, 5223 | challenge (Cloudflare) | not run | not known |
| 8 | Rate Your Music, search | 403, 5196 | challenge (Cloudflare) | not run | not known |
| 9 | WhoSampled, search | 403, 5111 | challenge (Cloudflare) | not run | not known |
| 10 | WorldCat, search | 200, 5344 | sign-in wall (redirect to `login-search.worldcat.org`) | not run | not known |
| 11 | eBay, search | 403, 1740 | refusal ("Error Page") | not run | not known |
| 12 | Bilibili, search | 200, 270568 | content (44 different video identifiers) | not run | not known; Arm P reads it |
| 13 | Niconico, search | 200, 107087 | content (32 different video identifiers, total count 103) | not run | not known; Arm P reads it |
| 14 | TV Tropes, article | 403, 5161 | challenge (Cloudflare) | not run | not known |
| 15 | Dailymotion, search | 200, 59192 | script shell (no result, no video link) | not run | not known |

The Niconico results are in JSON data in the HTML.
The visible text without scripts holds only the title.

### 3. Counts

- Arm P reads 2 of 15 pages: Bilibili and Niconico.
- Arm P does not read 13 of 15 pages: 8 challenge, 2 refusal, 1 sign-in wall, 1 script shell, 1 empty answer (HTTP 202).
- Arm B reads: not measured.
- Pages that only the browser reads: not measured.
- Pages that nobody reads: not measured.

### 4. Limits

- The main question has no answer: there is no browser result for any page.
- Each page has one request, at one time, from one address.
  A different day can give a different result.
- This computer probably uses a VPN with the address of a hosting company.
  That can raise the number of refusals.
- The test did not try a different client name.
  Thus it does not show if the cause is the name, the address or the type of client.
- The test did not save the response headers.
  Thus the cause of the empty answers of IMDb and of the forum is not known.
- No answer was a 404.
  But a challenge page can hide a bad path, so the test does not prove that each address is correct.

## The second part: Chromium with no window and in a visible window

### 1. Conditions

- Date: 2026-12-23, 12:45 to 12:55 UTC.
- The same computer, the same network and the same 15 pages as in the first part.
- Chromium 161.0.8219.4 on Linux, which a script started through Playwright.
- Run H is Chromium with no window (headless).
  Its client name has the word `HeadlessChrome`.
- Run V is Chromium in a visible window.
  Its client name is that of a normal Chrome on Linux.
- The script did not change a client name or a property of the browser.
  `navigator.webdriver` was `true` in the two runs.
- Each run made one visit of each page, in a new browser with an empty profile.
  The script did not click, did not type and did not sign in.
- The script waited for the page for at most 30 seconds.
  Then it read the title and the number of characters of the visible text after 4 seconds and after 15 seconds.
  It waited 3 seconds before the next page.
- A page counts as read when its visible text had the content of the page at the second read.

### 2. Results

The status is that of the first answer for the page.
The number of characters is that of the visible text at the second read.

| # | Page | Run H: status, characters | Run H: class | Run V: status, characters | Run V: class |
| --- | --- | --- | --- | --- | --- |
| 1 | Filmot, search | 403, 258 | check (Cloudflare) | 403, 258 | check (Cloudflare) |
| 2 | Discogs, release | 403, 263 | check (Cloudflare) | 200, 7855 | content |
| 3 | Discogs, search | 403, 263 | check (Cloudflare) | 403, 263 | check (Cloudflare) |
| 4 | IMDb, title | 403, 13 | refusal ("403 Forbidden") | 202, 340 | check that asks for an action ("Let's confirm you are human") |
| 5 | Lost Media Wiki, `/Home` | 403, 265 | check (Cloudflare) | 403, 265 | check (Cloudflare) |
| 6 | Lost Media Wiki forum | no answer in 30 seconds | no answer | no answer in 30 seconds | no answer |
| 7 | Fandom, search | 403, 275 | check (Cloudflare) | 200, 11253 | content (search results) |
| 8 | Rate Your Music, search | 403, 265 | check (Cloudflare) | 403, 265 | check (Cloudflare) |
| 9 | WhoSampled, search | 403, 691 | refusal ("Sorry, you have been blocked") | 403, 2048 | content (search results) |
| 10 | WorldCat, search | 200, 250 | sign-in wall | 200, 250 | sign-in wall |
| 11 | eBay, search | 403, 155 | refusal ("Error Page") | 403, 155 | refusal ("Error Page") |
| 12 | Bilibili, search | 200, 2931 | content (search results) | 200, 2931 | content (search results) |
| 13 | Niconico, search | 200, 4536 | content (search results) | 200, 4502 | content (search results) |
| 14 | TV Tropes, article | 403, 260 | check (Cloudflare) | 200, 10516 | content |
| 15 | Dailymotion, search | 200, 1864 | content (search results) | 200, 1343 | content (search results) |

A check page of Cloudflare has the title "Just a moment..." and about 260 characters.
In run V, the first answer of WhoSampled was 403, and the page showed the search results at the first read, with no action.
In run V, the first answer of the Discogs release, of the Fandom search and of TV Tropes was 200.

### 3. Counts

| Route | Pages read, of 15 |
| --- | --- |
| Plain request with the client name of `lmt` (the first part) | 2 |
| Run H, Chromium with no window | 3 |
| Run V, Chromium in a visible window | 7 |

- Run H read Bilibili, Niconico and Dailymotion.
  Dailymotion is the one page that it adds to the plain request: a script makes the results of that page.
- Run V read those three, and also the Discogs release, the Fandom search, WhoSampled and TV Tropes.
- Nobody read 8 pages.
  The check stayed for Filmot, the Discogs search, the page of the Lost Media Wiki and Rate Your Music.
  IMDb asked for an action, WorldCat asked for a sign-in, eBay refused, and the forum of the Lost Media Wiki gave no answer.

### 4. Limits

- Each page has one visit on each route, from one computer and one network, on one day.
  A different day can give a different result.
- The two runs used the same build of Chromium and the same script, about 5 minutes apart.
  The only difference is the window.
- The script saved the title, the number of characters and the first 260 characters of the visible text.
  It did not compare the full text with that of a normal browser.
- The runs do not show which signal a site uses: the client name, the address, or a property of the browser.
