"""The click parameter types that several commands share."""

import click
import pytest
from lost_media_toolkit.commands.params import (
    CAPTURE_TIME,
    INDEXES,
    NAMES,
    REGION,
    TIME,
    TIMES,
    TIMESTAMP,
)


@pytest.mark.parametrize(
    ("text", "seconds"),
    [
        ("90", 90.0),
        ("12.5", 12.5),
        ("1:30", 90.0),
        ("01:02:03", 3723.0),
        ("0:00:01.5", 1.5),
    ],
)
def test_a_time_is_seconds_or_minutes_and_seconds_or_hours(
    text: str, seconds: float
) -> None:
    """A time has the form T, MM:SS or HH:MM:SS."""
    assert TIME.convert(text, None, None) == seconds


@pytest.mark.parametrize("text", ["", "abc", "-5", "1:2:3:4", "1:75", "1::2", "inf"])
def test_a_time_that_is_not_valid_is_a_usage_error(text: str) -> None:
    """A bad time stops click with a usage error."""
    with pytest.raises(click.BadParameter):
        TIME.convert(text, None, None)


def test_a_time_list_has_one_time_for_each_comma() -> None:
    """The option --at takes T[,T...]."""
    assert TIMES.convert("10,1:00, 2:00:00", None, None) == (10.0, 60.0, 7200.0)


def test_a_time_list_with_a_bad_time_is_a_usage_error() -> None:
    """Each time of the list must be valid."""
    with pytest.raises(click.BadParameter):
        TIMES.convert("10,x", None, None)


def test_an_index_list_has_whole_numbers_from_zero() -> None:
    """The option --files takes 0,2, because file indexes start at 0."""
    assert INDEXES.convert("0, 2,5", None, None) == (0, 2, 5)


@pytest.mark.parametrize("text", ["", "a", "-1", "1,,2", "1.5"])
def test_an_index_list_that_is_not_valid_is_a_usage_error(text: str) -> None:
    """An index list holds only whole numbers that are not negative."""
    with pytest.raises(click.BadParameter):
        INDEXES.convert(text, None, None)


def test_a_name_list_has_one_name_for_each_comma() -> None:
    """The option --engines takes a,b."""
    assert NAMES.convert("google cse, wikipedia", None, None) == (
        "google cse",
        "wikipedia",
    )


@pytest.mark.parametrize("text", ["", ",", "a,,b"])
def test_a_name_list_with_an_empty_name_is_a_usage_error(text: str) -> None:
    """Each name of the list has text."""
    with pytest.raises(click.BadParameter):
        NAMES.convert(text, None, None)


@pytest.mark.parametrize("text", ["2005", "20051231235959"])
def test_a_timestamp_has_4_to_14_digits(text: str) -> None:
    """The archives take a timestamp of 4 to 14 digits."""
    assert TIMESTAMP.convert(text, None, None) == text


@pytest.mark.parametrize(
    "text", ["200", "2005-12-31", "200512312359590", "20050231", "latest"]
)
def test_a_timestamp_that_is_not_valid_is_a_usage_error(text: str) -> None:
    """A date with hyphens, with too many digits or not in the calendar is wrong."""
    with pytest.raises(click.BadParameter):
        TIMESTAMP.convert(text, None, None)


def test_the_time_of_a_capture_can_be_the_newest_one() -> None:
    """Only `lmt archive get` takes the word latest."""
    assert CAPTURE_TIME.convert("latest", None, None) == "latest"
    with pytest.raises(click.BadParameter, match="or 'latest'"):
        CAPTURE_TIME.convert("newest", None, None)


def test_a_region_is_a_lower_case_code_of_the_table() -> None:
    """The option --region takes a code such as jp."""
    assert REGION.convert("jp", None, None) == "jp"


@pytest.mark.parametrize("text", ["JP", "xx"])
def test_a_region_that_is_not_in_the_table_is_a_usage_error(text: str) -> None:
    """An unknown code is a usage error."""
    with pytest.raises(click.BadParameter):
        REGION.convert(text, None, None)


def test_a_param_type_names_its_form_in_the_help() -> None:
    """The help of an option shows the form of its value."""
    assert (TIME.name, TIMES.name, INDEXES.name, NAMES.name) == (
        "T",
        "T[,T...]",
        "N[,N...]",
        "NAME[,NAME...]",
    )
