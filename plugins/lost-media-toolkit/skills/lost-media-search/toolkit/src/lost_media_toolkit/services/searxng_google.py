"""The engines that use the Google search of another site, which Google ends.

SearXNG sends the search engine ID of that site, which can search the full web.
Google ends this for each ID on `LAST_DAY`, and does not tell what a search gives
after that day. So an empty answer or an error of these engines can mean that they
stopped, and not that Google has no page.
"""

from collections.abc import Callable, Iterable, Mapping
from typing import Any

from lost_media_toolkit.client import terminal

ENGINES = ("google cse", "google cse images")
LAST_DAY = "2027-01-01"
# Google has very many pages and images for this query.
CONTROL_QUERY = "lost media"
NOTHING = "it gives no result for any query"
# A refusal for some minutes, such as "too many requests", has another cause.
SIGNS = (
    *("HTTP error", "server API error", "parsing error"),
    *("access denied", "unexpected crash", NOTHING),
)

type Rows = Iterable[Mapping[str, Any]]


def false_answers(
    answered: Iterable[str],
    rows: Rows,
    ask: Callable[[str], tuple[bool, Mapping[str, str]]],
) -> dict[str, str]:
    """Give each of these engines whose empty answer is not true, with the reason.

    `ask` sends the control query to one engine. It gives if there is a result, and
    the reasons of the engines that did not answer.
    """
    with_results = {name for row in rows for name in row["engines"]}
    false = {}
    for name in ENGINES:
        if name in answered and name not in with_results:
            has_result, refused = ask(name)
            if not has_result:
                false[name] = refused.get(name, NOTHING)
    return false


def warn(refused: Mapping[str, str]) -> None:
    """Tell the probable cause when one of these engines looks as if it stopped."""
    for name in ENGINES:
        reason = refused.get(name, "")
        if any(sign in reason for sign in SIGNS):
            terminal.warn(
                f"{name} gave no answer ({reason}). Google ends the search that this "
                f"engine uses on {LAST_DAY}, so the engine can stop for good. "
                "The operators before:, after:, intitle: and filetype: need it."
            )
