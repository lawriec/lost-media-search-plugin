# Media forensics

This file tells what the technical traits of a clip, an image, a recording, a film or a tape show.
They can give its source, its era and its region.

- Rules for traits
- Facts about the stream
- Frame rate, lines and region
- Tape, film and broadcast traits
- Hidden data in a tape signal
- Dates in the picture
- Places
- Image metadata
- Audio traits
- Constant tones
- Speed and pitch
- Judge a copy
- Film edge codes
- Videotape formats
- Labels, boxes and discs

The file about audio and video has the command for each measurement here.

## Rules for traits

- Keep the unmodified original file, and do all work on a copy.
  A conversion, a crop or a restoration removes traits: the noise, the station logo, the tape errors and the film grain.
- Record each trait as a finding, with the tool and the exact value.
- One trait gives low confidence.
  Two or more independent traits that agree give more confidence.
- A trait tells about the copy, and the copy can be much later than the media.
  An old trait is evidence of an old copy, and a new trait is evidence only of a new encode.

## Facts about the stream

Read the facts about the file with ffmpeg.
Look at the codec, the frame size, the frame rate and the field order.
Look also at the sample rate, the tags and the encoder.

- **The creation date** of a container is the date of the encode, and a re-upload gets a new date.
- **The encoder tag** names the program that made the file, for example `Lavf` (the library of ffmpeg) with its version.
  An MP3 file has it in the ID3 tag `TSSE`.
  The release date of that version is the earliest date of the encode.
- **A video site** encodes each upload again, so a downloaded copy has the traits of the site.
  Ask the uploader for the file that they uploaded.

| Trait | What it suggests |
| --- | --- |
| MPEG-1 at 352×240 or 352×288 | Video CD, 1990s |
| MPEG-2 at 720×480 or 720×576 | DVD or digital broadcast |
| Flash video (FLV) with Sorenson Spark or VP6 | Web video, about 2002 to 2010 |
| 320×240 on a video site | Early web video; YouTube served this size until about 2008 |
| DivX or Xvid in an AVI file | File sharing of the early 2000s |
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
- **Brazil** uses PAL-M, with 525 lines and 29.97 frames, so a Brazilian tape has the frame rate of an NTSC country.
- **A copy in the frame rate of another region** is a conversion.
  A 29.97 copy of a European programme can come from a foreign release, which is a lead.

**3:2 pulldown** shows film on 29.97 video.
Count the repeated fields with ffmpeg, or look at 10 frames of a scene with motion.

- About 4 repeated fields in 10 frames show film that a telecine transferred to NTSC video.
  In the picture, each group of 5 frames has 3 clean frames and 2 frames with comb lines.
- Almost no repeated fields, with comb lines in each frame that has motion, show a video source, such as a video camera.
- A pattern that breaks at the cuts shows an edit on video after the transfer, for example a TV edit.
- Trap: a copy with a new size or with no interlacing has lost the pattern, so its count proves nothing.

## Tape, film and broadcast traits

Several of these traits together show a VHS copy:

- tracking noise: bars of static across the picture;
- head-switching noise: a bent or torn band at the bottom edge;
- colour that smears to the right of edges;
- a soft picture, with about 240 lines of horizontal detail;
- dropouts: short white streaks;
- noise in dark areas;
- comb lines on motion, because the video is interlaced.

Film traits:

- grain that changes in each frame;
- gate weave: the full frame moves a little;
- dust, scratches and splices, which show as one bright frame;
- cue marks: small circles at the top right, near the end of a reel, which show a projection print.

Broadcast and signal traits:

- dot crawl and rainbow colours on fine patterns show a composite signal, from a broadcast or a tape;
- snow, a second faint image or a moving pattern of slanted lines shows a recording from the air, with an aerial;
- a station logo, a rating icon, the commercials and the announcements tie a recording to one channel and a period.

## Hidden data in a tape signal

The lines above the picture of a tape that a person recorded from the air can hold data of the broadcast.
Ask the holder for a capture with these lines, and ask them to keep the tape after the transfer.
A normal video file, a download and a cropped copy do not have them.

- **Line 21 of a US tape** holds the closed captions, and sometimes data about the programme.
  Ask for a capture of 486 lines or more, and read it with ffmpeg.
- **The studio timecode (VITC)** is on many professional tapes.
  Ask for a capture with the lines above the picture, such as 512 lines for NTSC or 608 for PAL.
  ffmpeg reads it.
