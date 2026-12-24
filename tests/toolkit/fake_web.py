"""A fake web for the tests of the archive commands: no network and no real wait."""

import functools
import json
from collections.abc import Callable
from pathlib import Path
from typing import Self

import httpx
import pytest
from lost_media_toolkit.client import http

type Answer = httpx.Response | Exception


class FakeWeb:
    """Routes each request to the answers of its host and path, and records it.

    A route is `host/path`, and the longest route that starts the request wins.
    Each answer goes out one time, in order. A server answers each request to its
    host that has no route.
    """

    def __init__(self) -> None:
        """Start with no routes and no requests."""
        self.routes: dict[str, list[Answer]] = {}
        self.servers: dict[str, Callable[[httpx.Request], httpx.Response]] = {}
        self.requests: list[httpx.Request] = []
        self.waits: list[float] = []
        self.paced: list[tuple[str, float]] = []

    @classmethod
    def install(cls, monkeypatch: pytest.MonkeyPatch, state: Path) -> Self:
        """Make each `http.Client` of the toolkit use a new fake web."""
        web = cls()
        monkeypatch.setenv("LMT_HOME", str(state))
        monkeypatch.setattr(
            http,
            "Client",
            functools.partial(
                http.Client,
                transport=httpx.MockTransport(web.handle),
                sleep=web.waits.append,
                jitter=lambda low, _high: low,
                pace=lambda host, interval: web.paced.append((host, interval)),
            ),
        )
        return web

    def add(self, route: str, *answers: Answer) -> None:
        """Add answers to a route such as `web.archive.org/cdx/search/cdx`."""
        self.routes.setdefault(route, []).extend(answers)

    def serve(
        self, host: str, server: Callable[[httpx.Request], httpx.Response]
    ) -> None:
        """Answer each request to a host with a function."""
        self.servers[host] = server

    def handle(self, request: httpx.Request) -> httpx.Response:
        """Give the next answer of the longest route that matches the request."""
        self.requests.append(request)
        target = f"{request.url.host}{request.url.raw_path.decode()}"
        routes = [route for route in self.routes if target.startswith(route)]
        if not routes and request.url.host in self.servers:
            return self.servers[request.url.host](request)
        if not routes:
            message = f"no fake answer for {target}"
            raise AssertionError(message)
        queue = self.routes[max(routes, key=len)]
        answer = queue.pop(0)
        if isinstance(answer, Exception):
            raise answer
        return answer

    def to(self, route: str) -> list[httpx.Request]:
        """Give the requests that went to a route, in order."""
        return [
            request
            for request in self.requests
            if f"{request.url.host}{request.url.raw_path.decode()}".startswith(route)
        ]


def json_answer(data: object, status: int = 200) -> httpx.Response:
    """Give a JSON response."""
    return httpx.Response(
        status,
        content=json.dumps(data).encode(),
        headers={"Content-Type": "application/json"},
    )


def html_answer(
    status: int, body: str = "<html>Temporarily Offline</html>"
) -> httpx.Response:
    """Give an HTML response, as the archives give for an error."""
    return httpx.Response(
        status, content=body.encode(), headers={"Content-Type": "text/html"}
    )


def rows_of(envelope: dict[str, object], name: str) -> list[dict[str, object]]:
    """Give a list of rows in the result of an envelope."""
    result = envelope["result"]
    assert isinstance(result, dict)
    rows = result[name]
    assert isinstance(rows, list)
    return rows
