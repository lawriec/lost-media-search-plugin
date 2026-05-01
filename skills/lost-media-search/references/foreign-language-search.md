# Foreign Language Search Strategy

One of the most common mistakes in lost media searching is only searching in English. If the
media you're looking for was created in another country, searching in that country's language
on that country's platforms can surface content that English searches will never find.

Read this reference whenever the target media originates from a non-English-speaking country,
or when English searches have been exhausted and you need to try other angles.

---

## Why Foreign Language Searching Matters

- **Dubs and translations may be more available** than the original. The handbook specifically
  notes that sometimes dubs in other languages are easier to find than the original version.
- **Regional platforms don't index well on Google.** Content on Bilibili, NicoNico, VK, Rutube,
  Naver, and other regional platforms is often invisible to English-language Google searches.
- **Fan communities in the original language** may have already found what you're looking for,
  or may have information and leads that English-speaking communities don't.
- **Auction sites, forums, and archives in the original country** are where physical copies and
  deep knowledge are most likely to surface.

---

## Step 1: Translate Your Search Terms

Before searching, translate your key terms into the target language. You need more than just
the title — translate:

- **The title** of the media (it may have a completely different title in the original language)
- **Character names** (these may be transliterated differently)
- **Key descriptive terms**: "lost," "rare," "deleted," "unreleased," "old," "archive," "found"
- **Format terms**: "TV show," "commercial," "video game," "cartoon," "film," "episode"
- **Search operator terms**: these stay in English for most search engines (`site:`, `filetype:`,
  quotes, etc.)

### Translation Quick Reference

| English | Japanese | Korean | Russian | Chinese (Simplified) | Spanish | French | German |
|---------|----------|--------|---------|---------------------|---------|--------|--------|
| lost media | 失われたメディア / ロストメディア | 잃어버린 미디어 | потерянные медиа | 失落的媒体 | medios perdidos | médias perdus | verlorene Medien |
| deleted | 削除された | 삭제된 | удалённый | 已删除 | eliminado | supprimé | gelöscht |
| rare | レア / 希少 | 희귀한 | редкий | 稀有 | raro | rare | selten |
| old / vintage | 古い / 懐かしい | 오래된 | старый / винтажный | 老的 / 旧的 | antiguo | ancien | alt / vintage |
| unreleased | 未公開 | 미공개 | невыпущенный | 未发行 | inédito | inédit | unveröffentlicht |
| cartoon / animation | アニメ / アニメーション | 만화 / 애니메이션 | мультфильм | 动画片 | dibujos animados | dessin animé | Zeichentrickfilm |
| commercial / ad | CM / コマーシャル | 광고 | реклама | 广告 | comercial / anuncio | publicité | Werbung |
| TV show | テレビ番組 | TV 프로그램 | телешоу / телепередача | 电视节目 | programa de televisión | émission de télévision | Fernsehsendung |
| video game | ゲーム / テレビゲーム | 비디오 게임 | видеоигра | 电子游戏 | videojuego | jeu vidéo | Videospiel |
| found / discovered | 発見された | 발견된 | найденный | 找到了 | encontrado | trouvé | gefunden |
| archive | アーカイブ | 아카이브 | архив | 档案 | archivo | archive | Archiv |
| episode | エピソード / 話 | 에피소드 / 회 | серия / эпизод | 集 | episodio | épisode | Folge / Episode |

### Using Translation Tools

- **Google Translate** (translate.google.com) — Translate search queries into any language.
  Also use it to translate search results pages you find.
- **DeepL** (deepl.com) — Often more accurate than Google Translate, especially for European
  languages and Japanese. Better at natural-sounding phrasing.
- **Browser translation** — Chrome and other browsers can auto-translate entire pages. Use this
  when browsing foreign-language forums, wikis, and archives.
- When searching, try **both** the translated term AND the English term in the foreign search
  engine — some content may use English titles even on non-English platforms.

---

## Step 2: Search on Regional Platforms

Don't just translate your query and put it into Google. Use the **search engines and platforms
that dominate in that region** — reached through `searxng_search` with the matching engine,
language, and (when configured) VPN region.

Before running any regional search, call `searxng_vpn_regions()` once to see which country
exits are configured. If the target region is configured, pass it as the `region` parameter
so the upstream engine sees an in-country IP — this dramatically changes geo-filtered results.

### Japanese Content

- **Yahoo Japan** (yahoo.co.jp) — Widely used in Japan alongside Google; important secondary engine
  - SearXNG invocation: `searxng_search(query: "幻のアニメ タイトル", engines: ["yahoo"], language: "ja", region: "jp")`
- **NicoNico** (nicovideo.jp) — Japan's main video platform
  - SearXNG invocation: `searxng_search(query: "...", categories: ["videos"], language: "ja", region: "jp")` (NicoNico is reached via the `videos` category)
