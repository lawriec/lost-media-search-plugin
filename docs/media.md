# The media commands

`lmt frame`, `lmt captions`, `lmt find-clip`, `lmt compare` and `lmt game-names` are commands of the toolkit `lmt`.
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
  `services/sound_marks.py` makes the marks, also for `lmt compare`.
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
- `at` counts from the start of the recording, also when its sound starts later, and `matches` has the places of all recordings, with the highest score first, because stdout gives only the first 5 rows of a long list.
  Each usable recording has one row or more, also when nothing agrees.
- `verdict` is `match` for a score of 0.25 or more, `weak` from 0.12, and `none` below 0.12.
  These limits are from tests with clips of 10 to 30 s, so a shorter or a longer clip gives a warning.
- When the best speed of a recording is at an end of the range, a warning gives a wider `--speeds`.
  There is no warning for the verdict `none`, because its best speed is chance.
- `skipped` holds a recording that is no media, that has no sound or damaged sound, or that is shorter than the clip at its slowest speed.
  The command continues with the other recordings.

| Code | Exit code | When |
| --- | --- | --- |
| `no_sound` | 2 | The clip has no sound or holds only silence, or no recording has sound |
| `no_file` | 2 | The clip or a recording does not exist |
| `not_media` | 2 | The clip is not media, or no recording is |
| `invalid_input` | 2 | The clip is shorter than 1 s, or the recordings are not usable for different reasons |

## lmt compare

`lmt compare FILE FILE... [--limit 20] [--out PATH]` finds the parts that two or more recordings share, by their sound and by their picture.
`commands/compare.py` holds the options, and `services/compare.py` holds the files, the pairs and the result.
`services/recording_rows.py` reads a file, and `services/shared_parts.py` finds the shared parts of two files, with `numpy`.

### The rows of a recording

- One run of ffmpeg writes two files to a temporary folder.
  One has the first sound, with 8,000 samples a second, and the other one has grey pictures of 64 x 64 pixels, 8 each second.
  The two start at the start of the file, also when a stream starts later.
  When ffmpeg cannot decode one of the two, the command uses the other one and gives a warning.
- Each 1/8 s gives one row for the sound: the marks of `lmt find-clip`, from windows of 0.5 s.
- Each 1/8 s also gives one row for the picture: the change of the brightness of 36 cells in 0.5 s.
  The command first removes the edges that are still, such as a black bar or the room around a television.
  It subtracts the mean change of all cells, because a camera changes its exposure.
  It divides by the usual size of the changes near the row, so a film with little motion has the same weight.

### The search

- The command compares each window of 10 s of the first file with each place of the second one.
  It does this at each speed from 0.90 to 1.10, in steps of 0.01 for the sound and 0.02 for the picture.
  Another speed gives other rows for the second file only.
- Chance gives a high score for one window, but not for some windows in sequence at places that stay on one line.
  So the command joins such windows, also over a hole of up to 30 s, because a silent or a still scene proves nothing.
- Then the agreement of each row gives the start and the end of the part.
  A part ends when the rows do not agree for more than 3 s, and when the two files have content there.
  When only one file has content, such as a scene that is black or silent in the other one, it ends after 5 s to 10 s.
  A shorter such scene does not end it, because the noise of a poor copy in a dark scene looks the same.
- A part gets the verdict `weak` when each tested minute of it agrees almost as well after a shift of 1 s to 30 s.
  Examples are a beep, a loop and one light that changes, but a score of 0.90 or more stays a `match`.
- The command keeps the 30 best places of each window and the 1,000 best chains of windows for each pair and kind.
  So a long loop gives some rows that are only parts of the true one.
- A weaker part drops out when stronger parts hold half of it or more in the two files.
  So music that repeats gives no more rows, and a commercial that one file has two times gives two rows.
- The sound and the picture make one part when they are on one line and one holds 80% of the other.
  If not, each one has its own row, and `only_in` always uses the two alone.

### The result of lmt compare

- The result has `files`, `shared_parts`, `only_in` and `skipped`, and the help tells their fields.

