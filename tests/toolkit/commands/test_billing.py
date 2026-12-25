"""A refusal of the model service because of the money of the project.

The answers are made by hand, because a project has no such state for a recording.
Their forms and their texts are those of the documents and of the forum of Google.
"""

from pathlib import Path
from typing import Any

import pytest
from click.testing import CliRunner, Result
from lost_media_toolkit.commands.cli import main

from tests.toolkit.fake_web import FakeWeb, json_answer
from tests.toolkit.make_media import TONE, make
from tests.toolkit.model_web import (
    ASK,
    FINISH,
    START,
    VIDEO,
    add_upload,
    answer_with,
    error_of,
    investigation,
    lines_of,
    model_web,
)

SERVICE = 4
MANAGE = "https://ai.studio/projects"
NO_CREDIT = (
    f"Your prepayment credits are depleted. Please go to AI Studio at {MANAGE} to "
    "manage your project and billing. Learn more at "
    "https://ai.google.dev/gemini-api/docs/billing#prepay. "
)
NO_CREDIT_ANSWER = {"error": {"message": NO_CREDIT, "code": "payment_required"}}
CAP = (
    "Your project has exceeded its monthly spending cap. "
    "Please go to AI Studio at https://ai.studio/spend."
)


@pytest.fixture
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give the fake model service, in an investigation folder."""
    investigation(tmp_path)
    return model_web(monkeypatch, tmp_path / "state")


def ask(source: str = VIDEO) -> Result:
    """Ask a question with --json."""
    return CliRunner().invoke(main, ["ask", source, "What?", "--json"])


@pytest.mark.parametrize(
    ("body", "status", "page"),
    [
        (NO_CREDIT_ANSWER, 402, MANAGE),
        (
            {
                "error": {
                    "code": 429,
                    "message": NO_CREDIT,
                    "status": "RESOURCE_EXHAUSTED",
                }
            },
            429,
            MANAGE,
        ),
        (
            {"error": {"code": 429, "message": CAP, "status": "RESOURCE_EXHAUSTED"}},
            429,
            "https://ai.studio/spend",
        ),
        (
            {
                "error": {
                    "code": 400,
                    "message": "Please enable billing on your project.",
                    "status": "FAILED_PRECONDITION",
                }
            },
            400,
            "https://aistudio.google.com/billing",
        ),
        (
            {"error": {"code": 403, "message": "Billing is disabled."}},
            403,
            "https://aistudio.google.com/billing",
        ),
        ({}, 402, "https://aistudio.google.com/billing"),
    ],
    ids=[
        "no-credit",
        "no-credit-429",
        "spending-cap",
        "no-billing",
        "off",
        "no-message",
    ],
)
def test_a_refusal_about_money_names_the_billing_page(
    web: FakeWeb, body: dict[str, Any], status: int, page: str
) -> None:
    """The video is good, and no wait helps, so the command does not try again."""
    web.add(ASK, json_answer(body, status))

    error = error_of(ask())

    assert (error["code"], error["exit"]) == ("request_refused", SERVICE)
    assert f"the billing of the project at {page}, for example" in error["next"]
    assert "the same command again" in error["next"]
    assert "public" not in error["next"]
    assert web.waits == []


def test_the_message_of_the_service_stays(web: FakeWeb) -> None:
    """The user reads the reason in the words of Google."""
    web.add(ASK, json_answer(NO_CREDIT_ANSWER, 402))

    assert "Your prepayment credits are depleted." in error_of(ask())["message"]


def test_an_upload_gives_the_same_next_step(web: FakeWeb, tmp_path: Path) -> None:
    """A file goes out before the question, and the refusal can come there."""
    sound = make(tmp_path / "tone.flac", *TONE)
    web.add(START, json_answer({"error": {"code": 402, "message": NO_CREDIT}}, 402))

    assert MANAGE in error_of(ask(str(sound)))["next"]


def test_a_cap_at_the_end_of_an_upload_gets_no_retry(
    web: FakeWeb, tmp_path: Path
) -> None:
    """The bytes of the file go out in a second request."""
    sound = make(tmp_path / "tone.flac", *TONE)
    add_upload(web)
    web.routes[FINISH] = [json_answer({"error": {"code": 429, "message": CAP}}, 429)]

    assert "https://ai.studio/spend" in error_of(ask(str(sound)))["next"]
    assert len(web.to(FINISH)) == 1


def test_a_transcript_keeps_its_paid_parts(web: FakeWeb, tmp_path: Path) -> None:
    """The credit can end between two parts."""
    web.add(ASK, answer_with("[00:05] A: One."), json_answer(NO_CREDIT_ANSWER, 402))

    result = CliRunner().invoke(main, ["transcribe", VIDEO, "--end", "20:00", "--json"])

    assert MANAGE in error_of(result)["next"]
    [path] = (tmp_path / "files").glob("*.txt")
    assert path.read_text(encoding="utf-8") == "[00:00:05] A: One.\n"
    assert len(lines_of(tmp_path / "ledger.jsonl")) == 1


def test_a_quota_for_each_minute_still_gets_a_retry(web: FakeWeb) -> None:
    """The message also has the word billing, and the limit ends after a wait."""
    message = (
        "You exceeded your current quota, please check your plan and billing details."
    )
    busy = {"error": {"code": "rate_limit_exceeded", "message": message}}
    web.add(ASK, json_answer(busy, 429), answer_with("A cat."))

    assert ask().exit_code == 0
    assert len(web.waits) == 1
