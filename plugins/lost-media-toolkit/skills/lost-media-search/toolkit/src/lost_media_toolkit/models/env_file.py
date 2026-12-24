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
LINE = re.compile(r"(?:export\s+)?([A-Za-z_]\w*)\s*=\s*(.*)")
QUOTES = "\"'"


@dataclass(frozen=True)
class EnvFile:
    """The values of the file, the numbers of its wrong lines, and why it is not read.

    No message can show a wrong line, because it can be a key with no name.
    """

    path: Path
    values: dict[str, str] = field(default_factory=dict, repr=False)
    wrong_lines: tuple[int, ...] = ()
    problem: str | None = None


def path() -> Path:
    """Give the path of the file: LMT_ENV_FILE, or else the usual one."""
    named = os.environ.get(PATH_VARIABLE, "").strip()
    return Path(named or USUAL_PATH).expanduser().absolute()


def read() -> EnvFile:
    """Give the content of the file. A file that does not exist has no values."""
    return _read(path())


@functools.cache
def _read(file: Path) -> EnvFile:
    try:
        # An editor on Windows can put a mark for UTF-8 at the start of the file.
        text = file.read_bytes().decode("utf-8-sig")
    except (FileNotFoundError, NotADirectoryError):
        return EnvFile(file)
    except OSError as error:
        return EnvFile(file, problem=str(error.strerror))
    except UnicodeDecodeError:
        return EnvFile(file, problem="it is not a text file in UTF-8")
    values, wrong = {}, []
    for number, line in enumerate(text.splitlines(), start=1):
        content = line.strip()
        if not content or content.startswith("#"):
            continue
        found = LINE.fullmatch(content)
        if found is None:
            wrong.append(number)
        else:
            values[found[1]] = _value(found[2])
    return EnvFile(file, values, tuple(wrong))


def _value(text: str) -> str:
    quoted = len(text) > 1 and text[0] in QUOTES and text[-1] == text[0]
    return text[1:-1].strip() if quoted else text
