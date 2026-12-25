"""The command `lmt`: the group that holds each command of the toolkit."""

import itertools
import sys
from typing import override

import click

from lost_media_toolkit.client import terminal
from lost_media_toolkit.commands import (
    archive,
    browser,
    captions,
    compare,
    cost,
    doctor,
    find_clip,
    forum,
    game_names,
    gemini,
    investigation,
    log,
    media,
    output,
    search,
    sheet,
    text,
    torrent,
    wiki,
)
from lost_media_toolkit.models.config import VERSION


class InOrder(click.Group):
    """A group whose help gives the commands in the order of their addition."""

    @override
    def list_commands(self, ctx: click.Context) -> list[str]:
        """Give the names in the order of `add_command`, and not of the alphabet."""
        return sorted(super().list_commands(ctx), key=list(self.commands).index)


@click.group(cls=InOrder)
@click.version_option(VERSION, prog_name="lmt")
def main() -> None:
    """Find and examine lost media with the Lost Media Toolkit.

    Each command has --json, which gives one JSON object on stdout.
    """


for each in (
    search.search,
    archive.group,
    wiki.group,
    forum.group,
    browser.browser,
    text.text,
    gemini.ask,
    gemini.transcribe,
    media.frame,
    sheet.sheet,
    captions.captions,
    find_clip.find_clip,
    compare.compare,
    game_names.game_names,
    torrent.group,
    cost.group,
    investigation.init,
    log.group,
    investigation.check_stop,
    doctor.doctor,
):
    main.add_command(each)


def start() -> None:
    """Start `lmt` from the command line of the system.

    With --json, an error that click finds gives the envelope and not the text of
    click, also for a command that does not exist.
    """
    terminal.use_utf_8()
    # After `--`, each word is an argument, also `--json`.
    options = itertools.takewhile(lambda word: word != "--", sys.argv)
    json_output = "--json" in options
    try:
        # On Windows, click changes `*` and `$NAME` in each argument, also in quotes.
        ended = main(
            prog_name="lmt",
            windows_expand_args=False,
            standalone_mode=not json_output,
        )
    except click.ClickException as error:
        raise output.usage_error(error) from error
    except click.Abort:
        terminal.echo("Aborted!", err=True)
        sys.exit(1)
    sys.exit(ended or 0)
