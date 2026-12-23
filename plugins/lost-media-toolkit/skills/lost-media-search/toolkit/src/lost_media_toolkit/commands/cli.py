"""The command `lmt`: the group that holds each command of the toolkit."""

import click

from lost_media_toolkit.client import terminal
from lost_media_toolkit.commands import (
    archive,
    browser,
    captions,
    cost,
    doctor,
    find_clip,
    game_names,
    gemini,
    investigation,
    media,
    search,
    torrent,
    wiki,
)
from lost_media_toolkit.models.config import VERSION


@click.group()
@click.version_option(VERSION, prog_name="lmt")
def main() -> None:
    """Find and examine lost media with the Lost Media Toolkit.

    Each command has --json, which gives one JSON object on stdout.
    """


for each in (
    search.search,
    archive.group,
    wiki.group,
    browser.browser,
    gemini.ask,
    gemini.transcribe,
    media.frame,
    captions.captions,
    find_clip.find_clip,
    game_names.game_names,
    torrent.group,
    cost.group,
    investigation.init,
    doctor.doctor,
):
    main.add_command(each)


def start() -> None:
    """Start `lmt` from the command line of the system."""
    terminal.use_utf_8()
    # On Windows, click changes `*` and `$NAME` in each argument, also in quotes.
    main(prog_name="lmt", windows_expand_args=False)
