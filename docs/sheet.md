# The sheet command

`lmt sheet` is a command of the toolkit `lmt`.
`docs/toolkit.md` tells how the toolkit works: the start command, the output contract, the shared core and the tests.
This file tells how `lmt sheet` gets the preview frames of a video, and how it draws the sheet.
The command uses no model and no key.

`lmt sheet ITEM... [--columns 10] [--limit 120] [--out PATH]` puts the preview frames of an item of the Internet Archive on one PNG file, with the time below each frame.
`commands/sheet.py` holds the options, and `services/preview_frames.py` holds the items and the frames.
`client/contact_sheet.py` draws the sheet.

## The items and the frames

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
  So an item needs two requests, and a sheet of 302 frames needed 9 s for 13 MB.
  With one request for each frame, 120 frames would need 5 minutes at the pace of the archive.
- The zip file is data of another person.
  It goes to a hidden file, and the command reads its members in the memory, at most 10 MB of each.
  It never writes a member to the path in the zip file.
- An item with more than 500 MB of frames is skipped before the download, and a download that goes above this size stops.
- The files of a closed item have `private` set to true, and the server closes the connection for their zip file.
  So the command skips such an item with no request for the zip file.

## The sheet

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

## The text on the sheet

The decoder `ansi` of ffmpeg draws the text, and PyAV has this decoder.
It has the font of a VGA screen in its code, so the text is the same on each system and needs no font file and no process.

- The filter `drawtext` of ffmpeg needs a font file, and the ffmpeg of `imageio-ffmpeg` has no `fontconfig` to find one.
- The demuxer `tty` of ffmpeg uses the same decoder, but it needs a process, a text file and a filter graph.
- A text that fills the last line moves all lines up, so the picture of the decoder has one more line.
- A control character is a command for the decoder, such as one that deletes the screen.
  So `?` takes the place of each control character, and of each character that is not in code page 437.

## The result of lmt sheet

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
| `too_large` | 2 | Each item has more than 500 MB of frames |
| `not_writable` | 2 | The place of the sheet cannot be written, and the command sends no request |
| `http_status`, `no_answer`, `bad_answer`, `not_json` | 4 | Each item is skipped, and the service failed for one or more of them |
| `dead_proxy`, `proxy_password`, `certificate_not_trusted` | 4 | The way to the archive is blocked, as `docs/http.md` tells |
| `rate_limited` | 5 | The archive limits the requests. The result has the sheets that are complete, and the next step names the other items |

## Tests

- The tests of `lmt sheet` use recorded answers for a real item and a real zip file, and small frames of one colour.
  `tests/toolkit/sheet_run.py` reads the text of a sheet back from its pixels, with the real decoder.
- The live test in `tests/toolkit/commands/test_live_sheet.py` makes the sheet of the item of Duck and Cover, and reads its times.
