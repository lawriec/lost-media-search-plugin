"""The click parameter types that several commands share."""

import click
import pytest
from lost_media_toolkit.commands.params import (
    CAPTURE_TIME,
    DAY,
    INDEXES,
    NAMES,
    SIZE,
    TIME,
    TIMES,
    TIMESTAMP,
    TimeType,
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


@pytest.mark.parametrize(
    "text", ["", "abc", "-5", "1:2:3:4", "1:75", "1::2", "inf", "9" * 308]
)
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


@pytest.mark.parametrize("text", ["", "a", "-1", "1,,2", "1.5", "²", "9" * 5000])
def test_an_index_list_that_is_not_valid_is_a_usage_error(text: str) -> None:
    """An index list holds only whole numbers that are not negative."""
    with pytest.raises(click.BadParameter):
        INDEXES.convert(text, None, None)


@pytest.mark.parametrize("text", ["", ",", "a,,b"])
def test_a_name_list_with_an_empty_name_is_a_usage_error(text: str) -> None:
    """Each name of the list has text."""
    with pytest.raises(click.BadParameter):
        NAMES.convert(text, None, None)


@pytest.mark.parametrize(
    ("text", "digits"),
    [
        ("2005", "2005"),
        ("2005-12", "200512"),
        ("2005-12-31", "20051231"),
        ("2005-12-31T23", "2005123123"),
        ("2005-12-31T23:59Z", "200512312359"),
        ("2005-12-31T23:59:58Z", "20051231235958"),
        ("20051231235958", "20051231235958"),
    ],
)
def test_a_timestamp_is_iso_8601_or_digits(text: str, digits: str) -> None:
    """A time of a result goes back into a command, and the archives get digits."""
    assert TIMESTAMP.convert(text, None, None) == digits


@pytest.mark.parametrize(
    "text",
    [
        "200",
        "20051",
        "2005-1",
        "2005-12-31-10",
        "2005-12T10",
        "2005-12-31T23:59:58+01:00",
        "200512312359590",
        "20050231",
        "latest",
    ],
)
def test_a_timestamp_that_is_not_valid_is_a_usage_error(text: str) -> None:
    """A date in another form, with too many digits or not in the calendar is wrong."""
    with pytest.raises(click.BadParameter, match="such as 2003, 2003-06"):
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


@pytest.mark.parametrize(
    ("text", "words"),
    [
        ("59", "59 s, and the least is 60 s"),
        ("1:00:01", "3601 s, and the most is 3600 s"),
    ],
)
def test_a_time_outside_its_limits_names_the_limit(text: str, words: str) -> None:
    """The message gives the value in seconds, because a user can mean minutes."""
    with pytest.raises(click.BadParameter, match=words):
        TimeType(least=60, most=3600).convert(text, None, None)


@pytest.mark.parametrize(
    ("text", "size"),
    [
        ("2", 2 * 10**9),
        ("0.5", 5 * 10**8),
        ("500MB", 5 * 10**8),
        ("1.5 gb", 15 * 10**8),
        ("10kb", 10**4),
        ("1TB", 10**12),
    ],
)
def test_a_size_has_a_unit_and_gb_is_the_default(text: str, size: int) -> None:
    """The size is in bytes, with decimal units."""
    assert SIZE.convert(text, None, None) == size


@pytest.mark.parametrize(
    "text", ["", "0", "0GB", "-1", "5 apples", "5B", "MB", "1,5GB", "9" * 400]
)
def test_a_size_that_is_not_valid_is_a_usage_error(text: str) -> None:
    """The message gives two examples."""
    with pytest.raises(click.BadParameter, match="such as 500MB or 2GB"):
        SIZE.convert(text, None, None)
