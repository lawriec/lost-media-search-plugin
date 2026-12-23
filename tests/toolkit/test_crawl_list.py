"""The copy of the list of crawls in the toolkit, and the task that writes it."""

from pathlib import Path

import pytest
from click.testing import CliRunner
from lost_media_toolkit.client import http
from lost_media_toolkit.models.errors import ServiceFailedError
from lost_media_toolkit.services import crawls

from tests.toolkit import crawl_list
from tests.toolkit.fake_crawls import COLLINFO, FakeCrawls
from tests.toolkit.fake_web import FakeWeb, json_answer
from tests.toolkit.recorded import answer


@pytest.fixture
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give a fake web with the recorded list of crawls."""
    return FakeCrawls.install(FakeWeb.install(monkeypatch, tmp_path / "state")).web


def test_the_copy_in_the_toolkit_can_be_read() -> None:
    """The package has the file, and its oldest crawl is of 2008."""
    found = crawls.parse(crawl_list.COPY.read_bytes())

    assert found[0].id == "CC-MAIN-2008-2009"


def test_the_task_writes_the_list_of_the_server(web: FakeWeb, tmp_path: Path) -> None:
    """The task names the newest crawl."""
    copy = tmp_path / "collinfo.json"

    result = CliRunner().invoke(crawl_list.main, ["--to", str(copy)])

    recorded = answer("common-crawl/collinfo").content
    assert copy.read_bytes() == recorded
    assert crawls.parse(recorded)[-1].id in result.stdout
    assert len(web.to(COLLINFO)) == 1


def test_a_list_that_cannot_be_read_does_not_replace_the_copy(
    web: FakeWeb, tmp_path: Path
) -> None:
    """The copy must always work.

    The test makes the answer by hand, because the service does not give it.
    """
    web.routes[COLLINFO] = [json_answer([])]
    copy = tmp_path / "collinfo.json"
    copy.write_text("keep", encoding="utf-8")

    with http.Client() as client, pytest.raises(ServiceFailedError):
        crawl_list.update(client, copy)

    assert copy.read_text(encoding="utf-8") == "keep"