- **Teletext of a PAL tape** holds pages of that day, with news, weather and TV listings, which date the recording.
  `https://github.com/ali1234/vhs-teletext` reads them from a raw capture of the tape on Linux.
  `https://teletextarchaeologist.org/` recovers pages from tapes, and its menu has "Tape donation and loans", so the holder can ask there.
  Trap: the text button of a television works for S-VHS and not for VHS, so an empty page there proves nothing.

## Dates in the picture

- **The station logo**: each graphics package of a channel lasts a few years, so the logo gives a range of years.
  Logopedia (`https://logos.fandom.com/api.php`) holds dated logo histories of many channels.
  Its pages refuse a script with a challenge, and its MediaWiki API answers (checked 2026-12).
  So search and read its articles through the API.
  For channels of Russia and its neighbours, use Telepedia in the same way.
  The file for Russia gives its address.
- **The TV rating icon of the United States** in the top corner started in 1997.
  The letters V, S, L and D came in late 1997.
- **The commercials in a break**: the products, the prices, the phone numbers, the web addresses and the release dates of advertised films.
- **The area code of a phone number** in North America gives a place, and an earliest date from the start of the code.
  An old code with a place that later got a different code gives a latest date.
  `https://www.lincmad.com/npa-dates-2.html` lists the codes by date (checked 2026-12).
  A code with a middle digit of 2 to 8 is from 1995 or later.
- **The copyright year** in the credits, which is often in Roman numerals.
  Trap: a new version of the credits can have a later year than the work.
- **The background**: cars, clothes, phones and computers.
  The newest item gives the earliest year of the recording.

## Places

- **A street address** on a tape, a box or a label leads to a shop, a rental store or a studio.
  Street View in Google Maps has "See more dates", which shows older pictures of a building, back to 2007 in some places (checked 2026-12).
  Use the browser of the harness, or ask the user to look.
- **The coordinates of a place** in a Wikipedia article link to GeoHack, which opens the place in many map services (checked 2026-12).
- **Sun and shadow**: with a date, a time and a rough place, `https://www.suncalc.org/` gives the direction and the length of a shadow.
  Compare them with the frame, to find the direction of the camera and to remove false places.
  With a known place, the same comparison gives the time of the day or the season.
  Trap: it does not give a place alone.

## Image metadata

Read the EXIF data of a photo with Pillow, and give the absolute path of the photo:

```bash
uv run --no-project --with pillow python -c "import sys; from PIL import Image, ExifTags; e = Image.open(sys.argv[1]).getexif(); d = {**e, **e.get_ifd(0x8769)}; [print(ExifTags.TAGS.get(k, k), v) for k, v in d.items() if not isinstance(v, bytes)]" photo.jpg
```

- `DateTimeOriginal` is the time of capture, and `DateTime` is the time of the last save.
  A gap between them shows an edit.
- `Make` and `Model` name the camera.
  The release date of the model is the earliest possible date of the photo.
- `Software` names the program that last saved the file.
- A `GPSInfo` line shows that the photo holds GPS fields, which can give the place.
- Most social sites remove EXIF data at upload, so a file with full EXIF data is often nearer to the first file.
- Trap: anyone can change EXIF data, so use it as a lead and not as proof.

**The thumbnail in the EXIF data** can show the picture before a crop.
This line saves it as a new file, or prints `no thumbnail`:

```bash
uv run --no-project --with pillow python -c "import sys; from PIL import Image; d = Image.open(sys.argv[1]).info.get('exif', b''); i = d.find(b'\xff\xd8'); open(sys.argv[2], 'xb').write(d[i:]) if i > 0 else print('no thumbnail')" photo.jpg files/thumbnail.jpg
```

**A PDF or an Office file** can name its author, its program and its dates.
The first line reads a PDF, and the second one reads a `.docx`, `.xlsx` or `.pptx` file:

```bash
uv run --no-project --with pypdf python -c "import sys, pypdf; print(pypdf.PdfReader(sys.argv[1]).metadata)" paper.pdf
uv run --no-project python -c "import sys, zipfile; print(zipfile.ZipFile(sys.argv[1]).read('docProps/core.xml').decode())" paper.docx
```

## Audio traits

Make a spectrogram with ffmpeg, and look at it.

