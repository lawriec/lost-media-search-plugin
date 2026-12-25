"""Which commands write a line into the search log: one table for all commands.

A command writes a line when it sends a request to a service for the investigation.
`commands/output.py` writes the line, and it adds the option --investigation.
"""

from collections.abc import Callable, Mapping

from lost_media_toolkit.client import video

# With this value, `lmt forum list` gives the main boards and sends no request.
MAIN_BOARDS = "forums.lostmediawiki.com"

type Rule = Callable[[Mapping[str, object]], bool]


def _always(_options: Mapping[str, object]) -> bool:
    return True


def _not_a_dry_run(options: Mapping[str, object]) -> bool:
    return not options["dry_run"]


def _with_an_address(options: Mapping[str, object]) -> bool:
    return video.is_url(str(options["source"]))


def _with_a_board(options: Mapping[str, object]) -> bool:
    address = str(options["url"]).partition("://")[2] or str(options["url"])
    return address.strip("/").lower() != MAIN_BOARDS


# The key is the full name of a command, such as "torrent get", or the name of a group.
# The rule of a group is for each of its commands that has no entry of its own.
# None is the rule of a command that sends no request for the investigation.
RULES: dict[str, Rule | None] = {
    "search": _always,
    "archive": _always,
    "wiki": _always,
    "forum": _always,
    "forum list": _with_a_board,
    "browser": _always,
    "ask": _not_a_dry_run,
    "transcribe": _not_a_dry_run,
    "frame": _with_an_address,
    "sheet": _always,
    "text": None,
    "captions": None,
    "find-clip": None,
    "compare": None,
    "game-names": None,
    "torrent": _always,
    "cost": None,
    "init": None,
    "log": None,
    "check-stop": None,
    "doctor": None,
}


def rule_of(name: str) -> Rule | None:
    """Give the rule of a command by its full name, or None when it writes no line."""
    return RULES.get(name, RULES.get(name.partition(" ")[0]))
