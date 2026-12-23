"""The folder of a new investigation, with its entry file from the template."""

from datetime import date
from importlib import resources
from pathlib import Path
from string import Template

from lost_media_toolkit.client import files
from lost_media_toolkit.models.errors import InvalidInputError

FOLDERS = ("contacts", "posts", "files")
LOG_FILE = "search-log.md"


def entry_text(title: str, today: date) -> str:
    """Give the text of INVESTIGATION.md from the template of the package."""
    return Template(_template(files.ENTRY_FILE)).substitute(
        title=title, date=today.isoformat()
    )


def log_form() -> str:
    """Give the form of a line of the search log, from its template."""
    lines = _template(LOG_FILE).splitlines()
    return next(line for line in lines if line.startswith("- <date>"))


def _template(name: str) -> str:
    """Give the text of a template of the package."""
    folder = resources.files("lost_media_toolkit").joinpath("templates")
    return folder.joinpath(name).read_text(encoding="utf-8")


def make(name: str, parent: Path) -> tuple[Path, str]:
    """Make the folder of a new investigation in `parent`, and give it and its slug.

    The function never writes over a file.
    """
    name = name.strip()
    slug = files.slugify(name)
    if not slug:
        message = f"the name '{name}' has no letters or digits."
        raise InvalidInputError(
            message,
            not_done="the command made no folder.",
            next_step="give a name with letters or digits.",
            code="invalid_name",
        )
    folder = parent.resolve() / slug
    try:
        folder.mkdir()
    except FileExistsError as error:
        message = f"the folder {folder} exists."
        raise InvalidInputError(
            message,
            not_done="the command wrote no file, because it never writes over a file.",
            next_step="give another name, or continue the investigation there.",
            code="folder_exists",
        ) from error
    except OSError as error:
        message = f"the folder {folder} cannot be made: {error.strerror}."
        raise InvalidInputError(
            message,
            not_done="the command made no folder.",
            next_step="give --in with a folder that you can write.",
            code="folder_not_made",
        ) from error
    entry = folder / files.ENTRY_FILE
    entry.write_text(entry_text(name, files.now().date()), encoding="utf-8")
    (folder / LOG_FILE).write_text(_template(LOG_FILE), encoding="utf-8")
    for each in FOLDERS:
        (folder / each).mkdir()
    return folder, slug
