# The media commands

`lmt frame`, `lmt sheet`, `lmt captions`, `lmt find-clip` and `lmt game-names` are commands of the toolkit `lmt`.
`docs/toolkit.md` tells how the toolkit works: the start command, the output contract, the shared core and the tests.
This file tells how these commands work.
They use no model and no key.

## lmt frame

`lmt frame <FILE|URL> (--at T[,T...] | --every T [--start T] [--end T]) [--limit 200] [--format png|jpg] [--out DIR]` writes full-size frames.
`commands/media.py` holds the options, and `services/frames.py` holds the times and the files.
`client/video.py` holds each call to PyAV: the seek, the decode and the image encoders.
`client/web_file.py` holds the requests for a URL.

### The times

- A frame is the picture that is on the screen at the time: the last picture whose time is not after it.
  The first picture is the answer for a time before it.
- Each time comes from the pts of the picture, minus the start time of the file, and the command rounds it to 1 ms for a comparison.
  A frame count gives incorrect times, because the average frame rate of a file can be different from its base rate.
- `--at` gives single times.
  The frames come out in the order of the film, and each time only once.
- `--every` gives a frame at each interval from `--start` to `--end`, and always one more frame at the end.
  With no `--end`, that is the last picture of the file.
  The smallest interval is 0.001 s.
- `--limit` keeps the first times.
  A warning gives the number of frames that are left out and the first time of them, so the agent can continue from there.
- When the header has no length, the command reads the pts of each packet to find the length.
- When the last picture ends more than 1 s before a time, that time gets the last picture, and the later times get no frame.
  A warning tells this each time, because the frame is not from the time that the agent asked for.
  It occurs when the sound is longer than the picture, or when a download is not complete.

### The picture

- The largest video stream gives the picture.
  A cover picture is a video stream with the disposition `attached_pic`, and the command ignores it.
- The width is multiplied by the sample aspect ratio, so the pixels are square.
  The aspect ratio is the one of the stream: when it changes in the middle of a recording, the frames after the change keep the first one.
- An interlaced picture goes through `yadif`, together with the next picture, because `yadif` alone leaves comb lines at the edges of a part that moves.
  When the size changes at the next picture, `yadif` gets only the one picture.
- PNG has no loss.
  JPEG has a high quality and full colour resolution.
- The command does not turn a picture that has a rotation in its header, for example from a telephone.
  A player turns it.

### The seek

- A seek in MPEG-PS, MPEG-TS and AVI usually gives a picture after the time, and near the end of a file it gives no picture.
  So the next try starts 2 s, 10 s and then 60 s earlier, and the last try decodes from the start of the file.
  From a picture that is not after the time, the command decodes forward.
- When the next time is at most 5 s later, the command decodes forward with no seek.
- The decoder skips a packet that is damaged, and continues.
- In an MPEG-PS file with several very small pictures in each packet, the times of the pictures can be out of order, and then a frame can be from a time near the correct one.

### A URL

- `client/web_file.py` gives PyAV a Python object that reads an `http` or `https` URL.
  Its requests use the way of the HTTP client, so the proxy and the certificates are as `docs/http.md` tells, on each system.
  ffmpeg has its own HTTP client, but it uses one proxy also after a redirect, and it reads `no_proxy` with other rules.
- There is no retry and no pacing, because a film needs many requests.
  A 429 gives `rate_limited` with exit code 5, and each other refusal gives `video_not_read`.
  The time limit is 60 s for each read.
- A seek backward, or of more than 256 KiB forward, starts a new request from its place, with the header `Range`.
  For a server that gives only the full file, the command decodes forward from the start.
- PyAV can take an exception of the object as the end of the file.
  So the object keeps each failure in a list, and `client/video.py` stops when the list has one.
- When an answer ends before the end of the file, the object asks for the rest.
  An answer with no data is then a failure, so a short answer is never the end of the film.
- The same object reads the parts of an HLS playlist, also when each part is a range of one file.
  A part that the server refuses is empty, with a warning, and ffmpeg goes on to the next part.
  An encrypted playlist gives `video_not_read`.
- The command discards each other stream of the file.
  The files of the Internet Archive can have hint tracks at the end of the file, and a read of them between two pictures is a new request each time.
- For more than 5 frames, a warning tells the agent to download the file first.

### The result and the errors

The result has `source`, `duration` and `frames` (`at`, `time`, `picture`, `path`, `width`, `height`), and the envelope `files` give the images.
`at` and `time` are the time that the user asked for, and `picture` has the `at` and the `time` of the picture that the video shows.
A frame goes to `files/` of the investigation folder with the subject `<HH-MM-SS-mmm> <name of the source>`.
With `--out DIR`, its name is `<HH-MM-SS-mmm>-<name of the source>.<format>`, and it replaces an older file with that name.

