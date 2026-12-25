"""The examples at the end of each help: one table for all commands.

`commands/output.py` puts them into the help. Each line is one full command line.
"""

_CLOWN = '"The Day the Clown Cried"'
_BABY = '"Cry Baby Lane (found Nickelodeon TV horror film; 2000)"'
_ANIME = '"Magical Suite Prism Nana (partially found anime OVA series; 2015-2016)"'
_DUCK = "https://archive.org/download/DuckandC1951/DuckandC1951.mp4"
_SINTEL = '"magnet:?xt=urn:btih:08ada5a7a6183aae1e09d831df6748d566095a10&dn=Sintel"'

# The key is the full name of a command, such as "torrent get".
EXAMPLES: dict[str, tuple[str, ...]] = {
    "search": (
        """lmt search '"Pinwheel" Nickelodeon' --to 2011""",
        "lmt search 'clockman' --site reddit.com/r/lostmedia",
        """lmt search '"Nickelodeon" schedule' --filetype pdf --from 2005 --to 2010""",
    ),
    "archive list": (
        "lmt archive list lostmediawiki.com/Cry_Baby_Lane --match prefix --in wayback",
        "lmt archive list www.gnu.org/graphics/ --match prefix --ext jpg --to 2004",
        "lmt archive list www.gnu.org --in commoncrawl --from 2012 --to 2016",
    ),
    "archive summary": (
        "lmt archive summary geocities.com/Area51/ --in commoncrawl",
        "lmt archive summary www.gnu.org/graphics/ --from 2000 --to 2004",
    ),
    "archive changes": (
        "lmt archive changes www.gnu.org/graphics/meditate.html --to 2004",
        "lmt archive changes lostmediawiki.com/Home --from 2020 --limit 5",
    ),
    "archive get": (
        "lmt archive get www.gnu.org/graphics/meditate.html --at 2004 --text",
        "lmt archive get example.com --at 2005-06-01T23:33:18Z --out example.html",
    ),
    "archive crawls": (
        "lmt archive crawls",
        "lmt archive crawls --json",
    ),
    "wiki search": (
        "lmt wiki search lostmediawiki.com 'Pinwheel' --titles",
        "lmt wiki search lostmediawiki.com 'Cry Baby Lane' --prefix",
        """lmt wiki search en.wikipedia.org '"unfinished film" "Jerry Lewis"'""",
    ),
    "wiki page": (
        f"lmt wiki page en.wikipedia.org {_CLOWN} --plain",
        f"lmt wiki page lostmediawiki.com {_BABY}",
        (
            "grep -h pilot files/*-existence-unconfirmed.txt | sed 's/ | .*//' "
            "| lmt wiki page lostmediawiki.com --titles-file -"
        ),
    ),
    "wiki comments": (
        f"lmt wiki comments lostmediawiki.com {_ANIME}",
        f"lmt wiki comments lostmediawiki.com {_BABY} --out comments.txt",
    ),
    "wiki history": (
        f"lmt wiki history en.wikipedia.org {_CLOWN} --from 2005 --to 2006-06",
        f"lmt wiki history lostmediawiki.com {_BABY} --newest --limit 10",
    ),
    "wiki log": (
        'lmt wiki log en.wikipedia.org "Heat Melts Cube"',
        'lmt wiki log en.wikipedia.org "Heat Melts Cube" --type delete --from 2024',
    ),
    "wiki category": (
        'lmt wiki category lostmediawiki.com "Existence unconfirmed"',
        'lmt wiki category lostmediawiki.com "Found media" --text --limit 100',
    ),
    "wiki item": (
        'lmt wiki item "Spirited Away"',
        'lmt wiki item "千と千尋の神隠し" --wiki ja.wikipedia.org',
    ),
    "forum list": (
        "lmt forum list",
        (
            "lmt forum list https://forums.lostmediawiki.com/board/2/lost-media "
            "--match cartoon"
        ),
        "lmt forum list lostmediaarchive.fandom.com/f --from 2024 --pages 3",
    ),
    "forum thread": (
        "lmt forum thread https://forums.lostmediawiki.com/thread/9440",
        "lmt forum thread https://lostmediaarchive.fandom.com/f/p/4400000000000090693",
        "lmt forum thread https://www.reddit.com/r/lostmedia/comments/1bq1m72/",
    ),
    "forum search": (
        "lmt forum search 'Kids in the Hall sketch'",
        """lmt forum search '"Pinwheel" Nickelodeon' --site forum,fandom""",
        "lmt forum search 'clockman' --site reddit.com/r/tipofmytongue --to 2015",
    ),
    "browser": (
        "lmt browser https://lostmediawiki.com/Home",
        "lmt browser https://www.discogs.com/release/249504 --screenshot",
        "lmt browser https://www.nicovideo.jp/search/cm --wait 15 --out search.txt",
    ),
    "text": (
        "lmt text page.html",
        "lmt text page-1.html page-2.html --out texts",
        "lmt text page.html --charset shift_jis",
    ),
    "ask": (
        'lmt ask DuckandC1951.mp4 "Which names are on the screen?" --dry-run',
        (
            'lmt ask DuckandC1951.mp4 "What does the title card say, word for word?" '
            "--start 0:44 --end 0:52 --high-detail"
        ),
        (
            'lmt ask "Who speaks, and when?" --source DuckandC1951.mp4@0:10-1:05 '
            "--source tape.mp4"
        ),
    ),
    "transcribe": (
        "lmt transcribe DuckandC1951.mp4 --dry-run",
        "lmt transcribe DuckandC1951.mp4 --start 1:00 --end 5:00 --out speech.txt",
    ),
    "frame": (
        "lmt frame DuckandC1951.mp4 --at 0:48,1:01",
        f"lmt frame {_DUCK} --at 0:48",
        "lmt frame DuckandC1951.mp4 --every 2 --start 0:40 --end 1:10 --format jpg",
    ),
    "sheet": (
        "lmt sheet DuckandC1951",
        "lmt sheet DuckandC1951 AboutBan1935 --columns 5",
    ),
    "captions": (
        "lmt captions nasa.en.vtt",
        "lmt captions nasa.en-orig.json3 --out nasa.txt",
    ),
    "find-clip": (
        "lmt find-clip clip.wav DuckandC1951.mp4",
        "lmt find-clip clip.wav tape-1.mp4 tape-2.mp4 --speeds 0.95-1.05 --limit 5",
    ),
    "compare": (
        "lmt compare upload.mp4 tape.mkv",
        "lmt compare upload-1.mp4 upload-2.webm tape.mkv --out compare.json",
    ),
    "game-names": (
        "lmt game-names game.swf",
        "lmt game-names intro.dcr Game.class --json",
    ),
    "torrent search": (
        "lmt torrent search 'sintel'",
        "lmt torrent search 'big buck bunny' --index bitsearch,filemood --pages 3",
    ),
    "torrent info": (
        f"lmt torrent info {_SINTEL}",
        "lmt torrent info sintel.torrent --timeout 3:00",
    ),
    "torrent get": (
        f"lmt torrent get {_SINTEL} --files 1 --out files/sintel",
        "lmt torrent get sintel.torrent --files 1,8 --out files/sintel --max-size 2GB",
    ),
    "cost limit": (
        "lmt cost limit 2",
        "lmt cost limit 0.50 --investigation pinwheel",
    ),
    "cost total": (
        "lmt cost total",
        "lmt cost total --investigation pinwheel",
    ),
    "init": (
        'lmt init "Pinwheel"',
        'lmt init "Cry Baby Lane" --in ..',
    ),
    "log": (
        "lmt log",
        "lmt log --errors --empty --from 2026-12-01",
        "lmt log --out search-log.md",
    ),
    "log add": (
        """lmt log add 'YouTube' '"Pinwheel" 1980' --result '20 results, no episode'""",
        (
            "lmt log add 'Google Lens' 'files/frame-12.png' --result 'no match' "
            "--file files/frame-12.png"
        ),
    ),
    "check-stop": (
        "lmt check-stop",
        "lmt check-stop --investigation pinwheel",
    ),
    "doctor": (
        "lmt doctor",
        "lmt doctor --local",
        "lmt doctor --only lmw-forum,youtube-captions",
    ),
}


def help_of(name: str) -> str | None:
    """Give the last part of the help of a command by its full name."""
    if name not in EXAMPLES:
        return None
    lines = "\n".join(f"  {line}" for line in EXAMPLES[name])
    # Click keeps the lines of a paragraph that starts with this character.
    return f"Examples:\n\n\b\n{lines}"
