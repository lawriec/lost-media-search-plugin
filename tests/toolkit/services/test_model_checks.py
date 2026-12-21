"""The checks of the key and of the model for `lmt doctor`."""

from pathlib import Path

import pytest
from lost_media_toolkit.client import terminal
from lost_media_toolkit.models.results import Check
from lost_media_toolkit.services import gemini

from tests.toolkit.fake_web import FakeWeb, json_answer
from tests.toolkit.recorded import answer, json_of

MODELS = "generativelanguage.googleapis.com/v1/models"


@pytest.fixture
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give a fake web, a key and the default model."""
    monkeypatch.setenv("GEMINI_API_KEY", "k-123456789")
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    monkeypatch.delenv("LMT_GEMINI_MODEL", raising=False)
    terminal.clear_warnings()
    return FakeWeb.install(monkeypatch, tmp_path / "state")


def model_check() -> Check:
    """Run the checks of the model service, and give the one of the model."""
    return {check.name: check for check in (run() for run in gemini.doctor_checks())}[
        "Gemini model"
    ]


def test_the_model_check_looks_up_the_default_model(web: FakeWeb) -> None:
    """A lookup uses no generation request, so the check costs nothing."""
    web.add(MODELS, answer("model-service/model"), answer("model-service/models"))

    check = model_check()

    assert (check.state, check.remedy) == ("ok", "")
    assert check.detail == "gemini-helium answers ask and transcribe."
    assert [each.method for each in web.requests] == ["GET", "GET"]
    assert web.requests[0].url.path.endswith("/gemini-helium")


def test_the_model_check_names_a_newer_model(web: FakeWeb) -> None:
    """The default stays, because each new model needs the benchmark first."""
    listed = json_of("model-service/models")
    assert isinstance(listed, dict)
    names = ("gemini-5-helium", "gemini-5-image", "gemini-5-tts", "other-5")
    listed["models"] += [{"name": f"models/{name}"} for name in names]
    web.add(MODELS, answer("model-service/model"), json_answer(listed))

    check = model_check()

    assert check.state == "ok"
    assert "gemini-5-helium" in check.detail
    assert "LMT_GEMINI_MODEL" in check.detail
    assert "gemini-5-image" not in check.detail


def test_the_model_of_the_user_gets_no_word_about_newer_models(
    web: FakeWeb, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The user selected the model, so the check looks up only that one."""
    monkeypatch.setenv("LMT_GEMINI_MODEL", "gemini-3.8-flash")
    web.add(MODELS, answer("model-service/model"))

    check = model_check()

    assert check.detail == "gemini-3.8-flash answers ask and transcribe."
    assert web.requests[0].url.path.endswith("/gemini-3.8-flash")


def test_a_model_that_the_key_cannot_use_fails(
    web: FakeWeb, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The remedy names the variable."""
    monkeypatch.setenv("LMT_GEMINI_MODEL", "gemini-0-missing")
    web.add(MODELS, answer("model-service/model-missing"))

    check = model_check()

    assert check.state == "fail"
    assert "gemini-0-missing" in check.detail
    assert check.remedy == ("Set LMT_GEMINI_MODEL to a model that your key can use.")


def test_a_bad_key_fails_with_the_remedy_for_the_key(web: FakeWeb) -> None:
    """The check of the key sees only that it is set, and this check uses it."""
    web.add(MODELS, answer("model-service/bad-key"))

    check = model_check()

    assert check.state == "fail"
    assert "aistudio.google.com/apikey" in check.remedy


def test_with_no_key_the_model_check_is_skipped(
    web: FakeWeb, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The check of the key already fails, so one cause gives one failure."""
    monkeypatch.delenv("GEMINI_API_KEY")

    check = model_check()

    assert check.state == "skip"
    assert not web.requests
