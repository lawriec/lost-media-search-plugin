# Audio Analysis & Identification Techniques

Niche technical techniques for identifying, dating, verifying, and recovering lost audio and
music. Load this reference when you have audio files or fragments to analyze, need to identify
unknown audio, or are trying to determine the origin/era of a recording.

---

## Audio Fingerprinting & Identification

When you have an actual audio file (even a degraded one), try automated identification first.

### Services

| Service | How It Works | Best For | Limitations |
|---------|-------------|----------|-------------|
| **AcoustID/Chromaprint** | Analyzes pitch class strength across 12 chromatic tones, 8x/second for first 2 min. Open-source. | File-based identification. Robust against compression/noise. Linked to MusicBrainz. | Needs actual audio file. Weak on very short clips |
| **Shazam** | Extracts peak energy points from spectrogram, pairs into hashes. ~10 sec sample. | Identifying music playing in the background. Huge database. | Doesn't work with humming. Needs recognizable playback |
| **SoundHound** | Melody-focused acoustic analysis. Designed for humming/singing. | When you can hum it but don't have a recording | Less accurate on ambient/instrumental music |
| **Midomi** | Dedicated melody search from hummed/sung input | Partial melodies, whistling | Works best with complete melody lines |

### Using Fingerprinting on Degraded Audio

Audio fingerprints are designed to survive compression, noise, and minor pitch shifts. Even
degraded recordings can match if distinctive melodic features remain. Tips:

- Try AcoustID first — it handles low-pass filtered and compressed audio well
- If the file is very noisy, try gentle noise reduction first, then fingerprint
- For fragments, ensure you have the most melodically distinctive section
- Tools: `fpcalc` (Chromaprint calculator), `pyacoustid` (Python bindings)

---

## Spectral Analysis

Spectrograms display time (x-axis), frequency (y-axis), and amplitude (brightness). They
reveal things you can't hear or see in a waveform.

### What to Look For

| Feature in Spectrogram | What It Means |
|----------------------|---------------|
| Vertical bright lines (clicks/pops) | Vinyl source or digital error |
| Horizontal broadband noise at high frequencies | Tape hiss — cassette or reel-to-reel source |
| Persistent horizontal lines at 50 or 60 Hz | Power line hum — broadcast source or old AC equipment. 50 Hz = European, 60 Hz = North American |
| Gradual frequency drift over time | Wow/flutter — analog tape with speed instability |
| Sharp frequency cutoff at ~15 kHz | Older equipment or AM radio source (modern digital goes to 20+ kHz) |
| Sharp cutoff at ~16 kHz with shelf | MP3 compression at 128 kbps or lower |
| Uniform quantization patterns | Digital compression artifacts — identifies codec era |
| Distinct repeated noise floor pattern | Cassette dropout — degraded tape |

### How Recording Media Leave Signatures

- **Vinyl**: Clicks/pops (vertical impulses), surface noise, frequency warmth from RIAA EQ curve
- **Cassette tape**: High-frequency hiss, potential wow/flutter, Dolby NR artifacts if present
- **Reel-to-reel tape**: Cleaner than cassette but may show tape saturation at high levels
- **CD/digital**: Clean noise floor, potential dithering noise at very low levels
- **Broadcast (AM)**: Narrow bandwidth (~5 kHz), potential heterodyne interference
- **Broadcast (FM)**: Wider bandwidth (~15 kHz), potential stereo pilot tone at 19 kHz
- **MP3**: Predictable frequency shelving based on bitrate, quantization noise in quiet passages

### Tools

| Tool | Type | Best For |
|------|------|----------|
| **Sonic Visualiser** | Free, GPL | Most powerful for musicology. 30+ Vamp plugins for automatic melody extraction, beat tracking, chord analysis, spectral flux |
| **Audacity** | Free, open-source | Most accessible. Built-in spectral view, playback manipulation, basic analysis |
| **Spek** | Free, lightweight | Quick spectrogram inspection. Ultra-fast, shows codec info. Good for quick format verification |
| **iZotope RX** | Paid, professional | Industry standard. Spectral editing, surgical repair, AI-powered analysis |

---

## Audio Metadata Forensics

### What Survives in Each Format

| Format | Metadata | Technical Info | Forensic Value |
|--------|----------|---------------|----------------|
| **MP3** | ID3v1 (basic: title/artist/year/genre at end of file) or ID3v2 (extensible, at start). | Bitrate, sample rate, encoding mode, MDCT coefficients | Bitrate and encoder can date the file. ID3v2 suggests post-~2000 |
| **FLAC** | Vorbis comments (rich). MD5 checksum for integrity verification | Sample rate, bit depth, channels | Lossless — bit-perfect. MD5 proves integrity across transfers |
| **WAV** | Minimal (sometimes LIST INFO chunks) | Sample rate, bit depth in RIFF header | Technical header reveals creation tool |
| **OGG Vorbis** | Vorbis comments | Codec-specific parameters | Less common — often indicates Linux/open-source origin |
| **AAC/M4A** | iTunes-style metadata | Bitrate, sample rate, codec profile | Often indicates Apple/iTunes origin |

### Tools for Extraction

- **ffprobe** (FFmpeg): `ffprobe -show_streams -show_format audio.mp3` — fastest for quick technical inspection
- **MediaInfo**: Comprehensive container analysis, user-friendly output, CLI and GUI
- **ExifTool**: Reads/writes metadata across ~180 formats. Advanced filtering and batch operations

### Dating a Recording from Technical Clues

