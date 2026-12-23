# 2026-12-23: research on reverse image search

A research report for PRD 0003, from an agent that the design session started.
The text is word for word, apart from the format.
[PRD 0003](../prd.md) holds the decisions that are in force.

## Reverse image search for the agent: official APIs, quality and a benchmark

Research date: 2026-12-23.
No account was made, no money was spent, and no API was called.
All facts come from pages that were read on this date, unless a mark says otherwise.

Marks:

- **[read]**: the page was read today through a fetch tool or curl.
- **[snippet]**: only a search result summary was seen, and the page itself did not open or was not opened.
- **[inferred]**: a conclusion from the facts, not a statement of a page.

### 1. The short answer

1. Test Google Cloud Vision Web Detection first.
   It is official, a plain API key works, it takes image bytes, and the first 1,000 images each month are free.
   The benchmark costs 0 USD.
2. Expect poor results for a frame from the middle of a video.
   The limit is the index: search engines hold thumbnails and still pictures, and not each frame.
   In one 2026 test, Google Lens found the source video in only 26% of cases, with 16 frames for each video.
   Web Detection is reported as weaker than Lens.
3. Expect useful results for a thumbnail, a cover, a logo, a poster and a press photo.
4. No page gives a measured hit rate of Web Detection for old TV frames.
   Only the benchmark can give it.
5. Web Detection gives no date.
   The TinEye API gives a crawl date, but its smallest bundle is 200 USD.

### 2. Google Cloud Vision Web Detection

#### 2.1 The request

