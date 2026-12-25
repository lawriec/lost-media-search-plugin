"""The commands `lmt cost limit` and `lmt cost total`: the money of an investigation."""

import math
from pathlib import Path
from typing import TypedDict, Unpack, override

import click

from lost_media_toolkit.commands import output
from lost_media_toolkit.commands.params import investigation_option
from lost_media_toolkit.models.results import Result
from lost_media_toolkit.services import ledger


class AmountType(click.ParamType[float]):
    """An amount of money in USD, from 0."""

    name = "USD"

    @override
    def convert(
        self, value: str, param: click.Parameter | None, ctx: click.Context | None
    ) -> float:
        """Give the amount, or stop with a usage error."""
        try:
            amount = float(value)
        except ValueError:
            amount = math.nan
        if not (math.isfinite(amount) and amount >= 0):
            message = f"'{value}' is not an amount in USD, such as 5 or 0.25."
            self.fail(message, param, ctx)
        return amount


class LimitOptions(TypedDict):
    """The options of `lmt cost limit`."""

    usd: float
    investigation: Path | None


class TotalOptions(TypedDict):
    """The options of `lmt cost total`."""

    investigation: Path | None


@click.group("cost", short_help="Set the cost limit, or give the total cost.")
def group() -> None:
    """Set the cost limit of an investigation, or give the total of its paid calls.

    `lmt search`, `lmt forum search`, `lmt ask` and `lmt transcribe` write the cost of
    each call to ledger.jsonl in the investigation folder. The cost limit is 5 USD until
    you set another one.
    """


@output.command("cost limit")
@click.argument("usd", type=AmountType(), metavar="USD")
@investigation_option
def limit(**options: Unpack[LimitOptions]) -> Result:
    """Set the cost limit of the investigation, in USD.

    Set it only when the user gives the limit. The new limit takes the place of the
    one before it, and the calls that are already paid count against it. A limit of 0
    permits no paid call.
    """
    book = ledger.of_investigation("cost limit", options["investigation"])
    book.set_limit(options["usd"])
    summary = (
        f"the cost limit of this investigation is {ledger.dollars(options['usd'])}"
    )
    return Result(
        summary=summary, text=f"{summary}.", data={"limit_usd": options["usd"]}
    )


@output.command("cost total")
@investigation_option
def total(**options: Unpack[TotalOptions]) -> Result:
    """Give the total cost of the paid calls of the investigation, in USD.

    Run this one time, for the report. At the cost limit, a paid command gives the
    total itself, so you do not need this command during the work.
    """
    usd = ledger.of_investigation("cost total", options["investigation"]).total()
    summary = f"the paid calls of this investigation cost {ledger.dollars(usd)}"
    return Result(summary=summary, text=f"{summary}.", data={"total_usd": usd})


group.add_command(limit)
group.add_command(total)