| Code | Exit code | When |
| --- | --- | --- |
| `invalid_input` | 2 | Not one of `--at` and `--every`, `--start` or `--end` with no `--every` |
| `bad_range` | 2 | A time after the end, or `--start` after `--end` |
| `no_file` | 2 | The file does not exist |
| `not_writable` | 2 | The folder of `--out` or the folder `files/` cannot be written, and the command stops before it reads the video. Or a file cannot be written, for example on a full disk |
| `no_video` | 2 | The file has no video stream, or only a cover picture |
| `not_media` | 2 | PyAV cannot open or decode a file on this computer, or the pictures have no times |
| `bad_proxy`, `proxy_not_supported`, `bad_certificate_file` | 3 | The set-up of the network is wrong, as `docs/http.md` tells |
| `dead_proxy`, `certificate_not_trusted` | 4 | The way to the server of a URL is blocked, as `docs/http.md` tells |
| `video_not_read` | 4 | PyAV cannot open or decode the video at a URL, or the pictures have no times |
| `rate_limited` | 5 | The server of a URL limits the requests |

- The `next` text of `not_media` tells the agent to convert it with ffmpeg first.
  ffmpeg reads some files that PyAV cannot, such as some RealMedia files, and it gives a time to each picture of a raw stream.
- An error after the first frame holds the frames that are complete.

## lmt sheet

`lmt sheet ITEM... [--columns 10] [--limit 120] [--out PATH]` puts the preview frames of an item of the Internet Archive on one PNG file, with the time below each frame.
`commands/sheet.py` holds the options, and `services/preview_frames.py` holds the items and the frames.
`client/contact_sheet.py` draws the sheet.

### The items and the frames

- `ITEM` is an identifier, or an address of `archive.org` with `/details/`, `/download/`, `/embed/` or `/metadata/`.
  A wrong argument stops the command before the first request.
- `https://archive.org/metadata/<identifier>` gives the files of the item.
  A preview frame has the format `Thumbnail` and the name `<identifier>.thumbs/<video>_<seconds>.jpg`.
  Its field `original` names its video, and a frame that the user uploaded has no such field.
- The number is the time in the video.
  In three items, the picture was from this time in one, and 1.5 to 3 s before it in the two others (measured 2026-12-24).
- The distance between two frames was 5 s in a video of 90 s, 30 s in one of 10 minutes, and 100 s in one of 4 hours.
  In an item with 61 videos of about 25 minutes, each video had only four frames.
  A new frame has the size of the video, such as 720x480, and an old one is 160 pixels wide.
- `https://archive.org/compress/<identifier>/formats=THUMBNAIL` gives all frames in one zip file, with no sign-in.
  The blog of the Internet Archive documents this address.
  So an item needs two requests, and a sheet of 302 frames needed 10 s for 13 MB.
  With one request for each frame, 120 frames would need 5 minutes at the pace of the archive.
- The zip file is data of another person.
  It goes to a hidden file, and the command reads its members in the memory, at most 10 MB of each.
  It never writes a member to the path in the zip file.
- An item with more than 500 MB of frames is skipped before the download.
- The files of a closed item have `private` set to true, and the server closes the connection for their zip file.
  So the command skips such an item with no request for the zip file.

### The sheet

- The frames are in the order of the videos and of the times.
  With more frames than `--limit`, the sheet has frames at equal distances, and always the first and the last one.
- When the item has more than one video, a second line below each frame gives the number of its video, such as `#2`.
  `videos` in the result gives the names, because the font does not have the characters of each script.
  A warning tells how many videos have no frame on the sheet.
- The sheet is at most 1,640 pixels wide, so ten columns show frames of 160 pixels in full size.
  With fewer columns, a large frame keeps more of its size, and a small frame does not become larger.
- The letters have the size 16x32, because a program for vision makes a large picture smaller first.
  They stay readable when the sheet becomes 1,000 pixels wide.
- A frame that cannot be read is a grey field with its time, and a warning gives the number of such frames.
- A frame of more than 50 million pixels is not decoded, because it would fill the memory.
- The limits of the options keep a sheet below the largest picture that ffmpeg can write.

### The text on the sheet

The decoder `ansi` of ffmpeg draws the text, and PyAV has this decoder.
It has the font of a VGA screen in its code, so the text is the same on each system and needs no font file and no process.

