"""The command `lmt`: the group that holds each command of the toolkit."""

import click

from lost_media_toolkit.client import terminal
from lost_media_toolkit.commands import (
    captions,
    commoncrawl,
    cost,
    doctor,
    gemini,
    investigation,
    media,
    search,
    torrent,
    wayback,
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
    wayback.wayback,
    commoncrawl.commoncrawl,
    gemini.ask,
    gemini.transcribe,
    media.frame,
    captions.captions,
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
