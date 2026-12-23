"""The command `lmt doctor`: one real call for each tool and service.

Each service module gives its own checks through its function `doctor_checks`.
A service that refuses or is down is not a defect of the set-up, so it gives a
warning and no failure.
"""

from collections.abc import Callable, Sequence
from concurrent.futures import ThreadPoolExecutor
from itertools import chain

import click

from lost_media_toolkit.client import terminal
from lost_media_toolkit.commands import output
from lost_media_toolkit.models.errors import Partial, SetupMissingError, ToolkitError
from lost_media_toolkit.models.results import Check, Result, sentence
from lost_media_toolkit.services import (
    common_crawl,
    gemini,
    kagi,
    local_setup,
    torrent,
    torrent_indexes,
    video_sites,
    wayback_machine,
    web_page,
    web_services,
    wiki,
)

type Run = Callable[[], Check | list[Check]]


def run_check(check: Run) -> list[Check]:
    """Run one check, and give a check that raises an error as a failure.

    The name of the failure is the name of the function, with no `check_`.
    """
    try:
        found = check()
    except ToolkitError as error:
        name = getattr(check, "__name__", "check").removeprefix("check_")
        name = name.replace("_", " ")
        return [Check(name, "fail", error.message, sentence(error.next_step))]
    return found if isinstance(found, list) else [found]


def _run_together(checks: Sequence[Run]) -> list[list[Check]]:
    with ThreadPoolExecutor(max_workers=len(checks)) as pool:
        return list(pool.map(run_check, checks))


def _network(services: list[Check]) -> Check:
    if any(check.state in {"ok", "refused"} for check in services):
        return Check("network", "ok", "some services on the web answer.")
    return Check(
        "network",
        "fail",
        "no service on the web answers this computer.",
        "Correct the network, the proxy variables or the certificates of this "
        "computer, or allow access to the hosts that the next checks name.",
    )


def run_checks() -> list[Check]:
    """Run the checks at the same time. A failure does not stop another check.

    The local set-up comes first, because its first run gets yt-dlp from PyPI, and
    the checks of the video sites have a short time limit.
    """
    set_up = _run_together(local_setup.doctor_checks())
    web = [
        *video_sites.doctor_checks(),
        *web_services.doctor_checks(),
        *wiki.doctor_checks(),
        *wayback_machine.doctor_checks(),
        *common_crawl.doctor_checks(),
        *torrent_indexes.doctor_checks(),
    ]
    others = [
        *kagi.doctor_checks(),
        *gemini.doctor_checks(),
        *torrent.doctor_checks(),
        *web_page.doctor_checks(),
    ]
    found = _run_together([*web, *others])
    services = list(chain(*found[: len(web)]))
    return [*chain(*set_up), _network(services), *services, *chain(*found[len(web) :])]


def run_local_checks() -> list[Check]:
    """Run only the checks that send no request to a service."""
    checks = [
        *local_setup.doctor_checks(),
        kagi.check_key,
        gemini.check_key,
        torrent.check_torrent,
        web_page.check_browser,
    ]
    return list(chain(*_run_together(checks)))


def _line(check: Check) -> str:
    line = f"{check.state:<7} {check.name}: {check.detail}"
    return f"{line}\n        remedy: {check.remedy}" if check.remedy else line


@output.command("doctor")
@click.option(
    "--local",
    is_flag=True,
    help="Check only this computer, and send no request to a service.",
)
def doctor(*, local: bool) -> Result:
    """Check each tool and service with one real call, and give each remedy."""
    results = run_local_checks() if local else run_checks()
    data: dict[str, object] = {"checks": [check.as_dict() for check in results]}
    text = "\n".join(_line(check) for check in results)
    failed = [check.name for check in results if check.state == "fail"]
    without = [
        f"{check.name} ({check.state})"
        for check in results
        if check.state in {"refused", "down"}
    ]
    services = "no service refuses or is down"
    if local:
        services = "the command did not check the services"
    if without:
        services = f"these services refuse the check or are down: {', '.join(without)}"
        terminal.warn(f"{services}.")
    if failed:
        message = f"{len(failed)} of {len(results)} checks failed: {', '.join(failed)}."
        not_done = "the toolkit is not ready for each command."
        if local:
            not_done = f"{not_done.removesuffix('.')}, and {services}."
        command = "lmt doctor --local" if local else "lmt doctor"
        raise SetupMissingError(
            message,
            not_done=not_done,
            next_step="do the remedy of each failed check, "
            f"then run '{command}' again.",
            code="checks_failed",
            partial=Partial(result=data, text=text),
        )
    return Result(
        summary=f"the set-up is good, and {services}",
        text=text,
        data=data,
        whole=True,
    )
