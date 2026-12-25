"""The text and the links of an HTML page."""

import time

import pytest
from bs4 import BeautifulSoup
from lost_media_toolkit.services import html_page, html_text

MOST_SECONDS = 5
XML = '<?xml version="1.0"?>'


@pytest.mark.parametrize(
    ("markup", "text"),
    [
        ("Happy <b>Days</b>, <i>mo</i>re!", "Happy Days, more!"),
        ("Produced\nby\n  your pal", "Produced by your pal"),
        ("one<br>two<p>three<p>four<li>five", "one\ntwo\nthree\nfour\nfive"),
        ("<div>a</div>b", "a\nb"),
        ("<pre>line 1\nline <b>2</b></pre>", "line 1\nline 2"),
        ("a<!-- hidden -->b", "ab"),
        ("a<script>var b;</script>c", "ac"),
        ("<noscript>Get the player</noscript>", "Get the player"),
        ("<pre>a\rb\r\nc</pre>", "a\nb\nc"),
        ("one</br>two</BR >three", "one\ntwo\nthree"),
    ],
)
def test_the_lines_are_the_lines_of_a_browser(markup: str, text: str) -> None:
    """A search for a phrase finds it, also with markup in the phrase."""
    assert html_page.read(markup).text == text


def test_a_row_of_a_table_is_one_line() -> None:
    """The title of an episode stays with its date."""
    rows = "<tr><th>Title<th>Date</tr><tr><td>Pilot</td><td></td><td>1987</td></tr>"

    page = html_page.read(f"<table>\n{rows}\n</table>")

    assert page.text == "Title\tDate\nPilot\t1987"


@pytest.mark.parametrize(
    ("alt", "text"),
    [
        ("Lost  Kids Shows", "[Lost Kids Shows] here"),
        ("[new]", "[new] here"),
        ("", "here"),
        ("*", "here"),
    ],
)
def test_the_name_of_a_picture_is_in_the_text(alt: str, text: str) -> None:
    """Many old pages have their headings and their menu in pictures."""
    assert html_page.read(f'<img alt="{alt}">here').text == text


def test_the_text_for_a_browser_with_no_frames_has_no_markup() -> None:
    """Some versions of the parser give the content of `noframes` as raw text."""
    page = html_page.read(
        "<title>The Lineup</title><frameset><frame name=main src=lineup.html>"
        "<frame src=lineup.html><noframes><body>You &amp; I: "
        "<a href=no.html>click here.</a></noframes></frameset>"
        "<iframe src=ad.html></iframe>"
    )

    assert page.title == "The Lineup"
    assert page.text == "You & I: click here."
    assert page.links == {
        "lineup.html": "main",
        "no.html": "click here.",
        "ad.html": "",
    }
    assert page.frames == ["lineup.html", "ad.html"]


def test_each_link_has_its_name() -> None:
    """The name is the text, the name of the picture or the title of the link."""
    page = html_page.read(
        "<a href=a><!-- 1 --><b>The</b> pilot</a><a href=b><img alt=Reel></a>"
        "<map><area href=c alt=Clips></map><a href=d title=Tapes></a>"
        "<a href=e>one<a href=f>two</a><a name=top>x</a><a href='javascript:go()'>y</a>"
        "<a href=a>again</a>",
        "http://a.com/x/",
    )

    assert page.links == {
        "http://a.com/x/a": "The pilot",
        "http://a.com/x/b": "Reel",
        "http://a.com/x/c": "Clips",
        "http://a.com/x/d": "Tapes",
        "http://a.com/x/e": "one",
        "http://a.com/x/f": "two",
    }


@pytest.mark.parametrize(
    ("markup", "links"),
    [
        (
            '<META HTTP-EQUIV="Refresh" CONTENT="0;URL=jp/index.html">',
            ["jp/index.html"],
        ),
        ("<meta http-equiv=refresh content=\"5; url='new.html'\">", ["new.html"]),
        ("<meta http-equiv=refresh content=300>", []),
        ("<meta name=refresh content='0;url=x'>", []),
    ],
)
def test_a_refresh_to_another_page_is_a_link(markup: str, links: list[str]) -> None:
    """The first page of an old site can have no other content."""
    assert list(html_page.read(markup).links) == links


def test_a_page_with_thousands_of_open_elements_gives_its_text() -> None:
    """Broken HTML must not reach the limit of the depth of calls."""
    depth = 5000

    page = html_page.read("<font><a href=x>tape " * depth)

    assert page.text.count("tape") == depth


def test_a_title_with_no_end_tag_does_not_hide_the_page() -> None:
    """The parser gives the rest of the page as the title."""
    body = "<h1>Head</h1><a href=b.html>next</a>" + "<p>A lost tape</p>" * 50

    page = html_page.read(f"<title>My page<body>{body}")

    assert page.title == ""
    assert page.text.startswith("My page\nHead\nnext\nA lost tape")
    assert page.links == {"b.html": "next"}


def test_an_open_title_does_not_hide_the_frames_of_a_short_page() -> None:
    """The title of a picture in the page is also not the title of the page."""
    markup = "<title>Index<frameset><frame src=menu.html></frameset>"

    assert html_page.read(markup).frames == ["menu.html"]
    assert html_page.read(f"{markup}<svg><title>Icon</title>").frames == ["menu.html"]