| Clue | Likely Era |
|------|-----------|
| Sample rate 11.025 kHz or lower | Early digital or speech-focused compression |
| Sample rate 22.05 kHz | Early multimedia era (1990s) |
| 16-bit / 44.1 kHz | CD-era standard (1982–present) |
| MP3 at 128 kbps | Late 1990s–early 2000s (bandwidth-limited era) |
| MP3 at 192–256 kbps | Mid-2000s |
| MP3 at 320 kbps or FLAC | Late 2000s onward (storage became cheap) |
| 48 kHz sample rate | Professional/broadcast origin or post-2010 consumer |
| 96 kHz+ sample rate | High-res audio, post-2010 |
| ID3v1 only (no v2) | Likely encoded in late 1990s |
| ID3v2 with rich tags | Post-2000 encoding |

### Detecting Re-encoding / Transcoding

Double compression is detectable: the first compression leaves statistical signatures in
quantized MDCT coefficients that survive re-compression. A file claiming to be 320 kbps but
actually re-encoded from 128 kbps will show telltale coefficient patterns and a spectral
cutoff inconsistent with its claimed bitrate. Check the spectrogram — if frequency content
stops at ~16 kHz but the file claims 320 kbps, it was transcoded from a lower quality source.

---

## Music-Specific Identification

### Searching by Lyrics

| Database | URL | Strength |
|----------|-----|----------|
| **Genius** | genius.com | Best for verification. Artist-verified lyrics, user annotations. API available |
| **MusicBrainz** | musicbrainz.org | Open data, comprehensive metadata. Best for classical, non-English, non-mainstream |
| **AZLyrics** | azlyrics.com | Broad coverage including older/non-mainstream. Operating since 2000 |
| **Musixmatch** | musixmatch.com | World's largest licensed database (8M+ tracks). Integrates with Spotify |

**Strategy**: Search distinctive phrases (chorus or unique lines) in quotes. Try partial
lyric + artist name if known. For non-English lyrics, search in the original language.

### Searching by Melody (Humming)

- **Google Hum to Search**: ML converts humming/singing to melody sequence. Works on partial hums, whistling, singing. Free, integrated into Google Search app
- **Midomi**: Dedicated melody search. Supports partial melodies
- **SoundHound**: Mobile app, also does playing-music recognition

**Best results**: Hum the chorus or most distinctive melodic hook. Complete melody lines
work better than fragments. Unique hooks are most identifiable.

### Rhythm Game Beatmaps as Audio Sources

When a song has been deleted from all streaming platforms, a copy may persist inside a rhythm
game beatmap. Users of games like **Osu!**, **StepMania**, and **Beat Saber** create custom
maps by importing the original audio file, which is distributed with the beatmap package.
Search `osu.ppy.sh/beatmapsets` by song title or artist. Beatmap packages (.osz files) are
ZIP archives containing the audio as an MP3 or OGG file alongside the map data.

### BPM and Key Detection

BPM and musical key can narrow a search significantly when combined with other clues.

| Tool | URL | Features |
|------|-----|----------|
| **Tunebat** | tunebat.com | Free. Finds key and BPM. Database searchable by BPM/key |
| **SongBPM** | songbpm.com | BPM database, searchable by range |
| **SONOTELLER.ai** | sonoteller.ai | AI-powered. BPM + genre + mood + instruments + key |

**Genre hints from BPM**: Ballads 60–90, Hip-hop 80–115, Pop 90–130, House/dance 120–130,
Drum & bass 160–180. These are rough ranges but help narrow the field.

---

## Audio Restoration

### When to Restore vs. Preserve

**Restore when**: The audio is rare/unique, noise is removable without destroying tonal content
(electrical hum, vinyl clicks), or you're creating an alternative cleaned version alongside
the original.

**Don't restore when**: It would destroy original historical character, the audio is too degraded
for meaningful recovery, restoration artifacts would be worse than the original noise, or the
original is the only copy (always preserve the unmodified original first).

**Cardinal rule**: Always keep the unmodified original. Restore a copy.

### Techniques

| Technique | What It Does | When to Use |
|-----------|-------------|-------------|
| **De-humming** | Removes 50/60 Hz electrical hum and harmonics | Broadcast recordings, old equipment recordings |
| **De-clicking** | Detects and removes short impulse noise (clicks, pops) | Vinyl transfers, digital errors |
| **Noise reduction** | Reduces broadband noise using a noise profile | Tape hiss, background noise. Requires a clean noise-only section |
| **De-reverb** | Reduces unwanted room reflections | Old broadcast or room recordings |
| **Speed/pitch correction** | Fixes tape speed drift (wow/flutter) | Old tape recordings digitized at wrong speed |
| **Spectral repair** | Surgically removes specific frequencies | Isolated noise events, interference tones |

### Tools

| Tool | Type | Best For |
|------|------|----------|
| **iZotope RX** | Paid (industry standard) | Everything. De-click, noise reduction (gentle/surgical), spectral repair, AI-powered Repair Assistant |
| **Audacity** | Free | Basic noise reduction (needs profile), click removal, speed/pitch adjustment, spectral view |
| **Adobe Audition** | Paid | Professional-grade. Spectral Frequency Display for visual noise editing |
| **Reaper** | Paid (affordable) | DAW with restoration plugins (ReaFIR for noise reduction). Flexible for plugin chains |

### Detecting Speed/Pitch Shift

Old tape recordings are frequently digitized at the wrong speed. Clues:

- Compare to a known reference version if one exists
- Check if pitch seems uniformly shifted (all instruments/voices too high or low)
- Spectral analysis: if frequencies shift uniformly across all bands = speed change (not just pitch)
- Listen for formant shift: vowel character changes with pitch shift but not with time stretch
- A song in the "wrong key" compared to known versions = likely speed-shifted during digitization
- Measure fundamental frequency with pitch detection tools in Sonic Visualiser
