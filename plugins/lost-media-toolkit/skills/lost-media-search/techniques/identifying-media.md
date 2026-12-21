# Identifying media

This file tells how to name unidentified media from a memory, a frame, a sound or some words.

- Candidates and proof
- Chatbots
- Words
- A frame or a picture
- Anime frames
- A sound or a tune
- A memory with no material
- StackExchange

## Candidates and proof

- A name is a candidate until a source confirms it: a frame, a credit, a listing or a clip.
- Show the user the evidence, such as a frame, a clip or a cover, and ask if it matches the memory.
  Only the person with the memory can confirm the match.
- Compare each detail of the memory with the candidate, and record each detail that does not match.
  A memory often joins two works, so a detail that no candidate has can come from a second work.
- Record each candidate as a finding, with its method chain and its confidence.

## Chatbots

- A chatbot invents titles, dates, episode numbers and plot details that sound correct.
  Its answer is not a source.
- This is also true for your own guesses.
  A title that comes from your memory and not from a search result is only a candidate, so find a source before you give it to the user.
- The identification communities reject information from AI chatbots, because it is often wrong.
  Do not put a chatbot answer in a post, and do not write that a chatbot suggested a title.

## Words

- Search a remembered line in quotes.
  Memory changes words, so also search the three to five most unusual words without quotes.
- For a lyric, search the line in quotes with the word "lyrics".
  Also try words that sound the same, because people often hear a lyric wrongly.
- QuoDB (`www.quodb.com`) searches the lines of films.
  Its results load with JavaScript, so a plain read of the page shows no results (checked 2026-12).
  Use the browser of the harness, or give the link to the user.
- Read the text in a frame or a picture yourself: a title, a credit, a sign or a phone number.
  Search that text, because it is often more specific than the picture.

## A frame or a picture

1. Select the clearest frame.
   Take a frame from a video with the toolkit or with ffmpeg.
2. Make several crops: the full frame, and each distinct part, such as a face, a logo, a title or a character.
   Remove black borders and subtitles.
   An engine matches the full composition, so each crop can find a different match.
3. Search each crop in Google Lens, Yandex Images and TinEye.
   Each engine has a different index.
   In TinEye, sort the results by the oldest, to find the first appearance of the image.
4. Record each engine, each crop and each result in the search log.

These engines need an upload or a public address of the image.

- When the harness has a browser, upload the image there.
- If not, give the user the image and the engines, and the user uploads it.
- When the image has a public address already, give the user these links, with that address in place of `<image URL>`:

```text
https://lens.google.com/uploadbyurl?url=<image URL>
https://yandex.com/images/search?rpt=imageview&url=<image URL>
https://tineye.com/search?url=<image URL>
```

- Do not open the Google Lens address yourself: give it to the user.
- TinEye refuses automated readers (checked 2026-12), so give its link to the user.
- An upload to an image host makes the image public, and it can stay online.
  Ask the user before you upload a frame of the user's own material.
  Use an address that exists already, such as a frame of an Internet Archive item or the image address of the source page.
- For drawn art and illustrations, the user can also upload the image to SauceNAO (`saucenao.com`).
  Its interface for programs needs a key, so the skill does not use it.

Mock-ups help when the user remembers how something looked, but has no image:

- Make a rough picture with the same layout, colours and shapes, for example a cover, a title card, a logo or a thumbnail.
- Search with it.
  The engines match composition and colour, so a rough picture can find the real one.
- Change the mock-up with the corrections of the user, and search again.

## Anime frames

trace.moe finds the series, the episode and the time of an anime frame.
It needs no key, and it accepts an upload, so you can search it yourself.
Save the frame as a JPEG file, and replace the file name with its absolute path:

```bash
curl -s -A "generic-research-client/1.0" -X POST -H "Content-Type: image/jpeg" --data-binary "@frame.jpg" "https://api.trace.moe/search?cutBorders&anilistInfo"
```

- Treat a similarity below 0.9 as no match.
  A title card with text on black can give almost 0.9 for a wrong series, so use a scene frame (checked 2026-12).
- `cutBorders` removes black borders before the search, and `anilistInfo` adds the titles of the series.
- The free quota is 100 searches in 24 hours for each IP address, one search at a time (checked 2026-12).
- The frame goes to trace.moe, so ask the user first when the frame is private.
- Look at the frame at the time that the result gives, and compare it with your frame.
  A similar scene of another episode can give a high value.

## A sound or a tune

- When there is a recording, cut the part with the clearest melody, with ffmpeg.
  The user plays it to Shazam or SoundHound on a phone, because these are apps of the user.
- When the user can hum the tune, the user hums it in the Google app, or on SoundHound.
  The address `midomi.com` now opens SoundHound (checked 2026-12).
- For a post, the user records the hummed tune on Vocaroo (`vocaroo.com`), or enters the notes in Online Sequencer (`onlinesequencer.net`).
  Put the link in the post.
  Other people recognise a tune from a recording that no description can give.
- Describe the sound in the post too.
  Give a man or a woman, a high or a low voice, the speed, the instruments and the style.
  Also give where and when the user heard it.

## A memory with no material

- Before a post, read the FAQ of r/tipofmytongue.
  Many requests have the same few answers, and the FAQ lists them.
  For example, a song with a woman who sings "do do-do do" with no instruments is often "Tom's Diner".
- A horror scene from childhood that no film has often comes from an anthology film or an anthology TV series.
  Search the anthologies of the era and the country.
- Search the old posts of a community before a new post.
  Somebody can have solved a similar request already.

## StackExchange

These sites identify media in a question and answer form.
An accepted answer is one that the person who asked confirmed, so it is stronger evidence than a guess in a forum.
Still check it with a source.

| Site (API name) | Tag | Scope |
| --- | --- | --- |
| Science Fiction & Fantasy (`scifi`) | `story-identification` | Books, films, TV and games of science fiction and fantasy |
| Movies & TV (`movies`) | `identify-this-movie` | Films and TV |
| Literature (`literature`) | `identification-request` | Books, stories and poems |
| Arqade (`gaming`) | `game-identification` | Video games; few new questions |

- Anime & Manga StackExchange closes identification requests (checked 2026-12).
  For an anime frame, use trace.moe.
- Search the questions with accepted answers through the API.
  It needs no key for 300 requests in a day from one IP address (checked 2026-12).
  Change `site`, `tagged` and the words in `q`:

```bash
curl -s -A "generic-research-client/1.0" --compressed "https://api.stackexchange.com/2.3/search/advanced?site=scifi&tagged=story-identification&q=lighthouse&accepted=True&sort=relevance&pagesize=20"
```

- The result is JSON, and each item has a `title` and a `link`.
  Read the question and the accepted answer of each likely item.
- A new question on these sites is a public post, so the user posts it.