- The filter `drawtext` of ffmpeg needs a font file, and the ffmpeg of `imageio-ffmpeg` has no `fontconfig` to find one.
- The demuxer `tty` of ffmpeg uses the same decoder, but it needs a process, a text file and a filter graph.
- A text that fills the last line moves all lines up, so the picture of the decoder has one more line.
- A control character is a command for the decoder, such as one that deletes the screen.
  So `?` takes the place of each control character, and of each character that is not in code page 437.

### The result of lmt sheet

- The result has `sheets` (`item`, `frame_count`, `of`, `videos` with `number` and `name`, `path`), `no_frames` and `skipped` (`item`, `reason`).
  `frame_count` is the number of frames that the sheet shows, and `of` is the number that the item has.
- `no_frames` holds the items that have no preview frames, such as an item with only sound, and it is no error.
- `skipped` holds an item that does not exist, an item with closed frames, and one whose request or zip file failed.
  It also holds a dark item, which is one that the Internet Archive removed from the public, with `is_dark` in its data.
  The command continues with the other items, and a warning tells when the service failed for one of them.
- With one item, `--out` is the file.
  With more, it is a folder, and a file has the name `<identifier>.png`.

| Code | Exit code | When |
| --- | --- | --- |
| `invalid_input` | 2 | An argument is no item, or each item is skipped with no failure of the service |
| `not_writable` | 2 | The place of the sheet cannot be written, and the command sends no request |
| `http_status`, `no_answer`, `bad_answer`, `not_json` | 4 | Each item is skipped, and the service failed for one or more of them |
| `dead_proxy`, `proxy_password`, `certificate_not_trusted` | 4 | The way to the archive is blocked, as `docs/http.md` tells |
| `rate_limited` | 5 | The archive limits the requests. The result has the sheets that are complete, and the next step names the other items |

## lmt captions

`lmt captions <FILE.json3|FILE.vtt|FILE.srt> [--out PATH]` changes downloaded captions to lines of the form `[HH:MM:SS] text`.
`commands/captions.py` holds the options, and `services/captions.py` holds the conversion.

- The extension of the file gives the format.
- One event of `json3`, or one cue of VTT and SRT, gives one line, with its line breaks as spaces.
  An event or a cue with no text gives no line.
- The command removes tags such as `<c>`, `<i>` and `{\an8}`, and changes HTML entities to their characters.
- Each time line in an SRT file starts a new cue, also with no empty line before it, and the command removes the number of the cue.
  A text line after an empty line stays in its cue.
- A time has one to three digits after the comma or the point, as a decimal part of a second.
  The speech captions of the Internet Archive have two.
- An auto caption in VTT rolls: each cue shows the line before above the new line, and a cue of 10 ms comes between two lines.
  A file rolls when it has a time tag in its text, or when more than a quarter of its cues take 10 ms or less.
  The second sign is for a file that a program changed from VTT to SRT.
- In a file that rolls, the command removes the first rows of a cue that are the same as the last rows of the cue before.
  An empty first row shows that the row below it is new speech.
  So speech that a person repeats stays, and in a file that does not roll each cue stays.
- The text always goes to a file, also when it is empty.
  The result has `source`, `format`, `lines` (the number of lines) and `path`.
- An unknown extension gives `unsupported_format` with exit code 2, and a file that does not exist gives `no_file`.
  A file that does not parse, or that is not UTF-8, gives `captions_not_read` with exit code 2.

`json3` is the better input, because its events do not roll.
yt-dlp writes it with `--sub-format json3`.

## lmt find-clip

`lmt find-clip CLIP RECORDING... [--speeds 0.90-1.10] [--limit 3]` finds a short sound in one or more long recordings.
`commands/find_clip.py` holds the options, and `services/clip_match.py` holds the comparison, with `numpy`.
The import of `numpy` makes the start of each command of `lmt` about 75 ms longer, on a computer where the start takes 320 ms without it.

### The comparison

- ffmpeg writes the first sound of each file to a temporary file, with one channel and 8,000 samples a second.
- Each step of 32 ms gives one row of marks, for 33 bands from 300 to 3,000 Hz.
  A mark tells if the power of a band rises or falls against the next band, from one step to the next.
  Thus noise, a new encode and a change of loudness change only a part of the marks.
- The score of a place is the part of the marks that agrees: 1 for equal sound, and near 0 for chance.
- The command compares the clip at each speed of `--speeds`, in steps of 0.01, and each place keeps its best speed.
  The range can go from 0.5 to 2.0.
  A speed of 1.04 means that the clip plays 4% faster than the recording.
- Two places of one recording are about 2 s apart or more.
- The command reads a recording in parts of one hour, so that the memory does not increase with the length.
  Each part also has the sound of the next part for the length of the clip, so a clip over the edge is complete in one part.
  A recording of 3 hours needs about 12 s and 0.45 GB of memory.

