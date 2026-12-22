"""The command `lmt doctor` with its real services, from an empty state folder."""

import json
from collections.abc import Iterator

import pytest
from click.testing import CliRunner
from lost_media_toolkit.commands.cli import main
from lost_media_toolkit.services import searxng_server

from tests.toolkit.commands.test_doctor import CHECKS, LOCAL_CHECKS

pytestmark = pytest.mark.live


@pytest.fixture(autouse=True)
def stop_each_process() -> Iterator[None]:
    """Leave no process of SearXNG after the test."""
    yield
    searxng_server.stop()


def test_no_check_of_a_service_blames_the_set_up() -> None:
    """A service can refuse or be down, and each such answer has its own state.

    The state `fail` of a service shows words of yt-dlp that the check does not know.
    """
    result = CliRunner().invoke(main, ["doctor", "--json"])

    checks = json.loads(result.stdout)["result"]["checks"]
    assert [check["name"] for check in checks] == CHECKS
    services = [check for check in checks if check["name"] not in LOCAL_CHECKS]
    # With no key, the check of the model has the state `skip`.
    assert [check for check in services if check["state"] == "fail"] == []
