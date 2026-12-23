"""The checks of the key and of the model for `lmt doctor`."""

from pathlib import Path

import httpx
import pytest
from lost_media_toolkit.client import terminal
from lost_media_toolkit.commands.doctor import run_check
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
    names = ("Gemini model",)
    [found] = [each for each in gemini.doctor_checks() if each.names == names]
    [check] = run_check(found)
    return check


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


@pytest.mark.parametrize(
    ("answers", "state"),
    [
        (
            [
                json_answer(
                    {"error": {"message": "User location is not supported"}}, 400
                )
            ],
            "refused",
        ),
        ([json_answer({"error": {"message": "slow down"}}, 429)], "refused"),
        ([json_answer({"error": {"message": "overloaded"}}, 503)], "down"),
    ],
)
def test_a_model_service_with_no_good_answer_gets_no_second_request(
    web: FakeWeb, answers: list[httpx.Response], state: str
) -> None:
    """The remedy is another way to examine a video.

    The test makes the errors by hand, because the service gives them rarely.
    """
    web.add(MODELS, *answers)

    check = model_check()

    assert check.state == state
    assert "lmt frame" in check.remedy
    assert len(web.requests) == len(answers)


@pytest.mark.parametrize(
    ("status", "told"),
    [
        (401, "Request had invalid authentication credentials."),
        (403, "Generative Language API has not been used in project 1. Enable it."),
    ],
)
def test_a_key_that_the_service_does_not_accept_is_a_defect_of_the_set_up(
    web: FakeWeb, status: int, told: str
) -> None:
    """A lookup has no video, so only the key can cause the refusal.

    The test makes the errors by hand, because each one needs a broken project.
    """
    web.add(MODELS, json_answer({"error": {"message": told}}, status))

    check = model_check()

    assert check.state == "fail"
    assert told in check.detail
    assert "aistudio.google.com/apikey" in check.remedy


def test_a_list_of_models_with_no_answer_does_not_stop_the_model(web: FakeWeb) -> None:
    """The list is only for the name of a newer model.

    The test makes the error by hand, because the service gives it rarely.
    """
    web.add(
        MODELS,
        answer("model-service/model"),
        json_answer({"error": {"message": "overloaded"}}, 503),
    )

    check = model_check()

    assert check.state == "ok"
    assert "The list of newer models gave no answer." in check.detail


def test_with_no_key_the_model_check_is_skipped(
    web: FakeWeb, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The check of the key already fails, so one cause gives one failure."""
    monkeypatch.delenv("GEMINI_API_KEY")

    check = model_check()

    assert check.state == "skip"
    assert not web.requests
