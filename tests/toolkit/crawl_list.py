"""The task `uv run task crawls`: put the newest list of crawls into the toolkit.

`lmt archive` uses this copy when it cannot get the list from the server.
"""

from importlib import resources
from pathlib import Path

import click
from lost_media_toolkit.client import http
from lost_media_toolkit.services import crawls

COPY = Path(str(resources.files("lost_media_toolkit") / "data" / crawls.CACHE_NAME))


def update(client: http.Client, path: Path) -> str:
    """Write the list of the server to a file, and give the ID of its newest crawl."""
    content = http.check_ok(client.get(crawls.COLLINFO_URL)).content
    newest = crawls.parse(content)[-1].id
    path.write_bytes(content)
    return newest


@click.command()
@click.option("--to", "path", type=click.Path(path_type=Path), default=COPY)
def main(path: Path) -> None:
    """Write the list of crawls to the copy in the toolkit."""
    with http.Client() as client:
        click.echo(f"the newest crawl of the copy is {update(client, path)}")


if __name__ == "__main__":
    main()
