"""The standard input of the toolkit."""

import sys

import pytest
from lost_media_toolkit.client import terminal


def test_a_closed_standard_input_is_empty(monkeypatch: pytest.MonkeyPatch) -> None:
    """Python gives no stream when a program starts the command with none."""
    monkeypatch.setattr(sys, "stdin", None)

    assert terminal.read_input() == b""