def test_an_open_title_does_not_change_an_escaped_tag() -> None:
    """The tag is text of the page, and not markup."""
    page = html_page.read("<title>Help<p>Use &lt;style&gt; here.<p>Last line")

    assert page.text == "Help\nUse <style> here.\nLast line"


def test_a_long_title_is_cut() -> None:
    """The title has an end tag, so it is still the title."""
    page = html_page.read(f"<title>{'word ' * 200}</title><p>text")

    assert page.title == ("word " * 100)
    assert page.text == "text"


@pytest.mark.parametrize(
    ("title", "shown"),
    [
        ("\x1b[31mred\x07", "[31mred"),
        ("one\x07two", "one two"),
        ("abc\u202etxt", "abc txt"),
        ("\u0645\u06cc\u200c\u062e", "\u0645\u06cc\u200c\u062e"),
    ],
)
def test_a_title_has_no_control_character(title: str, shown: str) -> None:
    """The title goes to a terminal. A joiner of Persian is a part of the word."""
    assert html_page.read(f"<title>{title}</title>").title == shown


@pytest.mark.filterwarnings("error")
@pytest.mark.parametrize("form", ["{}", "<noframes>{}</noframes>", XML + "{}"])
def test_a_text_that_is_only_an_address_gives_no_warning(form: str) -> None:
    """The parser warns about it, because a program can give an address by error."""
    address = "http://example.com/index.html"

    assert html_page.read(form.format(address)).text == address


def test_a_link_with_no_end_tag_has_only_its_own_name() -> None:
    """Each link holds the rest of the page, and the names need only a short time."""
    links = "".join(f"<a href={number}>Part {number}<br>" for number in range(5000))

    page = html_page.read(links)

    assert page.links["0"] == "Part 0"
    assert page.links["4999"] == "Part 4999"


def test_a_frame_in_the_text_for_an_old_browser_has_no_markup() -> None:
    """The parser gives the content of each of these elements as one text."""
    inside = "<iframe src=x><b>z</b></iframe><noembed>no <a href=q>p</a></noembed>"

    page = html_page.read(f"<noframes><body>a{inside}</body></noframes>")

    assert page.text == "a\nz\nno p"
    assert "q" in page.links


@pytest.mark.parametrize("address", ["about:blank", "data:text/html;base64,PGI+"])
def test_an_address_that_is_no_other_page_is_no_link(address: str) -> None:
    """No archive has a capture of it."""
    page = html_page.read(f'<iframe src="{address}"></iframe><a href="{address}">x</a>')

    assert (page.links, page.frames) == ({}, [])


def test_a_refresh_with_many_spaces_needs_little_time() -> None:
    """A page of a stranger must not stop the command."""
    start = time.monotonic()

    html_page.read(f'<meta http-equiv="refresh" content="{" " * 200_000}">')

    assert time.monotonic() - start < MOST_SECONDS


def test_the_text_of_an_element_has_at_most_one_empty_line() -> None:
    """A phrase stays on one line, and a cell stays apart from the next one."""
    table = "<table><tr><td>1998</td><td>Pilot</td></tr></table>"
    post = f"<div>a lost\nepisode<h4>Head</h4><p>x</p>{table}<img alt='smile'></div>"

    text = html_text.text_of(BeautifulSoup(post, "html.parser"))

    assert text == "a lost episode\nHead\n\nx\n\n1998\tPilot"


def test_the_text_of_a_post_with_many_lines_needs_little_time() -> None:
    """The time does not grow with the square of the length."""
    soup = BeautifulSoup("<p>x</p>" * 20_000, "html.parser")
    start = time.monotonic()

    html_text.text_of(soup)

    assert time.monotonic() - start < MOST_SECONDS


def test_the_links_of_a_page() -> None:
    """A frame, a player, an audio and a video are links, and a picture is not."""
    page = """
        <base href="/base/"><a href="one#part">1</a><a name="no">2</a>
        <map><area href="//b.com/map"></map><iframe src="frame"></iframe>
        <object data="o.swf"><param name="Movie" value="m.swf">
        <param name="quality" value="high"><embed src="e.swf"></object>
        <audio src="a.mp3"></audio><video><source src="v.mp4"></video>
        <img src="i.gif"><script src="s.js"></script>
        <a href="javascript:void(0)">3</a><a href="JavaScript:x()">3</a>
        <a href="http://[bad">4</a><a href="">5</a>
    """

    found = set(html_page.read(page, "http://a.com/x/y").links)

    assert found == {
        "http://a.com/base/",
        "http://a.com/base/one",
        "http://b.com/map",
        "http://a.com/base/frame",
        "http://a.com/base/o.swf",
        "http://a.com/base/m.swf",
        "http://a.com/base/e.swf",
        "http://a.com/base/a.mp3",
        "http://a.com/base/v.mp4",
    }


def test_the_links_of_a_page_with_no_base_or_a_bad_one() -> None:
    """The address of the page is then the start of each link."""
    assert set(html_page.read("<a href=b>", "http://a.com/x/").links) == {
        "http://a.com/x/b"
    }
    bad = "<base href='http://[bad'><a href=b>"
    assert set(html_page.read(bad, "http://a.com/x/").links) == {"http://a.com/x/b"}
