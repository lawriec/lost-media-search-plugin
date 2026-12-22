"""The command `lmt doctor`: one real call for each tool and service.

Each service module gives its own checks through its function `doctor_checks`.
"""

from collections.abc import Callable

from lost_media_toolkit.commands import output
from lost_media_toolkit.models.errors import Partial, SetupMissingError, ToolkitError
from lost_media_toolkit.models.results import Check, Result, sentence
from lost_media_toolkit.services import (
    common_crawl,
    gemini,
    local_setup,
    searxng_checks,
    torrent,
    wayback_machine,
)


def checks() -> list[Callable[[], Check]]:
    """Give each check in the order of the report."""
    return [
        *local_setup.doctor_checks(),
        *searxng_checks.doctor_checks(),
        *wayback_machine.doctor_checks(),
        *common_crawl.doctor_checks(),
        *gemini.doctor_checks(),
        *torrent.doctor_checks(),
    ]


def run_check(check: Callable[[], Check]) -> Check:
    """Run one check, and give a check that raises an error as a failure.

    The name of the failure is the name of the function, with no `check_`.
    """
    try:
        return check()
    except ToolkitError as error:
        name = getattr(check, "__name__", "check").removeprefix("check_")
        name = name.replace("_", " ")
        return Check(name, "fail", error.message, sentence(error.next_step))


def run_checks() -> list[Check]:
    """Run each check. A failure does not stop the next check."""
    return [run_check(check) for check in checks()]


def _line(check: Check) -> str:
    line = f"{check.state:<5} {check.name}: {check.detail}"
    return f"{line}\n      remedy: {check.remedy}" if check.remedy else line


@output.command("doctor")
def doctor() -> Result:
    """Check each tool and service with one real call, and give each remedy."""
    results = run_checks()
    data: dict[str, object] = {"checks": [check.as_dict() for check in results]}
    text = "\n".join(_line(check) for check in results)
    failed = [check.name for check in results if check.state == "fail"]
    if failed:
        message = f"{len(failed)} of {len(results)} checks failed: {', '.join(failed)}."
        raise SetupMissingError(
            message,
            not_done="the toolkit is not ready for each command.",
            next_step="do the remedy of each failed check, "
            "then run 'lmt doctor' again.",
            code="checks_failed",
            partial=Partial(result=data, text=text),
        )
    return Result(
        summary=f"no check of the {len(results)} checks failed",
        text=text,
        data=data,
    )
