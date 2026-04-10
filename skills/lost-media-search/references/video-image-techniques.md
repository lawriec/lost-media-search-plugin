# Video & Image Analysis Techniques

Niche technical techniques for identifying, dating, verifying, and recovering lost video and
image media. Load this reference when you have video files, screenshots, or image fragments
to analyze, need to determine the source format or era of footage, or are trying to identify
unknown video content.

---

## Video Codec & Format Forensics

### Codec Artifacts as Dating Clues

Different codecs leave distinct forensic traces:

- **DivX/Xvid**: Use a reduced intensity palette (220/225 levels for luminance/chrominance per ITU-R BT.601-7). Common in early 2000s file sharing
- **H.264**: Macroblocks, prediction residuals, and motion vectors extractable for encoding history analysis. Dominant from ~2005 onward
- **MPEG-2**: DVD and early digital broadcast standard. Visible macroblocking at low bitrates
- **MPEG-1**: VCD format, very early digital video (~1993). Low resolution (352×240)
- **VP6/VP8/VP9**: Flash video (VP6) → YouTube (VP8/VP9). VP6 = pre-2010 web video
- **AV1**: Post-2018 next-gen codec. If present, content or encoding is recent

### Resolution & Aspect Ratio Dating

| Resolution/Ratio | Era | Context |
|-----------------|-----|---------|
| **4:3 (1.33:1)** | Pre-2005 | Standard TV from 1930s through early 2000s. Film standard from 1917 |
| **16:9 (1.78:1)** | 2005+ mainstream | HD TV standard. Cinema adoption began 1950s, TV adoption 1990s–2000s |
| **240p–360p** | Pre-2008 | Early web video, mobile video |
| **480i/480p (SD)** | Pre-2009 | NTSC DVD standard (720×480). Most consumer video before HD |
| **576i/576p** | Pre-2009 | PAL DVD standard (720×576). European SD |
| **720p** | 2005–2015 | Early HD. First mainstream HD resolution |
| **1080i/1080p** | 2007+ | Full HD. Became mainstream ~2010 |
| **4K (2160p)** | 2014+ | Consumer 4K adoption. If present, recent content or remaster |

### Identifying Source Format from Visual Artifacts

| Artifact | Source Format |
|----------|-------------|
| **Tracking lines** (horizontal static bars) | VHS — head/tape misalignment |
| **Color bleed** (colors smearing horizontally) | VHS — chroma bandwidth only ~0.6 MHz vs ~2.5 MHz luma |
| **Horizontal resolution ~240 lines** | VHS (luma ~240, chroma ~60 lines) |
| **Cleaner color, ~400 lines resolution** | S-VHS or Betacam |
| **Separate luminance/chrominance (4:2:2 sampling)** | Betacam SP — professional/broadcast origin |
| **Comb filter artifacts** (rainbow patterns on edges) | Composite video source (VHS, old broadcasts) |
| **Dot crawl** (moving dots along color boundaries) | Composite video signal interference |
| **Film grain** (organic, random texture) | Film source (8mm, 16mm, 35mm) |
| **3:2 pulldown cadence** (repeating 2-3-2-3 field pattern) | Film transferred to NTSC video via telecine |
| **Clean, sharp macroblocking** | DVD or digital broadcast compression |
| **Interlacing combing on motion** | Any analog TV source or interlaced digital capture |

### Interlacing — What It Reveals

Interlaced video combines odd and even scanlines displayed sequentially (fields). Key forensic uses:

- **All broadcast TV, VHS, S-VHS, Beta, LaserDisc, 8mm, Hi8, and most DV are interlaced** (60 fields/sec appearing as ~30 frames for NTSC)
- **Film-mode detection**: Algorithms can detect telecine patterns by measuring interlacing artifacts during motion — distinguishes film-origin from video-origin content
- **Tampering detection**: In authentic interlaced video, inter-field and inter-frame motion are equivalent. Doctored video shows inconsistent motion between fields
- **CCTV multiplexing**: Security systems often multiplex 4+ cameras onto one tape by recording to alternating fields, creating distinctive split-camera patterns
- **Sensor Pattern Noise**: Every camera sensor leaves a unique noise pattern that persists across fields — can identify specific cameras

