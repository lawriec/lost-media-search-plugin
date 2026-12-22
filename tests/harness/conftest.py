"""The fixtures of the harness tests."""

import pytest

from tests.harness.fake_sites import FakeSites


@pytest.fixture
def sites(monkeypatch: pytest.MonkeyPatch) -> FakeSites:
    """Give sites with no answers, in place of the network and the clock."""
    fake = FakeSites()
    fake.install(monkeypatch)
    return fake
