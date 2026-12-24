"""The click parameter types that several commands share."""

import click
import pytest
from lost_media_toolkit.commands.params import (
    CAPTURE_TIME,
    DAY,
    INDEXES,
    NAMES,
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
    ("text", "digits"), [("2005-12", "200512"), ("2005-12-31", "20051231")]
)
def test_a_month_and_a_day_of_a_timestamp_can_have_hyphens(
    text: str, digits: str
) -> None:
    """The archives get digits only."""
    assert TIMESTAMP.convert(text, None, None) == digits


@pytest.mark.parametrize(
    "text",
    ["200", "2005-1", "2005-12-31-10", "200512312359590", "20050231", "latest"],
)
def test_a_timestamp_that_is_not_valid_is_a_usage_error(text: str) -> None:
    """A date in another form, with too many digits or not in the calendar is wrong."""
    with pytest.raises(click.BadParameter, match="such as 2003-06-01"):
        TIMESTAMP.convert(text, None, None)


@pytest.mark.parametrize(
    ("text", "digits"),
    [
        ("2005", "2005"),
        ("2005-06", "200506"),
        ("200506", "200506"),
        ("2005-06-01", "20050601"),
        ("20050601", "20050601"),
    ],
)
def test_a_day_is_a_year_a_month_or_a_day(text: str, digits: str) -> None:
    """A period of a search has the same forms as a period of the archives."""
    assert DAY.convert(text, None, None) == digits


@pytest.mark.parametrize(
    "text", ["05", "20051", "2005-13", "2005-02-30", "2005060112", "June 2005"]
)
def test_a_day_that_is_not_valid_is_a_usage_error(text: str) -> None:
    """A day has no time, and it is in the calendar."""
    with pytest.raises(click.BadParameter, match="2005, 2005-06 or 2005-06-01"):
        DAY.convert(text, None, None)


def test_the_time_of_a_capture_can_be_the_newest_one() -> None:
    """Only `lmt archive get` takes the word latest."""
    assert CAPTURE_TIME.convert("latest", None, None) == "latest"
    with pytest.raises(click.BadParameter, match="or 'latest'"):
        CAPTURE_TIME.convert("newest", None, None)


def test_a_param_type_names_its_form_in_the_help() -> None:
    """The help of an option shows the form of its value."""
    assert (TIME.name, TIMES.name, INDEXES.name) == (
        "T",
        "T[,T...]",
        "N[,N...]",
    )
