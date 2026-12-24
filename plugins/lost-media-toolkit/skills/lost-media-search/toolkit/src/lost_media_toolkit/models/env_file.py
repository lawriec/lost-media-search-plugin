"""The `.env` file of the user, which holds the keys for each app in one place.

The place is fixed: a file in an investigation or in a checkout can go to another person
with the keys in it, so the toolkit never looks there.
"""

import functools
import os
import re
from dataclasses import dataclass, field
from pathlib import Path

PATH_VARIABLE = "LMT_ENV_FILE"
USUAL_PATH = "~/.config/lost-media-toolkit/.env"
LINE = re.compile(
    r"""(?:export\s+)?(?P<name>[A-Za-z_]\w*)\s*=\s*
    (?:(?P<quote>["'])(?P<quoted>.*?)(?P=quote)|(?P<plain>.*?))
    \s*(?:(?<=[\s"'])\#.*)?""",
    re.VERBOSE,
)


@dataclass(frozen=True)
class EnvFile:
    """The values of the file, the line of each name, its wrong lines, and its problem.

    No message shows a wrong line or an unknown name, because it can be a key.
    """

    path: Path
    values: dict[str, str] = field(default_factory=dict, repr=False)
    lines: dict[str, int] = field(default_factory=dict, repr=False)
    wrong_lines: tuple[int, ...] = ()
    problem: str | None = None


def path() -> Path:
    """Give the path of the file: LMT_ENV_FILE, or else the usual one."""
    named = os.environ.get(PATH_VARIABLE, "").strip()
    place = Path(named or USUAL_PATH)
    try:
        return place.expanduser().absolute()
    except RuntimeError:
        # The system knows no home folder, for example in a container.
        return place


def read() -> EnvFile:
    """Give the content of the file. A file that does not exist has no values."""
    return _read(path())


@functools.cache
def _read(file: Path) -> EnvFile:
    if not file.is_absolute():
        return EnvFile(file, problem="the system gives no home folder")
    try:
        # An editor on Windows can put a mark for UTF-8 at the start of the file.
        text = file.read_bytes().decode("utf-8-sig")
    except (FileNotFoundError, NotADirectoryError):
        return EnvFile(file)
    except OSError as error:
        return EnvFile(file, problem=str(error.strerror))
    except UnicodeDecodeError:
        return EnvFile(file, problem="it is not a text file in UTF-8")
    values, lines, wrong = {}, {}, []
    for number, line in enumerate(text.splitlines(), start=1):
        content = line.strip()
        if not content or content.startswith("#"):
            continue
        found = LINE.fullmatch(content)
        if found is None:
            wrong.append(number)
        else:
            values[found["name"]] = (found["quoted"] or found["plain"] or "").strip()
            lines[found["name"]] = number
    return EnvFile(file, values, lines, tuple(wrong))
