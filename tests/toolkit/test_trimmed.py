"""The recorded answers of the community sites hold no name of a real person."""

import json

from tests.toolkit.trimmed import Members, fandom, forum_page, positions, revisions

PAGE = """
<div id="content"><h1>A thread</h1>
<table><tr class="post" id="post-1"><td><div class="mini-profile">
<a class="user-link user-77001" title="@realname" href="/user/77001">Real Name</a>
A motto of the person</div><h3 class="title">Post by Real Name</h3>
<div class="message">Thanks, RealName, and Real Name!</div>
<div class="signature">Mail me</div></td></tr>
<tr class="post" id="post-2"><td>Another post</td></tr></table></div>
"""


def test_a_forum_page_keeps_one_row_with_an_invented_name() -> None:
    """The profile and the signature hold words that the person wrote for it."""
    text = forum_page(Members(), "#post-1", "#no-such-row")(PAGE)

    assert "member-1" in text
    assert "Thanks, member-1, and member-1!" in text
    for gone in ("77001", "Real Name", "motto", "Mail me", "Another post"):
        assert gone not in text


def test_an_answer_of_fandom_keeps_the_wanted_posts() -> None:
    """The newest post stays, because the next request needs its number."""
    person = {"id": "88001", "name": "RealName", "badgePermission": ""}
    posts = [
        {"position": number, "createdBy": person, "creatorIp": "1.2.3.4"}
        for number in range(1, 5)
    ]
    answer = json.dumps({"_embedded": {"doc:posts": posts}})

    text = fandom(Members(), positions(2))(answer)

    kept = json.loads(text)["_embedded"]["doc:posts"]
    assert [each["position"] for each in kept] == [2, 4]
    assert kept[0]["createdBy"] == {"id": "1", "name": "member-1"}
    assert "1.2.3.4" not in text


def test_an_answer_of_fandom_can_have_no_posts() -> None:
    """The answer after the newest post is such a one."""
    answer = json.dumps({"_embedded": {}})

    assert json.loads(fandom(Members(), positions(2))(answer)) == {"_embedded": {}}


def test_a_comment_keeps_its_start_and_its_title() -> None:
    """The author gets the same invented name in each revision."""
    content = f"{'word ' * 100}{{{{DISPLAYTITLE:\nA title\n}}}}"
    row = {"user": "RealName", "slots": {"main": {"content": content}}}
    pages = [{"revisions": [row]}, {"revisions": [{"user": "RealName"}]}, {}]
    answer = json.dumps({"query": {"pages": pages}})

    first, second = json.loads(revisions(Members(), 2)(answer))["query"]["pages"]

    text = first["revisions"][0]["slots"]["main"]["content"]
    assert text.endswith("{{DISPLAYTITLE:\nA title\n}}")
    assert len(text) < len(content)
    assert second["revisions"][0]["user"] == first["revisions"][0]["user"] == "member-1"