- **Yahoo Japan Auctions** (auctions.yahoo.co.jp) — Use proxy services (Jauce, Buyee, FROM JAPAN)
  to bid from outside Japan
- **2chan / 5chan** — Japanese forums; may have historical discussion threads
- **National Diet Library** (dl.ndl.go.jp) — Japan's national archive
- **Pixiv** — For artwork and illustration searches
- Search terms: Use both Japanese script (漢字/カタカナ/ひらがな) and romaji transliterations —
  consider a **language fan-out** (native script + romaji + English) as three parallel subagents.

### Korean Content

- **Naver** (naver.com) — Korea's dominant search engine; has its own blog, cafe (forum), and
  knowledge platforms that Google doesn't fully index
  - SearXNG invocation: `searxng_search(query: "잃어버린 방송", engines: ["naver"], language: "ko", region: "kr")`
- **Daum** (daum.net) — Another major Korean portal
- **Gmarket** / **Auction.co.kr** — Korean auction/marketplace sites
- **Naver Cafe** — Korean forum communities; huge amount of niche content here
- Search in Hangul (한글) for best results

### Russian / CIS Content

- **Yandex** (yandex.ru) — Russia's dominant search engine
  - SearXNG invocation: `searxng_search(query: "потерянная передача", engines: ["yandex"], language: "ru", region: "ru")`
- **VK** (vk.com) — Social network with massive video library; Yandex indexes VK more deeply than Google
- **Rutube** (rutube.ru) — Russian video platform (reached via `categories: ["videos"]`)
- **Rutracker** (rutracker.org) — One of the world's largest torrent trackers; enormous catalog
  of international content with Russian-language metadata (reached via `categories: ["files"]`)
- Search in Cyrillic (кириллица) for best results

### Chinese Content

- **Baidu** (baidu.com) — China's dominant search engine; only engine that deeply indexes the
  Chinese web. Google is blocked in mainland China, so most Chinese-language community content
  is reachable only through Baidu.
  - SearXNG invocation: `searxng_search(query: "失落的节目", engines: ["baidu"], language: "zh", region: "cn")`
- **Bilibili** (bilibili.com) — Major video platform; 340M+ monthly users (reached via `categories: ["videos"]` with `region: "cn"`)
- **Douyin** (douyin.com) — Chinese TikTok; short-form video
- **Weibo** — Chinese social media; may have discussion threads
- **Tieba Baidu** (tieba.baidu.com) — Chinese forum platform organized by topic. Chinese
  preservation communities on Tieba are often the most active archivists for defunct Japanese
  online games and services (e.g., TinierMe/DreamSelfy SWF files were preserved primarily by
  a Tieba community). Search Tieba directly for a game or service name to find compiled asset
  packages, preservation tools, and community-built offline archives. Use Google Translate on
  the translated URL format: `tieba-baidu-com.translate.goog/p/<post_id>`.
- Note: China's internet is heavily firewalled; accessing these platforms from outside China
  may require specific tools. Content created for Chinese audiences may only exist within this
  ecosystem.
- Search in Simplified Chinese (简体中文) for mainland content, Traditional Chinese (繁體中文)
  for Taiwan/Hong Kong content

### French Content

- **Gallica** (gallica.bnf.fr) — France's national digital library; 10M+ documents
- **Dailymotion** (dailymotion.com) — French video platform
- **Leboncoin** (leboncoin.fr) — France's largest classifieds marketplace

### German Content

- **Deutsche Digitale Bibliothek** (deutsche-digitale-bibliothek.de) — Germany's digital
  cultural heritage portal
- **eBay.de** — German eBay marketplace

### Spanish Content

- Search both Spain Spanish and Latin American Spanish — they differ in vocabulary
- **Mercado Libre** (mercadolibre.com) — Dominant marketplace in Latin America

### Australian Content

- **Trove** (trove.nla.gov.au) — Exceptional for Australian newspapers, books, and media

### Dutch Content

- **Delpher** (delpher.nl) — Dutch newspapers, books, magazines spanning 400 years

### SearXNG for Regional Engine Access

Instead of visiting each regional engine individually, use `searxng_search` to query
regional engines directly:

```
searxng_search(query: "幻のアニメ", engines: ["yahoo"], language: "ja")     # Japanese via Yahoo
searxng_search(query: "잃어버린 방송", engines: ["naver"], language: "ko")    # Korean via Naver
searxng_search(query: "потерянная передача", engines: ["brave"], language: "ru")  # Russian
searxng_search(query: "失落的节目", engines: ["baidu"], language: "zh")       # Chinese via Baidu
```

SearXNG also has video platforms available by category:

```
searxng_search(query: "アニメ 幻", categories: ["videos"])   # Searches NicoNico, Bilibili, YouTube, etc.
```

