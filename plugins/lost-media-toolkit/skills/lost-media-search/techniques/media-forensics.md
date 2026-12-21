# Media forensics

This file tells what the technical traits of a clip, an image or a recording show about its source, its era and its region.

- Work on a copy
- Read the stream facts
- Frame rate, lines and region
- Tape, film and broadcast traits
- Dates in the picture
- Image metadata
- Audio traits
- Speed and pitch
- Judge a copy
- Physical media and places

## Work on a copy

- Keep the unmodified original file, and do all work on a copy.
  A conversion, a crop or a restoration removes traits, and you cannot get them back.
- Keep the noise, the station logo, the tape errors and the film grain.
  They are evidence of the source.
- Record each trait as a finding, with the tool, the exact value and your reasoning.
- One trait gives low confidence.
  Two or more independent traits that agree give more confidence.
- A trait tells about the copy, and the copy can be much later than the media.
  An old trait in a file is evidence of an old copy, and a new trait is evidence only of a new encode.

## Read the stream facts

Read the stream summary that ffmpeg prints for the file.
It gives the codec, the frame size, the frame rate, the field order, the sample rate, the tags and the encoder of a video or an audio file.

- The creation date of a container is the date of the encode, not the date of the media.
  A re-upload gets a new date.
- An encoder tag names the program that made the file, for example `Lavf` (the library of ffmpeg) with its version, or the encoder of an MP3 file, which the ID3 tag `TSSE` holds.
  The release date of that version is the earliest date of the encode.
- A video site encodes each upload again, so a downloaded copy has the traits of the site and not of the first file.
  Ask the uploader for the file that they uploaded.

| Trait | What it suggests |
| --- | --- |
| MPEG-1 at 352×240 or 352×288 | Video CD, 1990s |
| MPEG-2 at 720×480 or 720×576 | DVD or digital broadcast |
| Flash video (FLV) with Sorenson Spark or VP6 | Web video, about 2002 to 2010 |
| 320×240 on a video site | Early web video; YouTube served this size until about 2008 |
| AV1 | An encode after about 2018 |
| A 4:3 frame | Most TV before the late 2000s |

## Frame rate, lines and region

| Frame rate | Source |
| --- | --- |
| 24 or 23.976 | Film; 23.976 is film that was prepared for NTSC video |
| 25 (50 fields) | PAL or SECAM video: most of Europe, Asia, Africa, Australia, Argentina |
| 29.97 (59.94 fields) | NTSC video: North America, Japan, South Korea, the Philippines, much of Latin America |
| 30 or 60, progressive | Modern digital video, game capture |

- A frame height of 480 comes from a 525-line system, and 576 comes from a 625-line system.
- Brazil uses PAL-M: PAL colour with 525 lines and 29.97 frames.
  A Brazilian tape has the frame rate of an NTSC country.
- A copy in the frame rate of another region is a conversion.
  A 29.97 copy of a European programme can come from a foreign release, which is a lead.

3:2 pulldown shows film on 29.97 video:

- Step through a scene with motion, frame by frame.
  In each group of 5 frames, 3 frames are clean and 2 frames show combing.
- A regular pattern shows film that a telecine transferred to NTSC video.
- A pattern that breaks at the cuts shows an edit on video after the transfer, for example a TV edit.

## Tape, film and broadcast traits

The VHS checklist:

- tracking noise: bars of static across the picture;
- head-switching noise: a bent or torn band at the bottom edge;
- colour that smears to the right of edges;
- a soft picture, with about 240 lines of horizontal detail;
- dropouts: short white streaks;
- noise in dark areas;
- combing on motion, because the video is interlaced.

Several of these traits together show a VHS copy.
More softness and more noise show a copy of a copy, so another copy can be nearer to the source.

Film traits:

- grain that changes in each frame;
- gate weave: the full frame moves a little;
- dust, scratches and splices, which show as one bright frame;
- cue marks: small circles at the top right, near the end of a reel, which show a projection print.

Broadcast and signal traits:

- dot crawl and rainbow colours on fine patterns show a composite signal, from a broadcast or a tape;
- a station logo, a rating icon, the commercials and the announcements tie a recording to one channel and a period;
- a recording with the breaks often keeps the date in the commercials, so keep the full recording.

## Dates in the picture

- The station logo: each graphics package of a channel lasts a few years, so the logo gives a range of years.
  Logopedia (`logos.fandom.com`) holds dated logo histories of many channels (checked 2026-12).
- In the United States, the TV rating icon in the top corner started in 1997, and the letters V, S, L and D came in late 1997.
- The commercials in a break: the products, the prices, the phone numbers, the web addresses and the release dates of advertised films.
- The copyright year in the credits.
- The background: cars, clothes, phones and computers.

## Image metadata

Read the EXIF data of a photo with Pillow.
Replace the file name with the absolute path:

```bash
uv run --no-project --with pillow python -c "import sys; from PIL import Image, ExifTags; e = Image.open(sys.argv[1]).getexif(); d = {**e, **e.get_ifd(0x8769)}; [print(ExifTags.TAGS.get(k, k), v) for k, v in d.items() if not isinstance(v, bytes)]" photo.jpg
```