- `score` is 1 for equal recordings and near 0 for chance, and a joined part has the higher score of the two.

- `verdict` comes from the score and from the length with content, because chance does not hold a score for a long time.
  The strength of a part is its score, multiplied by the square root of its length in units of 10 s.

  | | `match` | `weak` | The most that chance gave |
  | --- | --- | --- | --- |
  | Sound | A strength of 0.30 and a score of 0.25 | A strength of 0.20 | A strength of about 0.15 |
  | Picture | A strength of 0.75 and a score of 0.40 | A strength of 0.65 | A strength of about 0.60 |

- A part below `weak` is not in the result.

- `only_in` is the rest of each file after all parts with the verdict `match`, in pieces of 5 s or more.
  So a `weak` part is also there.
  The sound and the picture count alone, and `by` tells which one has no match, such as the sound of a dub.
  A piece where `by` changes has some rows, of 3 s or more.

- `--limit` applies to each pair of files, with a warning for the parts that are left out.
  `--out` writes the full result as JSON, and `--limit` does not change this file or `only_in`.

- `speed` comes from the line of the windows for a part of 60 s or more.
  For a shorter part it is the nearest step of the search, so it can be wrong by 0.01, or by 0.02 for a part of the picture.

| Code | Exit code | When |
| --- | --- | --- |
| `no_file` | 2 | A file does not exist |
| `invalid_input` | 2 | The command has fewer than two different files, or the files are not usable for different reasons, or `--out` is one of the recordings |
| `not_media`, `no_sound` | 2 | Fewer than two files are usable, and each other one has this reason. The message gives the reason for each one |
| `not_writable` | 2 | The command cannot write to the place of `--out`, before it reads a file |

- A file that is not usable goes into `skipped`, and the command continues with the others.
  The reasons are: no media, damage, no sound and no moving picture, and a length below 10 s.
  A picture that stays still, such as a cover, is no moving picture.

### The limits of lmt compare

- It does not find a part of less than about 10 s with certainty.
- By the picture, it does not find a mirrored or a turned copy, or a still picture.
  It also does not find a picture whose black bars change in the file.
  The sound finds such a copy when the two files have the same sound.
- It does not find a copy whose speed differs by more than 10%.
- The start and the end of a part are correct to about 1 s, and to about 3 s for a part near 10 s.
  Silence or a black picture at the end of a part can stay outside it.
- No test has a real recording with a camera in front of a television, so its score is not known.
- Two recordings of two hours need about 3 minutes on a computer with 12 cores, and 1.3 GB for `lmt` and 0.6 GB for ffmpeg.
  Each recording more adds its own time to decode, and about 10 to 40 s for each pair.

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

`lmt frame`, `lmt captions` and `lmt compare` write each file with `files.write_result`.
The data goes to a hidden `.part` file first, and the file gets its name when the data is complete.

## Tests

- `tests/toolkit/make_media.py` makes small media files with the ffmpeg of `imageio-ffmpeg`.
  The grey level of the film in `tests/toolkit/count_film.py` counts its frames, so a test can tell which picture came out.
- `tests/toolkit/media_server.py` is a web server on 127.0.0.1 for the tests with a URL, with http or with a new certificate for https.
  `tests/toolkit/local_proxy.py` is the proxy for them.
- The caption files in the form of YouTube are made by hand, because the licence of a real one is not certain.
  The SRT transcript in the form of the Internet Archive is the start of a real one.
- The tests of `lmt find-clip` make their sounds with `numpy`, and one recording is longer than one hour.
- The tests of `lmt compare` make films of random grey areas with `numpy`.
  One test puts a film into a still room, as a camera in front of a television does.
- The tests of `lmt game-names` make each kind of game file.
- The live tests in `tests/toolkit/commands/test_live_frame.py` get the film Duck and Cover from the Internet Archive, and compare the frame at 0:48 with a small thumbnail of the title card.
- The live test in `tests/toolkit/commands/test_live_captions.py` gets the captions of a public NASA video from the Internet Archive, and checks that no line comes two times in sequence.
