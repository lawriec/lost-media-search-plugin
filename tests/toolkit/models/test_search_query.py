"""The query of a search: its exact phrases and its operators."""

import pytest
from lost_media_toolkit.models.search import Query


@pytest.mark.parametrize(
    ("text", "phrase", "operators"),
    [
        ('"Clock Man" site:a.org', True, {"site"}),
        ("cat BEFORE:2001-01-01", False, {"before"}),
        ('cat -"Clock Man"', False, set()),
        ('"Clock Man" -"a b"', True, set()),
        ("cat -(site:a.org OR site:b.org)", False, set()),
        ('cat -("a b" OR inurl:x) intitle:cat', False, {"intitle"}),
        ('cat "site:a.org"', True, set()),
        ("cat -site:a.org", False, set()),
        ('cat ""', False, set()),
        ("website:a.org site: x", False, set()),
        ("cat filetype:pdf -filetype:doc", False, {"filetype"}),
    ],
)
def test_a_removed_part_is_not_a_phrase_or_an_operator(
    text: str, *, phrase: bool, operators: set[str]
) -> None:
    """The causes of an empty list and the check of a double filter use this."""
    query = Query(text)

    assert query.has_phrase is phrase
    assert query.operators == operators
