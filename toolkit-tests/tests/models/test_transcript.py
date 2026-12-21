"""The lines of a transcript, and the join of two parts that overlap."""

import pytest
from lost_media_toolkit.models import transcript
from lost_media_toolkit.models.transcript import Line


def test_each_line_of_an_answer_has_its_time_and_its_text() -> None:
    """The model gives MM:SS, or HH:MM:SS after one hour."""
    lines = transcript.parse(
        "[00:07] Speaker 1: Hello.\n\n[72:05] Bert: Duck!\n[1:02:03] Singer: La.", 0
    )

    assert lines == [
        Line(7, "Speaker 1: Hello."),
        Line(4325, "Bert: Duck!"),
        Line(3723, "Singer: La."),
    ]


@pytest.mark.parametrize(
    "row",
    ["**[00:07]** A: One.", "- [00:07.5] A: One.", "[00:07 - 00:09] A: One."],
)
def test_a_time_in_another_form_still_starts_a_line(row: str) -> None:
    """The model does not always keep to the form (rows made by hand)."""
    assert transcript.parse(f"[00:02] B: Zero.\n{row}", 0) == [
        Line(2, "B: Zero."),
        Line(7, "A: One."),
    ]


def test_a_line_with_no_time_belongs_to_the_line_before_it() -> None:
    """No word of the model gets lost."""
    lines = transcript.parse("Intro\n[00:12] A: one\ntwo", 10)

    assert lines == [Line(10, "Intro"), Line(12, "A: one two")]


def test_an_answer_with_no_speech_has_no_lines() -> None:
    """The model writes a fixed line for silence and music."""
    assert transcript.parse(f"{transcript.NO_SPEECH}.\n", 0) == []
    assert transcript.parse(f"[00:00] {transcript.NO_SPEECH}", 0) == []


def test_the_text_of_a_transcript_has_one_line_for_each_utterance() -> None:
    """The time always has hours, so that the lines sort as text."""
    text = transcript.render([Line(7.9, "A: one"), Line(3723, "B: two")])

    assert text == "[00:00:07] A: one\n[01:02:03] B: two\n"


def join(before: list[Line], after: list[Line]) -> list[str]:
    """Join two parts that overlap from 600 s, and give the texts."""
    return [line.text for line in transcript.join(before, after, start=600)]


@pytest.mark.parametrize(
    ("before", "after", "joined"),
    [
        (
            [Line(590, "A: First."), Line(601, "A: Know where to go.")],
            [Line(602, "A: know where to go"), Line(606, "A: Next.")],
            ["A: First.", "A: Know where to go.", "A: Next."],
        ),
        (
            [Line(603, "A: You know the places")],
            [Line(603, "A: You know the places marked with an S."), Line(609, "A: B.")],
            ["A: You know the places marked with an S.", "A: B."],
        ),
        (
            [Line(596, "A: They are the safe places to go in the town.")],
            [Line(600, "Speaker 1: places to go in the town."), Line(604, "A: B.")],
            ["A: They are the safe places to go in the town.", "A: B."],
        ),
        (
            [Line(596, "A: These are the safe places to go")],
            [Line(600, "A: safe places to go when you hear the alarm.")],
            ["A: These are the safe places to go", "A: when you hear the alarm."],
        ),
        (
            [Line(601, "A: 標識のある場所を知っていますね。")],
            [Line(601, "A: 標識のある場所を知っていますね"), Line(606, "A: 次。")],
            ["A: 標識のある場所を知っていますね。", "A: 次。"],
        ),
        (
            [Line(604, "A: No.")],
            [Line(604, "A: No."), Line(606, "B: No.")],
            ["A: No.", "B: No."],
        ),
    ],
    ids=["same", "cut-end", "cut-start", "both-cut", "no-spaces", "short"],
)
def test_the_overlap_of_two_parts_gives_no_line_two_times(
    before: list[Line], after: list[Line], joined: list[str]
) -> None:
    """The model can hear one line two times, complete or cut at the edge."""
    assert join(before, after) == joined


def test_a_line_that_repeats_after_the_overlap_stays() -> None:
    """A chorus comes back in the song, and it is not a copy of the overlap."""
    before = [Line(603, "Singer: Duck and cover.")]
    after = [Line(603, "Singer: Duck and cover."), Line(630, "Singer: Duck and cover.")]

    assert join(before, after) == ["Singer: Duck and cover."] * 2


def test_a_new_line_in_the_overlap_stays() -> None:
    """One part can miss a line that the other part has."""
    before = [Line(601, "A: The first one.")]
    after = [Line(603, "B: A quiet voice."), Line(606, "A: More.")]

    assert join(before, after) == ["A: The first one.", "B: A quiet voice.", "A: More."]
