"""The command `lmt doctor`: one real call for each tool and service.

Each service module gives its own checks through its function `doctor_checks`.
A service that refuses or is down is not a defect of the set-up, so it gives a
warning and no failure.
"""

from collections.abc import Callable, Collection, Sequence
from concurrent.futures import ThreadPoolExecutor
from itertools import chain

import click

from lost_media_toolkit.client import terminal
from lost_media_toolkit.commands import output
from lost_media_toolkit.commands.params import NAMES, join, refuse
from lost_media_toolkit.models.errors import (
    InvalidInputError,
    Partial,
    SetupMissingError,
    ToolkitError,
)
from lost_media_toolkit.models.results import Check, DoctorCheck, Result, sentence
from lost_media_toolkit.services import (
    common_crawl,
    community_checks,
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

type Source = Callable[[], list[DoctorCheck]]

# These checks give the state of `network`.
WEB: tuple[Source, ...] = (
    video_sites.doctor_checks,
    web_services.doctor_checks,
    wiki.doctor_checks,
    wayback_machine.doctor_checks,
    common_crawl.doctor_checks,
    torrent_indexes.doctor_checks,
    community_checks.doctor_checks,
)
OTHERS: tuple[Source, ...] = (
    kagi.doctor_checks,
    gemini.doctor_checks,
    torrent.doctor_checks,
    web_page.doctor_checks,
)


def _checks_of(sources: Sequence[Source]) -> list[DoctorCheck]:
    return [check for source in sources for check in source()]


def option_name(name: str) -> str:
    """Give the name of a check for --only: small letters with hyphens."""
    return name.lower().replace(" ", "-")


def run_check(check: DoctorCheck) -> list[Check]:
    """Make one call, and give each of its checks as a failure when it raises."""
    try:
        found = check.run()
    except ToolkitError as error:
        remedy = sentence(error.next_step)
        return [Check(name, "fail", error.message, remedy) for name in check.names]
    return found if isinstance(found, list) else [found]


def _run_together(checks: Sequence[DoctorCheck]) -> list[Check]:
    with ThreadPoolExecutor(max_workers=len(checks) or 1) as pool:
        return list(chain(*pool.map(run_check, checks)))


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


def _in_two_steps(select: Callable[[DoctorCheck], bool]) -> list[Check]:
    """Run the checks that `select` accepts. A failure does not stop another check.

    The local set-up comes first, because its first run gets yt-dlp from PyPI, and
    the checks of the video sites have a short time limit.
    """
    set_up = [check for check in local_setup.doctor_checks() if select(check)]
    others = [check for check in _checks_of([*WEB, *OTHERS]) if select(check)]
    return [*_run_together(set_up), *_run_together(others)]


def run_checks() -> list[Check]:
    """Run each check, and put the state of the network before the services."""
    found = _in_two_steps(lambda _check: True)
    web = {name for check in _checks_of(WEB) for name in check.names}
    services = [check for check in found if check.name in web]
    place = found.index(services[0])
    return [*found[:place], _network(services), *found[place:]]


def run_local_checks() -> list[Check]:
    """Run only the checks that send no request to a service."""
    return _in_two_steps(lambda check: check.local)


def run_named_checks(only: Collection[str]) -> list[Check]:
    """Run only the checks with these names, and stop at a name that no check has."""
    names = [
        option_name(name)
        for check in _checks_of([local_setup.doctor_checks, *WEB, *OTHERS])
        for name in check.names
    ]
    wanted = {option_name(name) for name in only}
    unknown = [name for name in only if option_name(name) not in names]
    if unknown:
        message = f"no check has the name {', '.join(unknown)}."
        raise InvalidInputError(
            message,
            not_done="the command ran no check.",
            next_step=f"give --only one of these names: {', '.join(names)}.",
            code="unknown_check",
        )
    found = _in_two_steps(
        lambda check: any(option_name(name) in wanted for name in check.names)
    )
    return [check for check in found if option_name(check.name) in wanted]


def _line(check: Check) -> str:
    line = f"{check.state:<7} {check.name}: {check.detail}"
    return f"{line}\n        remedy: {check.remedy}" if check.remedy else line


def _services(results: list[Check], *, local: bool, only: bool) -> str:
    """Tell which services refuse or are down, and also give it as a warning."""
    without = [
        f"{check.name} ({check.state})"
        for check in results
        if check.state in {"refused", "down"}
    ]
    if without:
        told = f"these services refuse the check or are down: {', '.join(without)}"
        terminal.warn(f"{told}.")
        return told
    if local:
        return "the command did not check the services"
    if only:
        return "no service of these checks refuses or is down"
    return "no service refuses or is down"


@output.command("doctor", short_help="Check each tool and service, with each remedy.")
@click.option(
    "--local",
    is_flag=True,
    help="Check only this computer, and send no request to a service.",
)
@click.option(
    "--only",
    type=NAMES,
    multiple=True,
    callback=join,
    help="Run only these checks, such as youtube-captions or 'YouTube captions'.",
)
def doctor(*, local: bool, only: tuple[str, ...]) -> Result:
    """Check each tool and service with one real call, and give each remedy.

    After a command that failed, run only the check of its tool or service with
    --only. The code unknown_check gives the name of each check.
    """
    command = "lmt doctor"
    if only:
        refuse(("local",), "cannot go with --only")
        results = run_named_checks(only)
        command = " ".join([command, *(f"--only {option_name(name)}" for name in only)])
    elif local:
        results = run_local_checks()
        command = "lmt doctor --local"
    else:
        results = run_checks()
    data: dict[str, object] = {"checks": [check.as_dict() for check in results]}
    text = "\n".join(_line(check) for check in results)
    failed = [check.name for check in results if check.state == "fail"]
    services = _services(results, local=local, only=bool(only))
    if failed:
        message = f"{len(failed)} of {len(results)} checks failed: {', '.join(failed)}."
        not_done = "the toolkit is not ready for each command."
        if local:
            not_done = f"{not_done.removesuffix('.')}, and {services}."
        raise SetupMissingError(
            message,
            not_done=not_done,
            next_step="do the remedy of each failed check, "
            f"then run '{command}' again.",
            code="checks_failed",
            partial=Partial(result=data, text=text),
        )
    good = "no check that you named failed" if only else "the set-up is good"
    return Result(summary=f"{good}, and {services}", text=text, data=data, whole=True)