### Frame Rate as Origin Fingerprint

| Frame Rate | Origin |
|-----------|--------|
| **24 fps** | Film (cinema standard since early 1900s) |
| **23.976 fps** | Film adapted for NTSC video systems |
| **25 fps** | PAL video (Europe, Australia, parts of Asia/Africa). Tied to 50 Hz power |
| **29.97 fps** | NTSC video (Americas, Japan). Originally 30 fps, shifted for color TV compatibility |
| **30 fps** | Modern digital video, game capture, some web content |
| **50 fps** | PAL high frame rate (sports broadcasts, modern European content) |
| **60 fps** | Modern digital, game capture, high-frame-rate web content |

If a video is 25 fps, it's PAL-region origin. If 29.97, it's NTSC-region. If 24/23.976,
it originated on film. These are strong origin indicators.

---

## Video Analysis Tools

| Tool | Type | Best For |
|------|------|----------|
| **ffprobe** (FFmpeg) | Free, CLI | Detailed stream analysis. Codec, bitrate, frame rate, resolution, embedded tags. Scriptable (JSON/XML/CSV output) |
| **MediaInfo** | Free, CLI+GUI | Comprehensive container analysis. User-friendly. Faster than ffprobe for container-level inspection |
| **VLC** | Free | Quick playback with codec info display (Tools → Codec Information). Good for visual inspection |
| **HandBrake** | Free | Shows source details during encoding. Useful for identifying interlacing and telecine |
| **DaVinci Resolve** | Free (full version paid) | Professional color grading, frame-by-frame analysis, restoration tools |

### Quick Analysis Commands

```
# Full technical analysis of a video file
ffprobe -show_streams -show_format -print_format json video.mp4

# Just the video stream basics
ffprobe -select_streams v:0 -show_entries stream=codec_name,width,height,r_frame_rate,pix_fmt video.mp4

# MediaInfo one-liner
mediainfo --Inform="Video;%Format% %Width%x%Height% %FrameRate%fps %BitRate/String%" video.mp4
```

---

## Image Metadata & Forensics

### EXIF Data

Digital images (especially photos) embed EXIF metadata automatically:

- **Timestamp**: Exact capture date/time
- **Camera**: Model, manufacturer, unique identifier
- **GPS**: Location coordinates (if enabled — common on phones)
- **Settings**: Aperture, ISO, shutter speed, focal length, white balance
- **Software**: Editing applications that processed the image
- **Thumbnail**: Sometimes contains the original uncropped image

**Warning**: EXIF can be edited or stripped with basic tools. Treat as potentially compromised
without corroborating evidence.

### Tools

| Tool | Best For |
|------|----------|
| **ExifTool** (Phil Harvey) | Industry standard. CLI. Supports ~180 formats. Reads/writes/strips metadata. Essential for forensics |
| **Jeffrey's EXIF Viewer** (exif.regex.info) | Web-based. Quick analysis without installing anything |
| **FOCA** | Document metadata extraction (PDFs, Office docs, images). Useful for finding author info |

### Detecting Image Manipulation

- **Error Level Analysis (ELA)**: Recompresses image at different quality levels and compares — tampered areas show different compression artifacts
- **Edge inconsistencies**: Composited images often have blurring anomalies at boundaries
- **JPEG ghost analysis**: Saved-over regions show different quantization than original
- **Clone detection**: Copied regions share identical noise patterns

### Reverse Image Search — Advanced Techniques

**Programmatic (default):** `reverse_image_search` (MCP tool, backed by Google Cloud Vision
Web Detection). Accepts a local image path (≤7 MB) or a public HTTPS URL. Returns pages
containing the image, exact/partial/visually-similar matches, a best-guess label, and
detected web entities — all in one call, without a browser. This is the first move whenever
you have an image to search on: it covers the Google leg of the search instantly and feeds
straight out of `extract_frames`.

**Manual engines (complementary):** Each indexes differently. Once `reverse_image_search`
has given you Google/Vision coverage, hit the others for the gaps — Yandex in particular
finds things Google Vision won't:

| Tool | Strength |
|------|----------|
| **TinEye** | 72B images indexed. Shows all online locations, modified versions. Sort by oldest to find original |
| **Yandex Images** | Best facial recognition. Excellent for international content and finding source |
| **Google Lens** | Text extraction, translation, good for objects and products |
| **Bing Visual Search** | Strong for shopping and product identification |

**Advanced techniques**:

- **Crop-and-search**: Upload only the relevant portion of an image for partial matching
- **Color filtering**: Filter results by dominant color to narrow matches
- **Sort by date**: TinEye can sort by oldest occurrence — helps find the original source
- **Multiple engines**: Each indexes differently. Always try at least `reverse_image_search` (programmatic, Google Vision) + Yandex (manual) + TinEye (manual)
- **Visual mockups**: When you remember what something looked like but can't find it (album cover, video thumbnail, title card, logo), create a rough visual approximation and run it through reverse image search. Search engines match on composition, color, and layout even when the mockup is imprecise. Yandex is particularly good at finding "visually similar" images from rough inputs. Refine the mockup iteratively as results narrow the search.

---

## Identifying Video Source & Era

### VHS Identification Checklist

- [ ] Tracking lines (horizontal static bars)
- [ ] Color bleed (horizontal color smearing)
- [ ] Low horizontal resolution (~240 lines)
- [ ] Tape noise floor visible in dark areas
- [ ] Head switching noise at bottom of frame
- [ ] Possible "snow" or dropout lines
- [ ] Interlaced (combing on motion)

### Broadcast TV Identification

- **Station bugs/DOGs** (Digital On-Screen Graphics): Watermark-like logos identifying the channel. Their design dates the content — station graphics packages change every few years
- **Scan line standards**: NTSC (525 lines) vs PAL (625 lines) identifies region
- **RF interference patterns**: Herringbone patterns (electrical arcing), rolling horizontal bars (power-line related), multipath ghosting (signal reflection)
- **Commercial break patterns**: Break timing and frequency have broadcast fingerprint value

### Film Source Identification

- **Film grain**: Organic, random texture. Grain size indicates film stock gauge (35mm = finer grain than 16mm or 8mm)
- **3:2 pulldown**: Telecine pattern (2-3-2-3 field cadence) proves film origin converted to NTSC. Consistent cadence = original telecine; broken cadence = edited after telecine
- **Frame cadence**: True 24fps indicates film source. 23.976fps = film adapted for NTSC systems
- **Gate weave**: Subtle horizontal frame movement from physical film in projector/telecine gate
- **Splice marks**: Physical cuts in film visible as flash frames or vertical line artifacts

### Dating CGI & Graphics

| Era | CGI Characteristics |
|-----|-------------------|
| **Pre-1980** | Wireframe only, simple vector graphics |
| **1982–1990** | Early solid rendering. Flat shading, simple textures. (Tron, Last Starfighter) |
| **1991–1995** | First photorealistic attempts. Smooth surfaces but limited. (T2, Jurassic Park) |
| **1996–2000** | Consumer 3D (PS1/N64 era). Low polygon counts, affine texture mapping |
| **2001–2005** | Film CGI becomes seamless. Game graphics leap (PS2/Xbox era) |
| **2006–2010** | HD-era graphics. Shader-heavy rendering. Uncanny valley for humans |
| **2011–2015** | Physics-based rendering becomes standard. Near-photorealism in film |
| **2016+** | Ray tracing, neural rendering, AI-assisted. Extremely difficult to date precisely |

### On-Screen Clues for Dating

- **TV station bugs**: Match the logo design to the station's branding history
- **Phone numbers**: Format changes (exchange names → all-digit → area codes) date content
- **Prices and currency**: Inflation and currency changes narrow the era
- **Cars, fashion, technology**: Background details date footage even when the content doesn't
- **Graphics typography**: Font choices and motion graphics styles are era-specific
- **News ticker/chyron style**: Lower-third graphics design changed significantly over decades

---

## Video Restoration & Enhancement

### Deinterlacing

Converting interlaced video to progressive. Method matters:

| Method | How It Works | When to Use |
|--------|-------------|-------------|
| **Bob** | Interpolates missing lines, doubles frame rate | Motion-heavy content. Eliminates combing but softens |
| **Weave** | Combines two fields into one frame | Static/slow content. Sharp but combing on motion |
| **Yadif** (FFmpeg) | Motion-adaptive. Switches between bob/weave per-pixel | General purpose. Good default choice |
| **QTGMC** (AviSynth/VapourSynth) | Advanced temporal+spatial deinterlacing | Best quality for archival. Slow but excellent |
| **AI-based** (Topaz, etc.) | Neural network predicts missing data | Best quality on complex scenes. Very slow |

### AI Upscaling

| Tool | Capabilities | Limitations |
|------|-------------|-------------|
| **Topaz Video AI** | Upscale to 4K/8K, frame rate to 120fps, denoise, restore detail | Expensive, very slow, demanding hardware. Can over-smooth faces |
| **Real-ESRGAN** | Open-source. Multiple models for different content types | Manual model selection. Honest about limitations |
| **DaVinci Resolve** (Super Scale) | Built into free editor. Good upscaling with denoising | Less specialized than dedicated tools |

**Critical limitation**: No algorithm can infer detail beyond what the source contains.
Extremely compressed or tiny source material has fundamental reconstruction limits. Upscaling
adds plausible detail, not real detail.

### Color Correction for Degraded Footage

- Restore faded colors (common in old film and VHS)
- Correct color shifts from tape aging (VHS often shifts toward blue/magenta)
- White balance correction using known neutral objects in frame
- Tools: DaVinci Resolve (free, industry-standard color grading), AVCLabs Video Enhancer AI

### When NOT to Restore

Same philosophy as audio: **always preserve the unmodified original first**. Restoration
should create a new version, not replace the original. Some artifacts are historically
valuable — VHS tracking noise, broadcast bugs, film grain all carry provenance information.
Over-processing (especially AI smoothing) can destroy the character that makes archival
footage valuable.

---

## Identifying Content from Fragments

### Frame-by-Frame Analysis

- Step through frame by frame looking for identifying details (text, logos, faces, locations)
- Export key frames as images for reverse image search
- Look for flash frames at edit points (can reveal source material)
- Check frame edges — letterboxing, pillarboxing, and safe-area marks reveal format history

### Using On-Screen Elements

- **Station bugs/watermarks**: Identify the broadcaster and narrow the date by branding era
- **Lower thirds / chyrons**: News graphics style dates content precisely
- **Commercial break timing**: Different broadcasters and eras have different patterns
- **Closed caption style**: Font and positioning of captions changed over time
- **Copyright notices**: Year in copyright line directly dates content
- **Forensic watermarks**: Some content has invisible watermarks identifying the distribution source — extractable with specialized tools

---

## Finding Embedded Videos via Production Company Archives

Production companies, animation studios, and post-production houses often embedded preview or demo clips on their own websites — clips that were never posted to public platforms and are not findable via YouTube or Internet Archive search. When the company's website went offline, these embeds were preserved in the Wayback Machine, including the underlying platform links (often Vimeo or early YouTube).

**Technique:**

1. Identify the production company, animation studio, or post-production house that made the content.
2. Search the Wayback Machine for the company's website: `web.archive.org/web/*/[company-domain]`
3. Navigate to their "portfolio," "work," "projects," or "demos" pages in archived snapshots.
4. Look for embedded video players. Wayback Machine often preserves the embed URL even when the player itself no longer renders — look for Vimeo or YouTube player URLs in the page source or visible in the embed frame.
5. Try accessing the embedded URL directly. Private Vimeo videos sometimes remain accessible if you have the direct player link (e.g., `player.vimeo.com/video/[id]`) even when they are not listed publicly.

**Why this works:** Studios would host private or unlisted clips for client review or showreel purposes. These were never intended for public discovery via search, so they don't appear in conventional searches. The Wayback Machine captures the embed context that reveals the hosting platform link.

**Example:** The 2003 Higglytown Heroes mini-show pilot was found by checking the archived website of production company Halo Pictures, which had embedded a Vimeo player with the content on their portfolio page.