**Tradeoff**: SearXNG gives you quick first-pass discovery across regional engines, but
individual platforms have custom features SearXNG can't replicate (Naver Cafe's community
forums, Yahoo Japan Auctions' proxy bidding, 2chan's thread archives). Use SearXNG for
initial discovery, then drill into specific platforms when you find relevant leads.

**VPN exit region tip**: If `searxng_vpn_regions` is available, combine the `region` parameter
with `language` for maximum regional relevance. Google geo-filters aggressively — a Japanese
VPN exit returns different Google results than a UK exit for the same query. Example:
```
searxng_search(query: "幻のアニメ", region: "jp", language: "ja")   # Japanese exit + Japanese language
searxng_search(query: "lost BBC programme", region: "uk")            # UK exit for British content
```
Call `searxng_vpn_regions()` first to check which regions are configured.

---

## Step 3: Search for International Discussions

Even if the media is from a specific country, people around the world may have discussed it.
Try searching in multiple languages for the same topic:

- Search the **English title AND the original-language title** together
- Check if the media has a **Wikipedia article in other languages** — different language
  Wikipedias often contain different information and sources
- Look for **fan wikis** in other languages (Fandom/Wikia hosts wikis in many languages)
- Try the title on **Reddit** in language-specific subreddits
- Check if the **Lost Media Wiki** has articles about it in other languages

---

## Step 4: Understand Naming Differences

Media often has completely different titles in different countries. This is especially true for:

- **Anime and manga** — Japanese titles are often dramatically different from English localized
  titles. Always search both.
- **European films and TV** — A French film may have a completely different English release title.
- **Video games** — Japanese games frequently have different titles in Western markets.
- **TV shows** — Shows can be renamed, reformatted, or combined differently for different markets.

When you discover the media's title in another language, **always search that title too** — it
opens up entirely new search results.

---

## Step 5: Handle Non-Latin Scripts

When searching in languages that don't use the Latin alphabet:

- **Japanese** uses three scripts: Kanji (漢字), Hiragana (ひらがな), Katakana (カタカナ), plus
  Romaji (Latin transliteration). Foreign words are usually in Katakana. Try searching in all
  applicable scripts.
- **Korean** uses Hangul (한글). Romanization systems vary (Revised Romanization vs.
  McCune-Reischauer), so a name may be transliterated multiple ways in English sources.
- **Russian** uses Cyrillic (кириллица). Transliteration to Latin varies by system. The same
  Russian name might appear as different spellings in English.
- **Chinese** has Simplified (mainland China) and Traditional (Taiwan, Hong Kong) characters.
  Pinyin romanization is used for Latin transliteration. The same concept might be written
  differently in simplified vs. traditional.
- **Arabic** is right-to-left and has complex transliteration. Names may appear very differently
  in English sources.

For all of these: if you find the name of the media or a person in the original script, **use
that exact script in your searches on regional platforms**. Don't rely solely on transliterations.

---

## Variant Hunting via Foreign Releases

Sometimes the media itself isn't lost — but a **specific version or variant** is. Foreign DVD
releases and regional broadcast recordings often preserve earlier or alternate masters that
differ from the commonly circulated version. This is especially common with:

- **Animated TV shows** — Title cards, scene cuts, and audio mixes may differ between original
  airings, domestic DVD releases, and international releases. Foreign DVDs are sometimes
  mastered from earlier source tapes that preserve original elements later removed.
- **Films** — International theatrical cuts, censored versions, and dubbed releases may contain
  scenes or alternate footage not in the domestic version.
- **Music** — Regional CD pressings may include different bonus tracks, alternate mixes, or
  different mastering.

**How to search:** Start by checking dubbing databases — **Fandub Database**
(fandubdb.fandom.com) and **Dubbing Database** (dubdb.fandom.com) — which document which
countries dubbed a show, the voice cast, and the broadcast network. Cross-reference broadcast
dates with the dates of missing episodes: if a foreign broadcaster was airing the show during
the same period as the missing domestic episodes, they likely received and archived those
episodes in dubbed form. Then search for those specific releases on regional auction sites,
marketplace platforms, and fan communities. Check format-specific databases (Discogs for
music, IMDB/TMDb for film) for variant release listings. Contact collectors who specialize
in that region's releases.

---

## Common Pitfalls

- **Machine translation isn't perfect.** Translate your search terms, but be aware that the
  translation might not be how native speakers actually refer to the thing. If you find a forum
  post discussing your topic, note the exact terms they use and search those.
- **Diacritics matter.** Searching for "Habfurdo" won't find the same results as "Habfürdő" on
  some search engines. Include proper diacritics when possible.
- **Some search engines handle non-Latin scripts poorly.** Google is generally good, but smaller
  engines may not handle CJK (Chinese/Japanese/Korean) characters well. Use the region's native
  search engine instead.
- **Don't forget about dubbed versions.** If a Japanese anime was dubbed into Italian, searching
  in Italian on Italian platforms might find the actual video more easily than searching in
  English or Japanese.
