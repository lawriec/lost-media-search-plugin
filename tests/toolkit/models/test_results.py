"""The state that an error of a service gives to a check of `lmt doctor`."""

import pytest
from lost_media_toolkit.models.errors import (
    RateLimitedError,
    ServiceFailedError,
    ServiceRefusedError,
    SetupMissingError,
    ToolkitError,
)
from lost_media_toolkit.models.results import Check, service_problem


def problem(error: type[ToolkitError], code: str | None = None) -> Check:
    """Give the check of a service that stopped with this error."""
    raised = error("it stopped.", not_done="x.", next_step="set the key.", code=code)
    return service_problem(
        "Wiki",
        raised,
        hosts="wiki.org",
        instead="Use a copy.",
        later="Try again in a minute.",
    )


@pytest.mark.parametrize("error", [ServiceRefusedError, RateLimitedError])
def test_a_service_that_refuses_has_its_own_state(error: type[ToolkitError]) -> None:
    """The remedy is what to do in its place, and not to send the request again."""
    remedy = "Use a copy. Send this service no more requests for some hours."
    assert problem(error) == Check("Wiki", "refused", "it stopped.", remedy)


def test_a_service_that_fails_is_down() -> None:
    """The service gave an error, so the access is open."""
    check = problem(ServiceFailedError, "http_status")

    remedy = "Use a copy. Try again in a minute."
    assert check == Check("Wiki", "down", "it stopped.", remedy)


def test_a_host_with_no_answer_can_be_closed_by_the_network() -> None:
    """The check cannot tell a closed network from a service that is down."""
    check = problem(ServiceFailedError, "no_answer")

    assert check.state == "down"
    assert check.remedy == (
        "Use a copy. Try again in a minute. "
        "If this network permits only some hosts, allow access to wiki.org."
    )


def test_an_error_of_the_set_up_is_a_failure_with_its_own_remedy() -> None:
    """The user can correct it, so the check fails."""
    check = problem(SetupMissingError)

    assert check == Check("Wiki", "fail", "it stopped.", "Set the key.")
