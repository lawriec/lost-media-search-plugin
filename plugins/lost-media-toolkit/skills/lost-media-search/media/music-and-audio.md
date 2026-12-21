# Music and audio

This file tells where songs, albums, radio and other recordings survive, why they get lost, and which music databases help.

- Why recordings get lost
- Where recordings survive
- Archived pages of streaming services
- Rhythm game files
- Radio
- MusicBrainz
- Discogs
- Other music databases

## Why recordings get lost

- A small label or the artist made few copies, and never put the recording online.
- A streaming service removes a recording when a licence ends, when a distributor closes, or when a sample is not cleared.
- A site deletes or loses its uploads, and the artist kept no copy.
- A radio station did not record its programmes, or it kept only its logs.

## Where recordings survive

Look for each of these, because a recording often survives inside other media.

- A physical copy with a collector: a record, a tape, a CD, or a promotional copy for radio stations.
- An archived page of a streaming service, with a short preview of each track.
- A file of a rhythm game that holds the song.
- A video that used the song: a fan upload, a TV performance, a commercial, or a slideshow with the song as background.
- A sample or a cover in another song, which can hold part of the recording and confirms that it existed.
- A recording of a radio programme that played the song.

## Archived pages of streaming services

The Wayback Machine holds pages of streaming services, and some captures hold the track list, the cover art and the preview audio of a release that the service removed.

- An archived Spotify album page from 2019 holds the track names, the address of the cover art, and a `preview_url` for each track (checked 2026-12).
  The `preview_url` points to a 30-second preview file under `p.scdn.co/mp3-preview/`.
- The Wayback Machine holds many of these preview files as audio (checked 2026-12).
  Read the archived album page, take the `preview_url` of the track, and look for an archived copy of that address.
- Not every preview file has a capture.
  Record a preview with no capture as a dead end, with its address.
- Pages of other services can hold the same data.
  Before you tell the user that a preview survives, open the capture and confirm that it holds audio.

## Rhythm game files

Players of rhythm games make maps for songs, and a map package often holds the song itself.

- A beatmap package of the game osu!, a file that ends in `.osz`, holds the song as an MP3 or Ogg file with the map data (checked 2026-12).
  Search the beatmap listing at `osu.ppy.sh/beatmapsets` by title or artist.
  The site gives downloads to signed-in users, so the user downloads the package.
- A StepMania simfile pack usually holds the song with the step data.
  Zenius-I-Vanisher, `zenius-i-vanisher.com`, lists many packs (checked 2026-12).
- A `.osz` file is a ZIP archive, so you can list and extract its files with no game.
- A map can use a short cut of the song, or a version with a changed speed or pitch.
  Compare the length and the pitch with the facts about the original before you call it a find.

## Radio

- Listeners and disc jockeys recorded radio programmes as "airchecks".
  REELRADIO, `reelradio.com`, holds airchecks of US Top 40 radio (checked 2026-12).
  Many cities have their own collections, for example RadioTapes.com for Minneapolis and Saint Paul (checked 2026-12).
- Search for the call sign or the name of the station, with the year and the word "aircheck".
- An aircheck often cuts the music and keeps the voice of the disc jockey.
  So it can confirm that a song aired, also when it does not hold the full song.

## MusicBrainz

MusicBrainz is an open database of artists, releases and recordings.
It gives the label, the catalogue number, the barcode, the country and the date of each release, and links to other databases.
Its API needs no key.

```bash
curl -s -A "lost-media-search/2.0 ( generic research client )" "https://musicbrainz.org/ws/2/recording?query=recording:%22Let%20Down%22%20AND%20artist:Radiohead&limit=3&fmt=json"
```

- Send a User-Agent with a client name, because MusicBrainz can refuse a request without one.
- Send at most one request each second, because MusicBrainz throttles faster clients.
- Status 503 means a throttle, not a missing record.
  Wait some seconds and send the request again: on 2026-12-21, two or more 503 results often came before a 200.
- To search for a release, use `ws/2/release` with fields such as `release:`, `artist:`, `label:`, `catno:` and `barcode:`.
- MusicBrainz has gaps for self-released, local and non-Western music.
  So a missing entry is not evidence that the recording did not exist.

## Discogs

Discogs lists each pressing and each edition of a release.
Each entry can have the label, the catalogue number, the text in the run-out groove, the credits, and photos of the sleeve and the labels.

- Read the photos and the notes.
  They can name the studio, the producer or the pressing plant, which are leads that a search does not give.
- The statistics page of a release, `discogs.com/release/stats/<release id>`, lists the members who have the release in their collection (an archived copy from 2024 showed the list; checked 2026-12).
  A member who has the release can have the audio.
- A message to a member goes from the user's Discogs account.
  Write a draft for the user, and record the member as a contact.
- The site refuses automated readers, and its API needs authentication for release data (checked 2026-12).
  So read archived copies, or give the links to the user.
- Members write the entries, so check each fact against the photos of the item.

## Other music databases

| Database | What it gives |
| --- | --- |
| RateYourMusic, `rateyourmusic.com` | Cover art and release data for self-released and small releases that other databases do not have |
| WhoSampled, `whosampled.com` | Samples, covers and remixes, which can hold part of a lost recording |
| VocaDB, `vocadb.net` | Vocaloid, UTAU and other voice-synthesizer songs, with the producer and each video of the song, with its service, date and type (checked 2026-12) |

- RateYourMusic and WhoSampled refuse automated readers (checked 2026-12).
  Give the links to the user, or read archived copies.
- VocaDB marks each video of a song as an original upload or a reprint.
  So it gives the service and the date of the original upload, also when that video is gone.