| Trait in the spectrogram | What it suggests |
| --- | --- |
| A line at 50 Hz, with lines at 100 and 150 Hz | Mains hum of a 50 Hz grid: most of Europe, Asia, Africa, Australia |
| A line at 60 Hz, with lines at 120 and 180 Hz | Mains hum of a 60 Hz grid: North America, much of Latin America, South Korea, Taiwan |
| A tone near 15,734 Hz or 15,625 Hz | The line whine of an NTSC or a PAL television set or video signal. Trap: a television set in the room also gives it, so it does not prove a broadcast. |
| A tone at 19 kHz | The stereo pilot of FM radio, so a radio recording |
| Nothing above about 5 kHz | AM radio or a telephone line |
| Broadband hiss at the top, and little above 15 kHz | Cassette or other analogue tape |
| Short vertical lines | Clicks of a vinyl record |
| A constant tone, such as the hum, whose pitch slowly rises and falls | Analogue tape with an unstable speed |
| A sharp cut at about 16 kHz | MP3 at 128 kbps or lower, or another lossy encode |

- **Japan** has two grids: 50 Hz in the east, with Tokyo, and 60 Hz in the west, with Osaka.
- **A false high quality**: a FLAC, a WAV or a 320 kbps file that stops at 16 kHz is a transcode from a lower-quality file.
  Look for the better source.

| Sample rate | Usual source |
| --- | --- |
| 22.05 kHz | Multimedia and web audio of the 1990s |
| 32 kHz | DV camcorders in 12-bit mode, NICAM TV sound |
| 44.1 kHz | CD |
| 48 kHz | Video, broadcast and DAT |

## Constant tones

A constant line that no row of the table explains can name the broadcaster, because the equipment of a station can add its own tone.

1. List the exact constant tones of the recording with ffmpeg.
2. Get other recordings of each possible station, from the same years and, if possible, the same programme.
3. List their tones, and compare the frequencies and the levels.
   The same rare tone in the recordings of one station, and not in the others, points to that station.
4. On a tape with many songs, group the songs by their tones, because a group can come from one station.

- Trap: correct the speed of the copy first, because a wrong speed moves each tone.
- Trap: a tone in all recordings of one collector comes from the equipment of the collector.

## Speed and pitch

People often transfer tapes at the wrong speed.

- **Signs**: all voices and instruments are too high or too low, or the run time differs from a listing.
- **The reference tone**: list the constant tones, and divide the correct frequency by the measured one.
  A hum at 52 Hz in a 50 Hz region shows that the copy plays 4% fast.
  The 19 kHz pilot of FM radio and the line whine are references too.
- **A known version**: compare the key of a song, or the run time of a scene.
- A speed change moves all frequencies by the same ratio and changes the run time.
  A pitch change alone keeps the run time.
- **Film on PAL video** runs at 25 frames and not 24, so it plays about 4% fast.
  The run time is 4% shorter, and the pitch is about 0.7 semitone higher, unless the transfer corrected it.
  Thus a 96-minute PAL copy of a 100-minute film is complete.

Correct the speed of a copy with ffmpeg, before a comparison of voices or a music recognition.

## Judge a copy

These traits tell how near a copy is to the source.

- **More softness and more noise** show a copy of a copy, so another copy can be nearer to the source.
- **A strong red or pink colour** comes from an old Eastmancolor print, because its cyan and yellow dyes fade first.
  A copy with normal colour comes from a better element, or someone corrected the colour.
- **Smooth faces, no grain and smeared text** show strong noise removal.
  Ask for the raw capture.
- **A 1080p copy of a standard-definition broadcast** is an upscale, with detail that a program invented, and not a better source.
- **An RF capture** records the raw signal of a LaserDisc or a tape, with the Domesday Duplicator and the decoders ld-decode or vhs-decode (checked 2026-12).
  It keeps more than a capture through a player, so ask a holder if an RF capture exists.
- **The same picture in two copies**: compare two frames with the image hash in the file about audio and video.

## Film edge codes

The edge of a film, outside the holes, shows symbols that give the year of manufacture.
Ask a seller or a holder for a sharp photo of the edge, near the words `KODAK` or `SAFETY`.

Kodak film of the United States, 16 mm and larger, and Super 8 from 1965:

| Years | Symbols (● circle, ■ square, ▲ triangle, + cross, x) |
| --- | --- |
| 1916 to 1981, with a repeat each 20 years | 1916 ●, 1917 ■, 1918 ▲, 1919 ●●, 1920 ■■, 1921 ▲▲, 1922 ●■, 1923 ●▲, 1924 ▲■, 1925 ■●, 1926 ▲●, 1927 ■▲, 1928 ●●●, 1929 +, 1930 ▲+, 1931 ●+, 1932 ■+, 1933 +▲, 1934 +●, 1935 +■ |
| 1968, the exception | ++ |
| 1982 to 1993 | 1982 ●■x, 1983 x▲x, 1984 ▲■▲, 1985 ■●▲, 1986 ▲●▲, 1987 ■▲▲, 1988 ++▲, 1989 x+▲, 1990 ▲+▲, 1991 x+x, 1992 ■+▲, 1993 +▲▲ |
| 1994 to 2005 | 1994 +●▲, 1995 +■▲, 1996 x●▲, 1997 x■▲, 1998 x▲▲, 1999 ●x▲, 2000 ■■▲, 2001 ▲▲●, 2002 ●■●, 2003 ●▲●, 2004 ▲■●, 2005 ■●● |

For example, ●▲ is 1923, 1943 or 1963.

- **The factory** is a dot between the letters of `SAFETY`: `S•AFETY` United States, `SA•FETY` Canada, `SAF•ETY` United Kingdom, `SAFE•TY` France, `SAFET•Y` Australia.
- Trap: film from Canada and the United Kingdom has other symbols and other cycles before 1951.
  Film of 8 mm has other symbols before 1965, and 16 mm film from France and Germany from 1934 to 1939.
  Their tables, and the two-letter codes from 1989 on, are in the guide of Kodak: `https://www.kodak.com/content/products-brochures/Film/Guide-to-Identifying-Year-of-Manufacture-for-KODAK-Motion-Picture-Films.pdf`.
- **Fuji**: the first two digits of the four-digit code are the year.
- **DuPont**, 1956 to 1974, uses letters: `https://www.filmpreservation.org/userfiles/image/PDFs/fpg_10.pdf` has the table, together with the Kodak table.
- **The word `NITRATE`**, or 35 mm film with no `SAFETY`, can show nitrate film from before the early 1950s, which burns very easily.
  Tell the holder not to project it, and to call a film archive.
- Trap: the code gives the year of the film stock, and the print can be some years later.
  A print also can show the edge symbols of the negative, so the latest year counts.

## Videotape formats

The format in a photo gives an earliest date and a probable kind of holder.

| Format | From | How it looks | Usual user |
| --- | --- | --- | --- |
| 2-inch Quad | 1956 | Open reel of about 30 cm, tape 5 cm wide | TV stations, to the early 1980s |
| 1/2-inch open reel | 1965 | Open reel of 13 or 18 cm | Schools, artists, community groups, to the late 1970s |
| U-matic (3/4-inch) | 1971, SP 1986 | Large cassette, 22 × 14 × 3 cm, or 18 × 12 × 3 cm | TV news, schools, companies |
| Betamax | 1975 | Cassette of 16 × 10 cm, smaller than VHS | Homes, to the late 1980s |
| VHS | 1976, S-VHS 1987 | Cassette of 19 × 10 cm | Homes, screeners |
| 1-inch Type C | 1978 | Open reel of about 30 cm with a wide hub, tape 2.5 cm wide | TV studios, to the 1990s |
| Betacam | 1982, SP 1986 | Cassette of 24 × 14 cm, or the size of Betamax | TV stations, masters |
| Video8 | 1984, Hi8 1989 | Cassette of 9 × 6 cm | Home cameras |
| D2, D3 | 1988, 1990 | Large cassette, for example 25 × 15 cm | TV masters |
| Digital Betacam | 1993 | The sizes of Betacam | TV masters |
| MiniDV, DVCAM, DVCPRO | 1995 | Cassette of 7 × 5 cm, or 12 × 8 cm | Cameras, TV news |
| Digital8 | 1999 | The size of Video8 | Home cameras |

- `https://www.arts.texas.gov/wp-content/uploads/2012/04/video.pdf` has photos, labels and sizes of 15 formats (12 MB, checked 2026-12).
- Trap: a small Betacam cassette has the shape of a Betamax cassette, so read the label.
- A professional format shows a copy from a station, a studio or a distributor, which is nearer to the master than a home tape.
- A holder of an old format often cannot play it.
  So ask for the tape and not only for a file.

## Labels, boxes and discs

Read each part of a tape, a disc or a box.
Look at the end credits, the title cards, the disc menus and the inserts.
Look also at the liner notes, the labels and the catalogue numbers.

- **Other names on the item**: other titles of a series, companion releases, the distributor and the production company.
  Search each new name.
- **Catalogue numbers** of one label come in sequence.
  A gap in the sequence shows a release that is missing from the records, so search the missing number.
- **A handwritten label** can give the date and the channel of a recording.
- **The full recording**: ask for the commercial breaks too, because they often keep the date.
