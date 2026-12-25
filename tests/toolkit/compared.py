"""The runs of `lmt compare` in the tests, and the times of a result."""

import json
from collections.abc import Mapping
from typing import Any

import numpy as np
import pytest
from click.testing import CliRunner, Result
from lost_media_toolkit.commands.cli import main
from lost_media_toolkit.models.errors import InvalidInputError

from tests.toolkit.make_media import FRAMES_A_SECOND, RATE

# The ends of a part can be wrong by this number of seconds.
NEAR = 1.0
BOTH = ["sound", "picture"]


def run(*args: str) -> Result:
    """Run `lmt compare` with these arguments."""
    return CliRunner().invoke(main, ["compare", *args])


def envelope_of(*args: str) -> Mapping[str, Any]:
    """Give the JSON envelope of a command that did its work."""
    result = run(*args, "--json")
    envelope = json.loads(result.stdout)
    assert result.exit_code == 0, envelope["error"]
    return envelope


def compared(*args: str) -> Mapping[str, Any]:
    """Give the result of a command that did its work."""
    return envelope_of(*args)["result"]


def error_of(*args: str) -> dict[str, str]:
    """Give the error of a command that stopped at a wrong input."""
    result = run(*args, "--json")
    assert result.exit_code == InvalidInputError.exit_code
    return json.loads(result.stdout)["error"]


def times(side: Mapping[str, Any]) -> tuple[float, float]:
    """Give the start and the end of a part, in seconds."""
    return side["start"]["at"], side["end"]["at"]


def near(start: float, end: float) -> object:
    """Give the two times, with the error that the command can have."""
    return pytest.approx((start, end), abs=NEAR)


def seconds(film_or_sound: np.ndarray, start: int, end: int) -> np.ndarray:
    """Cut a part from pictures or from a sound."""
    rate = FRAMES_A_SECOND if film_or_sound.ndim > 1 else RATE
    return film_or_sound[start * rate : end * rate]
