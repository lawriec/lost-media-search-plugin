"""The limits rule: each package that a user gets has a lower and an upper limit.

A user gets the newest version that the limits permit, with no lock file.
The upper limit is the next version that can break the toolkit, by the version
scheme of the package: `<20` where the first number shows a break, and `<0.30`
where the second one does.
"""

import re
from pathlib import Path

from harness.checks.trial import requirements, resolve
from harness.models.finding import Finding

LIMITED = re.compile(
    r"(?P<package>(?P<name>[\w.-]+)(?:\[[\w,.-]+\])?)"
    r">=(?P<lower>\d+(?:\.\d+)*),<(?P<upper>\d+(?:\.\d+)*)(?P<marker>\s*;.*)?"
)


def check_limits(package: Path) -> list[Finding]:
    """Return a finding for each requirement with no lower or no upper limit."""
    return [
        Finding(
            str(package),
            f"'{line}' needs a lower and an upper limit, for example 'name>=1.2.0,<2'",
        )
        for line in requirements(package)
        if not LIMITED.fullmatch(line)
    ]


def _numbers(version: str) -> list[int]:
    return [int(number) for number in re.findall(r"\d+", version)]


def _next_upper(lower: str, upper: str, newest: str) -> str:
    last = len(_numbers(upper)) - 1
    distance = _numbers(upper)[last] - _numbers(lower)[last]
    kept = _numbers(newest)[: last + 1]
    return ".".join(map(str, [*kept[:last], kept[last] + distance]))


def raise_limits(package: Path, python: str) -> list[str] | None:
    """Write the limits of the newest versions, and return the lines that changed.

    An upper limit keeps its number of parts, and its distance from the version.
    Return None when uv finds no set of versions, and change nothing.
    """
    found = [match for line in requirements(package) if (match := LIMITED.match(line))]
    newest = resolve(
        [f"{m['package']}>={m['lower']}{m['marker'] or ''}" for m in found], python
    )
    if newest is None:
        return None
    text = package.read_text(encoding="utf-8")
    changed = []
    for match in found:
        version = newest[re.sub(r"[-_.]+", "-", match["name"]).lower()]
        old = f">={match['lower']},<{match['upper']}"
        new = f">={version},<{_next_upper(match['lower'], match['upper'], version)}"
        if new != old:
            text = text.replace(
                f'"{match["package"]}{old}', f'"{match["package"]}{new}'
            )
            changed.append(f"{match['name']}: {new}")
    package.write_text(text, encoding="utf-8")
    return changed