### The result of lmt find-clip

- The result has `clip`, `duration` (the length of the clip in seconds), `matches` (`recording`, `at`, `time`, `score`, `speed`, `verdict`) and `skipped` (`recording`, `reason`).
- `matches` has the places of all recordings, with the highest score first, because stdout gives only the first 5 rows of a long list.
  Each usable recording has one row or more, also when nothing agrees.
- `verdict` is `match` for a score of 0.25 or more, `weak` from 0.12, and `none` below 0.12.
  These limits are from tests with clips of 10 to 30 s, so a shorter or a longer clip gives a warning.
- When the best speed of a recording is at an end of the range, a warning gives a wider `--speeds`.
  There is no warning for the verdict `none`, because its best speed is chance.
- `skipped` holds a recording with no sound, one that is shorter than the clip at its slowest speed, and one whose sound ffmpeg cannot decode.
  The command continues with the other recordings.

| Code | Exit code | When |
| --- | --- | --- |
| `no_sound` | 2 | The clip has no sound or holds only silence, or no recording is usable |
| `no_file` | 2 | The clip or a recording does not exist |
| `not_media` | 2 | A file is not media. The command examines the head of each file before the comparison starts |
| `invalid_input` | 2 | The clip is shorter than 1 s |

## lmt game-names

`lmt game-names FILE...` gives the addresses and the file names in a `.swf`, Shockwave or `.class` file.
`commands/game_names.py` holds the argument, and `services/game_names.py` holds the read.
The command reads each file as data and does not run it.

- A `.swf` file has the format `FWS` (plain), `CWS` (zlib) or `ZWS` (LZMA), and each other file has the format `other`.
- The packed data of a `CWS` or `ZWS` file starts at a fixed place.
  In each other file, the command unpacks each zlib stream that it finds, because a Shockwave file holds many of them.
- An address starts with `http://` or `https://`.
  A file name ends with one of the extensions in `services/game_names.py`, and a space ends the name.
  The extensions of a Java game are `.class`, `.jar`, `.wav`, `.au` and `.mid`.
  For them, a longer word such as `ui.audio` or `java.class.path` is no name.
  A Flash file can have a length byte directly after a name, and the command misses the name when this byte is a letter or a digit.
- The result has `files` (`file`, `format`, `complete`) and `names` (`name`, `kind`, `file`).
  `kind` is `address` or `file`, and each name is there one time for each file.
- A file that does not exist gives `no_file` with exit code 2, and the command then reads no file.
- A file whose end is missing, or whose data is damaged, gives the names up to that point.
- The command stops at 200 MB of unpacked data for each file, because a small file can fill the memory.
- `complete` is false, with a warning, at this limit, when a stream is damaged, or when the file has less data than the size in its head.
  The command cannot tell a damaged stream of less than 4 KB from other data, so such a stream in a Shockwave file gives no warning.
  It also does not see damage in plain data, such as an `FWS` file.
  A file with no such size, such as a `.class` file, has `complete` true.
- No name is an empty result with exit code 0, and its text gives the next step for the user.

## The files

`lmt frame`, `lmt sheet` and `lmt captions` write each file with `files.write_result`.
The data goes to a hidden `.part` file first, and the file gets its name when the data is complete.

## Tests

- `tests/toolkit/make_media.py` makes small media files with the ffmpeg of `imageio-ffmpeg`.
  The grey level of the film in `tests/toolkit/count_film.py` counts its frames, so a test can tell which picture came out.
- `tests/toolkit/media_server.py` is a web server on 127.0.0.1 for the tests with a URL, with http or with a new certificate for https.
  `tests/toolkit/local_proxy.py` is the proxy for them.
- The tests of `lmt sheet` use recorded answers for a real item and a real zip file, and small frames of one colour.
  `tests/toolkit/sheet_run.py` reads the text of a sheet back from its pixels, with the real decoder.
- The caption files in the form of YouTube are made by hand, because the licence of a real one is not certain.
  The SRT transcript in the form of the Internet Archive is the start of a real one.
- The tests of `lmt find-clip` make their sounds with `numpy`, and one recording is longer than one hour.
  The tests of `lmt game-names` make each kind of game file.
- The live tests in `tests/toolkit/commands/test_live_frame.py` get the film Duck and Cover from the Internet Archive, and compare the frame at 0:48 with a small thumbnail of the title card.
- The live test in `tests/toolkit/commands/test_live_sheet.py` makes the sheet of the item of Duck and Cover, and reads its times.
- The live test in `tests/toolkit/commands/test_live_captions.py` gets the captions of a public NASA video from the Internet Archive, and checks that no line comes two times in sequence.
