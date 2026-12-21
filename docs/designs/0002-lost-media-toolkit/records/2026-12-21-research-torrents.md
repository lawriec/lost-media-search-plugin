# 2026-12-21: research on torrents

A research report for PRD 0002, from an agent that the design session started.
The text is word for word, apart from the format and the name of one network.
A path under `/tmp` names a temporary folder that does not exist now.
PRD 0002 holds the decisions that are in force.

TORRENT RESEARCH REPORT (tests run 2026-12-21, Linux x86_64.
All torrents were free content.)

Test torrents: Internet Archive (IA) item `Popeye_forPresident` (public domain, 6 files, 232 MB, web seeds).
Debian 13.8.0 netinst.
For the dead case I used a random 20-byte infohash that matches no real torrent.
I deleted all downloads.
The scripts are in /tmp/claude-1000/s/061605493989/scratchpad/torrent/scripts/ (lt_tool.py, info_torf.py, scrape.py, check.py).
Note: this machine sends traffic through a VPN interface, so some tracker timeouts can come from the network and not from the trackers.

## 1. Tools

| Tool | Install level | Platforms | Maintained | Tested result |
|---|---|---|---|---|
| libtorrent (PyPI 2.1.3 and 2.0.16, 2026-11-23) | 1, wheel | Linux x86_64/aarch64 (glibc and musl), macOS 15+ only (arm64 and x86_64), Windows x64/x86. Python cp39 to cp313 only. No cp314 and no cp315 wheels. | Yes, arvidn/libtorrent, commits daily | `uv run --python 3.13 --with libtorrent` installs in about 1 s. With Python 3.15 it fails: "no wheels with a matching Python ABI tag". Metadata from a magnet: OK. Selective download: stalled at the edge piece (see 3). |
| aria2c through PyPI `aria2` (0.0.1b0, Dec 2023) | 2 | Linux and Windows wheels only. No macOS wheel, so macOS needs brew (level 5). | Wheel: 1 beta release, no update since 2023. Upstream aria2 1.37.0 is from Nov 2023 (repo active in 2026). | `uv run --with aria2 aria2c`: OK. Selective download from IA completed and the md5 is correct. Magnet metadata failed (see 2). |
| torf 4.3.1 | 1, pure Python | all | Yes (Jan 2026) | Parses .torrent files in 3 ms: names, sizes, pieces, trackers, web seeds, private flag, magnet. |
| torrentool 1.3.0 | 1, pure Python | all, Python 3.10+ | Yes (Nov 2026) | Parses .torrent files with the same data. |
| qbittorrent-api, transmission-rpc | 1, but they need a running client daemon | n/a | Yes | Not suitable. Not tested. |
| torrentp 0.2.7 | 1 | wraps libtorrent | Small project | Not tested. Adds no value over libtorrent. |

Windows: the libtorrent 2.1.3 win_amd64 module links OpenSSL statically (it imports no libssl DLL).
It does import MSVCP140.dll and VCRUNTIME140.dll.
I did not test whether uv's Python supplies MSVCP140.

## 2. Metadata without the content

- From a .torrent file, in pure Python with torf: instant and complete.
  IA torrents list web seeds (`https://archive.org/download/` and two direct `iaXXXX` hosts).
  Both direct hosts are now stale: the connection fails.
- From a magnet, with libtorrent and DHT only (bare btih), Debian: the metadata arrived in 1.5 s (2 runs).
  With the `upload_mode` torrent flag, no content downloads.
  Without that flag, the session downloaded 68 MB within about 9 s.
  So the tool must set `upload_mode`.
- The setting `unchoke_slots_limit=0` (no upload) made the metadata time 14 to 50 s.
- aria2c magnet, `--bt-metadata-only`: no metadata in 90 s, even with `--dht-entry-point`.
  Its dht.dat stayed empty.
  It also writes `~/.cache/aria2/dht.dat`.
- A dead magnet does not give an error.
  It only times out: no metadata after 120 s.
  DHT still reported 3 "peers" for the random hash.
  These are DHT crawlers and spies, so a peer count is not proof that a torrent is alive.
  Only received metadata is proof.

## 3. Selective download (IA, file 2, `.ogv`, 26 MB)

- aria2c: `aria2c --select-file=3 --seed-time=0 --file-allocation=none --dir=DEST x.torrent` completed in 87 s (about 1.5 MiB/s) and the md5 matches IA.
  Problem: with the default file allocation, aria2 allocated the full 171 MB of the neighbour `.mpeg` file on disk.
  It also writes a partial neighbour `.mp4` and a `.aria2` control file.
  Use `--file-allocation=none`.