Each line gives the name of a field and its value, for example `DateTimeOriginal 2010:10:17 16:36:50`.
The command does not print the binary fields, such as `MakerNote`, because they are long and not readable.

- `DateTimeOriginal` is the time of capture, and `DateTime` is the time of the last save.
  A photo of 2009 that someone saved again in 2010 shows both dates, and the gap shows an edit.
- `Make` and `Model` name the camera.
  The release date of the model is the earliest possible date of the photo.
- `Software` names the program that last saved the file.
- A `GPSInfo` line shows that the photo holds GPS fields, which can give the place.
- Most social sites remove EXIF data at upload.
  A file with full EXIF data is often nearer to the first file.
- Anyone can change EXIF data, so use it as a lead and not as proof.

## Audio traits

Make a spectrogram picture with ffmpeg, and look at it.

| Trait in the spectrogram | What it suggests |
| --- | --- |
| A line at 50 Hz, with lines at 100 and 150 Hz | Mains hum of a 50 Hz grid: most of Europe, Asia, Africa, Australia |
| A line at 60 Hz, with lines at 120 and 180 Hz | Mains hum of a 60 Hz grid: North America, much of Latin America, South Korea, Taiwan |
| A tone near 15,734 Hz or 15,625 Hz | The line whine of an NTSC or a PAL television set or video signal |
| A tone at 19 kHz | The stereo pilot of FM radio, so a radio recording |
| Nothing above about 5 kHz | AM radio or a telephone line |
| Broadband hiss at the top, and little above 15 kHz | Cassette or other analogue tape |
| Short vertical lines | Clicks of a vinyl record |
| A sharp cut at about 16 kHz | MP3 at 128 kbps or lower, or another lossy encode |

- Japan has two grids: 50 Hz in the east, with Tokyo, and 60 Hz in the west, with Osaka.
  The hum of a Japanese recording can give the half of the country.
- A file that says "320 kbps" but stops at 16 kHz is a transcode from a lower-quality file.
  The same is true for a FLAC or a WAV file with a lossy cut.
  An encode at a higher rate cannot restore frequencies that an earlier encode removed, so look for the better source.

| Sample rate | Usual source |
| --- | --- |
| 22.05 kHz | Multimedia and web audio of the 1990s |
| 32 kHz | DV camcorders in 12-bit mode, NICAM TV sound |
| 44.1 kHz | CD |
| 48 kHz | Video, broadcast and DAT |

## Speed and pitch

People often transfer tapes at the wrong speed.

- Signs: all voices and instruments are too high or too low, or the run time differs from a listing.
- Use the hum as a reference.
  A hum at 52 Hz in a 50 Hz region shows that the copy plays 4% fast.
  The 19 kHz pilot tone of FM radio is a reference too.
- Compare with a known version: the key of a song, or the run time of a scene.
- A speed change moves all frequencies by the same ratio and changes the run time.
  A pitch change alone keeps the run time.
- Film on PAL video runs at 25 frames and not 24, so it plays about 4% fast.
  The run time is 4% shorter, and the pitch is about 0.7 semitone higher, unless the transfer corrected it.
  A 96-minute PAL copy of a 100-minute film is complete.
- Correct the speed only on a copy.

## Judge a copy

These traits tell how near a copy is to the source.
They do not tell how to restore it.

- Old Eastmancolor prints fade: the cyan and yellow dyes fade first, so a faded print looks red or pink.
  A copy with a strong red colour comes from an old print.
  A copy with normal colour comes from a better element, or someone corrected the colour.
- An RF capture records the raw signal of a LaserDisc or a tape, with the Domesday Duplicator and the decoders ld-decode or vhs-decode (checked 2026-12).
  It keeps more than a capture through a player, so ask a holder if an RF capture exists.
- A good capture needs no restoration.
  Strong noise removal removes fine detail too: smooth faces, no grain and smeared text show a processed copy.
  Ask for the raw capture, because it keeps the evidence.
- An upscale adds detail that a program invented.
  A 1080p copy of a standard-definition broadcast is an upscale and not a better source.
- Each copy of a tape loses detail, so the copy with the least loss is the nearest to the source.

## Physical media and places

Read each part of a tape, a disc or a box.
Look at the end credits, the title cards, the disc menus, the inserts, the liner notes, the labels and the catalogue numbers.

- They often name other titles of a series, companion releases, the distributor and the production company, which no web page names.
  Search each new name, because it can lead to other missing titles.
- Catalogue numbers of one label come in sequence.
  A gap in the sequence shows a release that is missing from the records, so search the missing number.
- A handwritten label can give the date of a recording and the channel.

A street address on a tape, a box or a label leads to a place, such as a shop, a rental store or a studio.

- Street View in Google Maps has "See more dates", which shows older pictures of a building, back to 2007 in some places (checked 2026-12).
  Ask the user to look, or use the browser of the harness when it has one.
- The coordinates of a place in a Wikipedia article link to GeoHack, which opens the place in many map services (checked 2026-12).