- `POST https://vision.googleapis.com/v1/images:annotate`, with the feature type `WEB_DETECTION` [read: <https://docs.cloud.google.com/vision/docs/detecting-web>].
- The image is one of these [read: <https://docs.cloud.google.com/vision/docs/request>]:
  - `image.content`: the bytes in base64.
    No public address is necessary.
  - `image.source.imageUri`: a `gs://` address or a public HTTP(S) address.
- The API description says that Google cannot guarantee the fetch of an HTTP address, because the host can refuse it.
  It says not to depend on external addresses in production [read: `https://vision.googleapis.com/$discovery/rest?version=v1`, revision 20261211].
  So `lmt` must send bytes.

```json
{"requests":[{"image":{"content":"<base64>"},
  "features":[{"type":"WEB_DETECTION","maxResults":50}]}]}
```

#### 2.2 The answer

Field texts [read: <https://docs.cloud.google.com/vision/docs/reference/rest/v1/AnnotateImageResponse>]:

| Field | What it holds |
|---|---|
| `fullMatchingImages[].url` | Full matches. They can be resized copies |
| `partialMatchingImages[].url` | Images that share some key-point features, for example an original and its crop |
| `pagesWithMatchingImages[]` | `url`, `pageTitle` (can hold HTML), and the full and partial matches on that page |
| `visuallySimilarImages[].url` | Similar images. This is not a match |
| `webEntities[]` | `entityId`, `description` in English, `score` |
| `bestGuessLabels[]` | `label` and `languageCode`: the best guess of the topic |

Traps:

- The entity `score` is not normalized, and you cannot compare it between two images.
- The `score` of an image and of a page is deprecated.
- `includeGeoResults` has no effect now (discovery document above).
  A forum reply of 2025 still recommends it.
- **There is no date field.**
  So the answer cannot tell the first appearance of an image.

#### 2.3 Limits

| Limit | Value | Source |
|---|---|---|
| `maxResults` | Default 10. A maximum: not found | <https://docs.cloud.google.com/vision/docs/detecting-web> [read] |
| Image file | 20 MB | <https://docs.cloud.google.com/vision/quotas> [read] |
| JSON request | 10 MB, thus an image of about 7.5 MB in base64 [inferred] | the same page |
| Images in one request | 16 | the same page |
| Requests | 1,800 each minute | the same page |
| Image size | At least 640x480 is recommended. No value for Web Detection only | <https://docs.cloud.google.com/vision/docs/supported-files> [read] |
| Formats | JPEG, PNG, GIF (first frame), BMP, WEBP, RAW, ICO, PDF, TIFF | the same page |

- Some users report a maximum of 7 or 10 results for each list [snippet: community.apigee.com 725948 and coderapp.vercel.app 65763255].
  The benchmark must send `maxResults: 50` and record the count.
- A VHS frame is often smaller than 640x480.
  Test it as it is, and also after an increase of its size.

#### 2.4 Price

- Units 1 to 1,000 each month: free.
  After that: 3.50 USD for each 1,000 [read: <https://cloud.google.com/vision/pricing>].
- One feature on one image is one unit.
  The free units are for each feature.
- One picture with 3 crops is 4 units.
  So the free units are sufficient for 250 such pictures each month [inferred].
- **A billing account is necessary for the free units** [read: <https://docs.cloud.google.com/free/docs/free-cloud-features>].
  Use above the limit costs money with no question to the user.

#### 2.5 Terms and privacy

Source: <https://docs.cloud.google.com/vision/docs/data-usage> [read].

- An online request stays in memory, and Google does not write the image to disk.
- Google does not use the content to train its Vision features.
- Google does not publish the content and does not share it with a third party.
- Google keeps some metadata for a time, such as the time and the size of a request.
- Human review: the page does not tell.

The service terms say that a customer must not use an AI/ML service to develop a similar or competing product [read: <https://cloud.google.com/terms/service-terms>, section 17].
That page has no rule about Web Detection and no rule about the storage of its results.

#### 2.6 Authentication

**A plain API key works, and a service account is not necessary.**

- "The POST request must authenticate by passing either an API key or an OAuth token" [read: <https://docs.cloud.google.com/vision/docs/request>].
- "When making any Vision API request, pass your key as the value of a `key` parameter" [read: <https://docs.cloud.google.com/vision/product-search/docs/auth>].
- The Google codelab uses a key with curl, and it includes `WEB_DETECTION` [read: <https://developers.google.com/codelabs/cloud-vision-intro>].
- The main authentication page of Vision does not name keys, so a reader can get the wrong idea [read: <https://docs.cloud.google.com/vision/docs/auth>].
- Google prefers the header `x-goog-api-key` to the query parameter [read: <https://docs.cloud.google.com/docs/authentication/api-keys-use>].
  `lmt` uses this header for Gemini already.
  The Vision pages show only the `key` parameter, so confirm the header in the first test.
- A key must have at least one API restriction when you make it in the console [read: <https://docs.cloud.google.com/docs/authentication/api-keys>].

**Can the project of AI Studio hold the Vision API?**
Yes, by inference: each Gemini key belongs to a Google Cloud project [read: <https://aistudio.google.com/docs/api-key>].
No page says it for Vision by name.
But the same key and the same project are not a good idea:

- Since 2026-05-28, AI Studio makes "auth keys", which are restricted to the Gemini API by default.
  So the present Gemini key probably does not work for Vision.
- Vision needs billing on the project.
  Billing moves the Gemini project from the free tier to the paid tier, with prepaid credits [read: <https://aistudio.google.com/docs/billing>].
- Prepaid Gemini credits cannot pay for Vision.

So use a second project and a second key.

#### 2.7 Set-up steps for one person

These steps join the pages above.
They were not run.

1. Open `https://console.cloud.google.com/` and sign in.
2. Make a new project, for example `lmt-vision`.
   Do not use the project of the Gemini key.
3. In "Billing", make a billing account or select one, and link it to the project.
4. In "APIs & Services", "Library", find "Cloud Vision API" and select "Enable".
5. In "APIs & Services", "Credentials", select "Create credentials", then "API key".
6. For the API restriction, select "Cloud Vision API" only.
   Do not select the service account checkbox: a standard key is sufficient.
7. Put the key in an environment variable, for example `GOOGLE_VISION_API_KEY`.
8. Set a budget alert in "Billing".
   An alert does not stop the use (not checked today).

The same key with the command line (steps 4 to 6):

```text
gcloud services enable vision.googleapis.com
gcloud services api-keys create --display-name=lmt-vision --api-target=service=vision.googleapis.com
```

This is more friction than the Gemini key: a project, a billing account, an API to enable and a key.

### 3. Evidence of quality

#### 3.1 Web Detection in comparison with Lens

| Evidence | What it says | Strength |
|---|---|---|
| Google forum, 2025-07-03 and 07 <https://discuss.google.dev/t/difference-google-lens-vs-google-cloud-vision-api/193387> [read] | A user gets less accurate and less relevant results than from Lens for the same image. The reply says that the two do not use the same stack or models, and that no public Google Cloud service has the features and performance of Lens | Medium. One user, product images. The writer of the reply is not proved to be Google staff |
| Google forum, 2022 <https://discuss.google.dev/t/get-cloud-vision-api-as-good-as-google-lens/87908> [read] | A team gets generic labels for used shoes, where Lens does well. No answer | Low |
| Google group, 2021-08-22 <https://groups.google.com/g/cloud-vision-discuss/c/17vtu2CG48E> [read] | The entities became much worse after April 2021 for identity documents. No reply | Low |
| Google Cloud Community 834361 [snippet; the page now gives 404] | For copyright tracking, Google image search returned results that the API did not | Low |
| Search Community 354905783 [snippet; the page showed no posts] | Vision matches are weak, and Lens by hand finds the target sites | Low |

All the evidence that was found has the same direction: weaker than Lens.
**No measured comparison was found.**
Vendor pages repeat the claim, but they sell Lens scrapers, so they are not evidence.

#### 3.2 Frames of video

- **EVID-Bench, arXiv 2606.04098 (2026)** <https://arxiv.org/html/2606.04098> [read].
  This is the best evidence.
  For each video, 16 frames went to Google Lens, with the top 10 results for each frame.
  Lens found the source video in **26%** of cases.
  Agents that watched the video and then searched with text found it in 23% to **60%** of cases, with at most 6 candidates.
  The reason in the paper: a search works when the frame matches a thumbnail, a cover or another visible picture, but "arbitrary internal video frames are not reliably indexed".
  The paper calls the method a useful second channel, and not a sufficient first channel.
  It tests recent manipulated videos, not old TV, and it tests Lens, not Vision.
- **RW-Post, arXiv 2512.22933** [read in the PDF].
  This one uses Vision Web Detection, for the images of fact-check claims.
  The search returned a usable page for **543 of 1,267** claims (43%).
  These are pictures that spread on the web, so this is an easier case than a TV frame.
  "Usable" is not the same as "correct".
- **GDELT, 2020** <https://blog.gdeltproject.org/using-googles-cloud-vision-api-to-contextualize-an-entire-news-broadcast-through-reverse-image-search/> [read].
  It sent a full CNN hour to Vision.
  It found the Getty photo and the iStock video behind two shots.
  It gives no match rate.
  In a second test, a person first cut the text off the frame <https://blog.gdeltproject.org/contextualizing-television-imagery-with-reverse-web-image-search-caption-analysis-and-exif-metadata/> [read].
  So Web Detection can match a TV frame when the same picture is on the web as a still.
- **Bellingcat, 2019** <https://www.bellingcat.com/resources/how-tos/2019/12/26/guide-to-using-reverse-image-search-for-investigations/> [read].
  Final score: Yandex 9 of 14, Google 3.5, Bing 2.
  No engine does much with an image below 200x200.
  A crop changes the result very much.
  The test is from before Lens replaced the Google search by image, so the order of the engines can be different now.

Not found: a test of old TV, VHS or low resolution with any engine, and a report of Web Detection from a lost media community.

#### 3.3 The two direct questions

- **Does Web Detection give the first date of an image?**
  No. No field holds a date.
  The agent can look at the page or at its Wayback captures, but this is a separate step.
- **Is its index smaller or older than that of Lens?**
  Not found.
  Google does not publish it.
  The reports agree that the ranking and the results are weaker, but they do not show if the index is the cause.

### 4. TinEye API

- **Price**: 5,000 searches for 200 USD, 10,000 for 300 USD, 50,000 for 1,000 USD, 1,000,000 for 10,000 USD [read: <https://blog.tineye.com/new-image-search-pricing/>, dated 2015-08-03].
  The help pages still give the same four sizes and "a 5,000 search bundle for $200" [read: <https://help.tineye.com/article/169-purchasing-search-bundles>, <https://help.tineye.com/article/275-signing-up>].
  The live price page shows a bot check to a script, so its price today was not read.
- **Smallest bundle**: 5,000 searches, valid for two years.
  Payment is by credit card.
- **Free tier**: none.
  A sandbox gives fake results for one picture only.
  The website is free for non-commercial use [read: <https://help.tineye.com/article/239-is-tineye-free-to-use>].
- **Features** [read: <https://api.tineye.com/rest/docs/openapi.json>]:
  - An upload or an image address, with the header `X-API-KEY`.
  - `sort` = `score`, `size` or `crawl_date`, and `order` = `asc` or `desc`.
    So "oldest first" is possible.
  - Each match has `score`, `query_match_percent`, an overlay image and `backlinks` with `url`, `backlink` and `crawl_date`.
  - The crawl date is the day when TinEye found the image.
    It is a latest limit for the first appearance, and not the first appearance.
  - The API makes each image smaller, to 300 px on the short side.
    So a VHS frame loses little here.
- **Privacy**: TinEye does not save the image and does not add it to the index [read: <https://help.tineye.com/article/244-does-tineye-keep-images-i-upload-during-a-search>].
- **Index**: TinEye says that the Google index is larger, that TinEye has fewer false matches, and that it keeps old results.
  It does not usually index social media [read: help articles 177 and 178].
- **Frames of video**: no test was found.
  TinEye finds copies of the same picture, and not a different picture of the same subject [read: help article 235].
  So a frame matches only if that frame, or a crop of it, is a picture on a page.
  Expect fewer hits than Lens, but a hit is good evidence [inferred].

The value for lost media is the crawl date.
200 USD before the first real search is too much friction for a normal user.

### 5. Yandex Search API

- **State**: active.
  The documentation is now at `aistudio.yandex.ru`.
- **Request**: `POST /v2/image/search_by_image` with one of `url`, `data` (at most 3,145,728 characters of base64) or `id`.
  Also `site`, `page` and `familyMode` [read: <https://aistudio.yandex.ru/docs/en/search-api/api-ref/ImageSearch/searchByImage.html>].
- **Answer**: JSON with `images[]`: `url`, `format`, `width`, `height`, `passage`, `host`, `pageTitle`, `pageUrl`.
  There is no date and no match score.
- **Price**: about 7.50 USD for each 1,000 image search requests, without tax.
  No free tier is given [read: <https://aistudio.yandex.ru/docs/en/search-api/pricing>].
- **Quota**: 10 requests each second [read: <https://aistudio.yandex.ru/docs/en/search-api/concepts/limits.html>].
- **Terms** (in force since 2026-08-09): use on the customer's product is permitted, but the order of the results must not change [read: <https://yandex.com/legal/cloud_terms_search_api/en/index.md>].
  This rule goes against a command that joins or sorts results.

**Can a person outside Russia sign up and pay?**
On paper, yes, but with doubt:

- The live pages say that a non-resident can be a customer, pays in USD, and uses a Visa or Mastercard from a non-Russian bank.
  The minimum payment is 1 USD [read: <https://yandex.cloud/en/docs/billing/qa/non-resident>, <https://yandex.cloud/en/docs/billing/qa/payment>].
- Some countries are not supported "due to technical reasons".
  The page does not name them.
- A new account of a non-resident waits for approval, up to three business days.
  The page asks for a certificate of incorporation, so it is written for companies.
- An account of an individual has a verification, and Yandex can refuse it.
- Older copies of these pages say that only a business outside Russia and Kazakhstan can register [snippet].
  The live pages do not say this now.

Yandex was the best engine in the 2019 Bellingcat test.
But the sign-up is not a good fit for a plugin with low friction.
The sanctions position for the user's country was not checked.

### 6. Other official APIs

| Service | State | Reverse image search in the API | Price |
|---|---|---|---|
| Lenso.ai | Active | Yes, with "duplicates", "similar" and "places" [read: <https://lenso.ai/en/page/api>] | Developer plan, up to 5,000 calls each month. The page showed no price [read: <https://lenso.ai/pricing>]. Third parties say 2,800 USD each month [snippet]. It also sells face search |
| Bing Visual Search | **Retired** on 2025-08-11 with all Bing Search APIs [read: <https://learn.microsoft.com/en-us/lifecycle/announcements/bing-search-api-retirement>] | No. The replacement is text grounding for Azure agents | n/a |
| Kagi | Active | **No.** The API has only `/search` and `/extract`, and no image input [read: <https://kagi.com/api/docs/_spec/openapi.json>]. The website has the feature | n/a |
| Brave | Active | **No.** Image search takes a text `q` only [snippet: <https://api-dashboard.search.brave.com/app/documentation/image-search/query>] | n/a |
| SauceNAO | Active | Yes, for anime, manga and drawn art, with a free account key | Free limits: not found on an official page, because the site refuses a script (403). A wrapper example shows 4 left in 30 seconds and 99 left in a day [read: <https://pypi.org/project/saucenao-api/>, 2021] |
| Copyseeker | Active | Yes. "Every tool is also an API" [read: <https://copyseeker.net/>] | Premium at 9 USD each month, with 1,000 credits and API access. The free plan has no API [read: <https://copyseeker.net/pricing>]. One search is 1 credit [snippet] |
| Hive Media Search | Active, for companies | Yes, with its own index of "billions of images" [read: <https://thehive.ai/apis/reverse-image-search>] | The price page now sends you to `deploy.com`, which says "Contact Sales" [read]. An older listing gave 3 USD for each 1,000 [snippet] |
| trace.moe | Active | Yes, for anime frames, with the time in the episode | Free, no key. Tested on 2026-12-20 in the earlier record |
| Gemini "Grounding with Google Search" | Active | No. The model writes text queries from the prompt [read: <https://aistudio.google.com/docs/google-search>] | n/a |

Copyseeker does not say where its results come from.
If it reads other engines, it is a scraper, and the rule "official interfaces only" excludes it.
Ask the company before you use it.

### 7. Scrapers of Google Lens (not candidates)

SerpApi, SearchApi and similar services sell the results of Google Lens without an agreement with Google.
Google sued SerpApi under section 1201 of the DMCA.
The court dismissed the claims on 2026-07-20 and the amended complaint on 2026-11-09, with 21 days to correct it [read: <https://serpapi.com/blog/court-dismisses-googles-amended-complaint-against-serpapi/>, written by a party].
MediaPost reports that Google then withdrew the complaint in December, without prejudice, so Google can sue again [snippet: mediapost.com article 420206; the page gives 403].
The rulings say that Google did not plead its case sufficiently, and the pages that were read report no ruling that the scraping is lawful.
The product rule excludes these services in all cases.

### 8. Services for faces

PimEyes and similar face search services are not candidates, because of privacy.

### 9. The benchmark

#### 9.1 The question

Does a call to the API find something that the agent does not find with its eyes and a text search?
The paper in section 3.2 shows that the text route is strong, so it must be the baseline.

#### 9.2 The images

Use 16 images from sources with a known answer.
For each image, write the correct title and at least one correct page before the test.
Images 1 to 4 come from one source, so the result shows the effect of each change.

| # | Kind | What it tests |
|---|---|---|
| 1 | The YouTube thumbnail of a found lost commercial | Easy case: the picture is on the web |
| 2 | A frame from the middle of the same video, not the thumbnail | The usual case |
| 3 | Image 2, cropped to the product or the person, with no borders and no text | Effect of a crop |
| 4 | Image 2 at 240 lines with strong compression | Effect of low quality |
| 5 | A frame from a VHS recording on the Internet Archive, not on YouTube | Another host |
| 6 | A frame that a Lost Media Wiki article shows as a picture | A still on a wiki |
| 7 | A title card of an old TV programme | Text and logo |
| 8 | A station ident or a bumper | Logo in motion |
| 9 | A logo of a small company that no longer exists | Entity result |
| 10 | A cover scan of a VHS tape or a game | Flat print |
| 11 | A photo of the same cover at an angle, with reflections | The user's own photo |
| 12 | A frame of live action media in Japanese | Another language |
| 13 | A frame of an obscure cartoon that is not anime | Drawn art |
| 14 | A press photo or a newspaper advertisement for a programme | Print material |
| 15 | A frame of a popular film | Positive control: a miss here shows a fault in the test |
| 16 | A frame of your own home video | Negative control: each "match" is false |

Do not use a private person in image 16.
Use at least 6 different sources, and prefer cases that the agent cannot know from its training.
Do not use an image that names its own title in text, except images 7 and 10.

#### 9.3 What a hit is

| Mark | Rule |
|---|---|
| **A: match** | A page in `pagesWithMatchingImages`, or a full or partial match, shows the same item, and a person confirms it |
| **B: identity** | No correct page, but an entity, a label or a page title gives the correct title or maker |
| **C: clue** | A correct but wide fact, for example the network, the country or the decade |
| **Miss** | Nothing useful |
| **False lead** | A wrong title in the first 3 pages, or a wrong best guess |

`visuallySimilarImages` alone is never a hit.
A generic label such as "cartoon" is a miss.

#### 9.4 What to record

For each image and each engine:

- The mark, and the rank of the first correct page.
- The count of full matches, partial matches and pages, and the count with `maxResults` 10 and 50.
- The count of wrong pages in the first 10.
- The time of the call and the units used.
- The size of the image that was sent.
- If a date can be found: the oldest date, and where it came from.

Compare four routes:

1. **Text baseline**: the agent looks at the image and does a text search, with no image search.
2. **Vision API** on the full image, and also on one crop.
3. **Google Lens by hand**: this is the upper limit, and it is the product now.
4. **Yandex and TinEye by hand** on their websites, for the same images.

The most important number is **new hits: marks A or B from Vision where the text baseline has a miss**.

#### 9.5 A rule for the decision

These limits are a proposal, and the maintainer must agree them before the test.
Use the 14 images without the two controls.

- **Build `lmt image`** if Vision gives 3 or more new hits, at least half the hits of Lens by hand, and at most 3 false leads.
- **Write only a recipe in the skill, or do nothing,** if Vision gives 1 or 2 new hits.
- **Stop** if it gives no new hit.
  Keep the links for the user, because Lens by hand is better.
- If the hits are only on thumbnails, covers and logos (images 1, 6, 9, 10 and 14), a command can still be useful, but its help must say so.

Sixteen images are few.
The result shows a large difference, but not a small one.

#### 9.6 Cost

The Vision plan is 16 full images and 16 crops, each with `maxResults` 10 and 50: 64 units.

| API | Calls | Cost of the use | Cash that is necessary |
|---|---|---|---|
| Google Vision | 64 | 0 USD in the free units (0.22 USD without them) | 0 USD, but a billing account |
| Yandex Search API | 32 | 0.24 USD | 1 USD minimum payment, plus an approval |
| TinEye API | 32 | 1.28 USD | **200 USD** (smallest bundle) |
| TinEye website by hand | 32 | 0 USD | 0 USD for non-commercial use |
| Copyseeker | 32 | 32 credits [snippet for the rate] | 9 USD for one month |
| Lenso.ai API | 32 | not found | about 2,800 USD each month [snippet]. The site gives 10 free searches [snippet] |
| SauceNAO | 1 or 2 (drawn art) | 0 USD | 0 USD, but an account |

The hand search takes the most time: 16 images on 3 sites are 48 searches.

### 10. Recommendation

1. **Run the benchmark with Google Vision only.**
   It costs 0 USD, and the script is one HTTP request.
   Do not write the command before the result.
2. **Do the comparison with Lens, Yandex and TinEye by hand.**
   Do not buy a TinEye bundle for the test.
   Think about the TinEye API later, only if the crawl date finds facts that the Wayback Machine does not.
3. **Do not use Yandex, Lenso.ai, Hive or Copyseeker now.**
   The causes are the sign-up, the price, or an unknown source of results.
4. **Keep trace.moe for anime** and SauceNAO for drawn art.
   They do a different task.
5. **Keep the links for the user** in all cases.
   Web Detection does not replace Lens.

What to expect [inferred, not measured]:

- Thumbnails, covers, logos, posters and press photos: often a hit.
- A frame from the middle of a video: usually a miss.
  Lens itself was at 26% with 16 frames for each video.
- Low-quality VHS frames and home recordings: almost always a miss.
- `webEntities` and `bestGuessLabels` often give general words, and the agent can take them for an identification.
  This is the largest risk.
- No date.

If the benchmark is good, keep `lmt image` small:

- One command that takes a file, sends bytes, and prints pages, full matches, partial matches, entities and labels as separate groups.
- A text in the result that an entity is a clue and not an identification.
- An optional key.
  Without it, the agent gives the links to the user, as now.
- A question to the user before a private image goes to Google, the same rule as now.

### 11. Not found or not checked

- A measured hit rate of Web Detection on TV frames, on VHS or in comparison with Lens.
- The maximum of `maxResults`, and the size or the age of the index.
- The price on the live TinEye page and the price of the Lenso.ai Developer plan.
- The list of countries that Yandex Cloud refuses.
- The official free limits of SauceNAO.
- The original page about the withdrawal of the Google complaint against SerpApi.
- If the header `x-goog-api-key` works for Vision, and if a key of AI Studio can get the Vision API.
  The first test answers both.
