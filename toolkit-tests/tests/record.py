"""The task `uv run task record`: record the answers of the real services.

Each module of `tests/recorders/` gives the requests of one service in `RECORDER`.
The task sends each request through the HTTP client of the toolkit, with its
pacing, and writes each answer to `recordings/<folder>/<name>.json`.

    uv run task record                    each service
    uv run task record -- wayback_machine one service

A request that fails keeps its old file, so run the task again for the rest.
"""

import importlib
import pkgutil
import sys
from collections.abc import Sequence
from datetime import UTC, date, datetime
from pathlib import Path

import click
from lost_media_toolkit.client import http
from lost_media_toolkit.models.errors import ServiceFailedError

from tests import recorders
from tests.recorded import RECORDINGS, Recorder, as_record, write


def record(
    recorder: Recorder,
    client: http.Client,
    *,
    folder: Path = RECORDINGS,
    today: date,
) -> tuple[list[Path], list[str]]:
    """Send each request to the real service, and write each answer to its file.

    A request that fails keeps its old file, and the other requests continue.
    Give the written files, and a line for each request that failed.
    """
    paths = []
    failed = []
    address = recorder.start() if recorder.start is not None else ""
    for request in recorder.requests:
        name = f"{recorder.folder}/{request.name}"
        try:
            response = client.get(
                f"{address}{request.url}",
                params=request.params,
                headers=request.headers,
                follow_redirects=False,
            )
        except ServiceFailedError as error:
            failed.append(f"{name}: {error.message}")
            continue
        path = folder / f"{name}.json"
        write(path, as_record(recorder.service, response, today))
        paths.append(path)
    return paths, failed


def main(names: Sequence[str]) -> None:
    """Record the services in `names`, or each service when there is no name.

    The exit code is 1 when a request failed.
    """
    found = [module.name for module in pkgutil.iter_modules(recorders.__path__)]
    today = datetime.now(UTC).date()
    failed = []
    with http.Client() as client:
        for name in names or found:
            module = importlib.import_module(f"{recorders.__name__}.{name}")
            paths, errors = record(module.RECORDER, client, today=today)
            for path in paths:
                click.echo(path.relative_to(RECORDINGS))
            failed += errors
    for line in failed:
        click.echo(f"failed: {line}", err=True)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