- libtorrent with `file_priorities=[0,0,4,0,0,0]` stalled at 96 to 98% three times (2.1.3 and 2.0.16, 280 s, 150 s and 240 s).
  The missing pieces are 341 and 391, the two pieces that cross into the neighbour files.
  I fetched piece 391 directly over HTTP Range and its SHA-1 matches the torrent, so IA serves correct data.
  The probable cause is that libtorrent mishandles the archive.org 302 redirect on web seeds for multi-file torrents.
  A lower priority on the neighbour file did not help.
- Conclusion: for IA, use plain HTTP (`https://archive.org/download/<id>/<file>`).
  The torrent gives nothing more.
- A normal torrent has no web seeds and needs live peers.
  Its speed depends on the number of seeds and on tit-for-tat.
  Edge pieces download through BitTorrent with no redirect problem, but their bytes go into neighbour files, or into libtorrent's `.parts` file.

## 4. Health

- Tracker scrape (BEP 48, HTTP) in pure Python returned in 0.35 s for IA.
  It reported complete=0 and incomplete=1 to 2, so IA torrents look "dead" by scrape but are fully available through web seeds.
- The Debian HTTP tracker timed out from here, but DHT found more than 400 peers.
  Scrape is advisory only.
  UDP trackers need BEP 15 code, or libtorrent's `scrape_tracker()`.
- Suggested limits: 60 to 120 s for metadata.
  A download that stays at 0 B/s for 5 to 10 min reports "no peers now, try again later" and stops.
- For the one-week rule: keep a resumable folder per torrent with a state file. libtorrent `save_resume_data` worked: the tool resumed at 96% on the next run.
  The aria2 `.aria2` file does the same.
  Store the date of the first attempt and the date of each later attempt in the investigation notes.
  The agent calls the torrent dead only after attempts over 7 days.

## 5. Upload behaviour (facts)

- libtorrent:
  - `upload_rate_limit` (0 means unlimited) caps the upload rate.
  - `unchoke_slots_limit=0` stops all payload upload, but it made metadata slower.
  - Removing the torrent when it finishes means no seeding.
- aria2:
  - `--seed-time=0` stops after completion.
    The default is to seed until the ratio is 1.0.
  - `--max-overall-upload-limit` caps the upload rate, and 0 means unlimited.
- With no upload, peers unchoke you less (tit-for-tat), so downloads from peers are slower.
  Web seeds are not affected.
- Community norm: seed to a ratio of 1.0.
  Leeching only (no seeding) is seen as poor practice, and for rare torrents the downloader is often the only new source.
- In all my tests the upload was 0 bytes, because there were no other leechers.
- While a client downloads, other peers can see the IP address of the computer.

## 6. Safety for the agent

- A torrent can hold `.exe`, `.scr`, `.bat`, `.lnk`, `.js` files, archives, and double extensions such as `x.mp4.exe`.
- Always list the path, size and extension before any download, and flag executables and archives.
- Never run or open a downloaded file.
  Never extract archives automatically.
- Keep each download in its own new folder.
  Read files only with media probes such as ffprobe.
- Reject paths with `..` or absolute paths. libtorrent sanitizes paths.
  Also cap the total size.

## 7. Recommendation: a small command in the plugin CLI, built on libtorrent and torf

    torrent info <file|magnet> [--timeout 90] [--json]   # files with index, size, type flag; trackers; web seeds; scrape; metadata yes/no
    torrent get <file|magnet> --files 1,3 --dest DIR [--timeout-idle 600] [--no-seed]   # resumable, state file in DIR

IA items: the skill tells the agent to use HTTP directly, not the torrent.

Edge cases that an agent would trip on if it wrote the code each time:

- The `upload_mode` flag is needed, or the info step downloads content.
- `unchoke_slots_limit` slows the metadata fetch.
- No DHT bootstrap nodes means no magnet metadata.
- Python 3.14+ has no libtorrent wheel, so pin `--python 3.13`.
- A dead magnet times out silently, and spy peers on the DHT give false life.
- IA scrape counts are misleading, and IA direct web seeds are stale.
- The libtorrent edge-piece stall on redirected web seeds.
- aria2 preallocates neighbour files (`--file-allocation=none` is needed), aria2 seeds by default, and aria2 has no macOS wheel.
- File indexes start at 0 in libtorrent and at 1 in aria2.
- Pad files.
- Resume data must be saved before the process exits.
- Port collisions between runs.

## Not tested, and confidence

Not tested: macOS and Windows installs (I read wheel tags and contents only), UDP scrape, a peer-only download of a normal torrent (other than the metadata fetch), and real seeding and upload limits with live leechers.
The exact libtorrent root cause is my inference.

Confidence: high for install facts, metadata and parsing.
Medium-high for the selective download findings.
Medium for the timing values, because of the VPN.
