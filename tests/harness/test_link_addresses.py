"""The web addresses that the `harness links` command finds in a skill."""

import json
from pathlib import Path

import click
import httpx
import pytest

from tests.harness.fake_sites import FakeSites, links, states, write

ANSWERS = ("answers", "200")
NO_VALUE = ("not checked", "it has a placeholder")


@pytest.fixture(autouse=True)
def _each_site_answers(sites: FakeSites) -> None:
    """Give each address the status 200."""
    sites.other = httpx.Response(200)


def requested(skill: Path, text: str) -> dict[str, tuple[str, str]]:
    """Write `text` as a file of the skill, and give the state of each address."""
    write(skill, "sources/web.md", text)
    return states(skill)


def block(*lines: str) -> str:
    """Make a fenced code block."""
    return "\n".join(["```bash", *lines, "```", ""])


def test_an_address_in_each_form_of_the_text_is_found(tmp_path: Path) -> None:
    """A mark of Markdown or of a sentence is not a part of the address."""
    text = (
        "# Web\n\n"
        "Read https://a.fake.net/plain. Then https://a.fake.net/more, too.\n"
        "Read <https://a.fake.net/angle> and [it](https://a.fake.net/link).\n"
        "A film: [it](https://a.fake.net/wiki/It_(film)).\n\n"
        "| Site | Address |\n| --- | --- |\n"
        "| A | `https://a.fake.net/cell` |\n"
        "| B | https://a.fake.net/bare|\n\n"
        "Read **https://a.fake.net/strong** and “https://a.fake.net/quote”.\n"
        "Read HTTPS://a.fake.net/capitals.\n"
        "Give the address without `http://` and `www.`.\n"
    )

    assert requested(tmp_path / "search", text) == dict.fromkeys(
        (
            f"https://a.fake.net/{path}"
            for path in (
                "plain",
                "more",
                "angle",
                "link",
                "wiki/It_(film)",
                "cell",
                "bare",
                "strong",
                "quote",
            )
        ),
        ANSWERS,
    ) | {"HTTPS://a.fake.net/capitals": ANSWERS}


def test_a_host_name_in_a_code_span_is_an_address(tmp_path: Path) -> None:
    """The request goes to `http://`, as curl and a browser do for such a name.

    A name with an ending that no list has can be an address, so the report has it.
    """
    text = (
        "Read `a.fake.net`, `b.fake.net/lost/` and `ruffle.rs`.\n"
        "Read `Tapes.fake.net` and `c.fake.net:8080/x`.\n"
        "Not addresses: `robots.txt`, `search-log.md`, `forum.php?t=1`, `lmt doctor`,\n"
        "`site:a.fake.net`, `rec.arts.tv`, `alt.tv.simpsons`, `INVESTIGATION.md`.\n"
        "The folder `<identifier>.thumbs/`.\n"
        "A name of an item: `usenet-rec.arts`.\n"
    )

    assert requested(tmp_path / "search", text) == {
        "http://a.fake.net": ANSWERS,
        "http://b.fake.net/lost/": ANSWERS,
        "http://ruffle.rs": ANSWERS,
        "http://Tapes.fake.net": ANSWERS,
        "http://c.fake.net:8080/x": ANSWERS,
        "http://usenet-rec.arts": (
            "not checked",
            "`.arts` is not an ending of a host name that the check knows",
        ),
    }


@pytest.mark.parametrize(
    "address",
    [
        "https://a.fake.net/watch?v=<id>",
        "https://<name>.fake.net/api.php",
        "https://a.fake.net<href>",
        "https://a.fake.net/search?url=<image URL>",
        "https://a.fake.net/{id}",
        "https://a.fake.net/$ID",
        "https://a.fake.net/c/...",
        "https://a.fake.net/{video-id}",
        "https://a.fake.net/[id]",
        "https://a.fake.net/%s",
        "https://*.fake.net/",
    ],
)
def test_an_address_with_a_placeholder_is_not_checked(
    sites: FakeSites, tmp_path: Path, address: str
) -> None:
    """The check does not make a value, in the text and in a program line."""
    text = f"Read `{address}`.\n\n{block(f'yt-dlp "{address}"')}"

    assert requested(tmp_path / "search", text) == {address: NO_VALUE}
    assert sites.requests == []


def test_a_host_name_with_a_placeholder_is_not_checked(tmp_path: Path) -> None:
    """The report shows it as the skill writes it."""
    text = "Read `a.fake.net/thread/<number>/<words>` or `<forum>.fake.net/x`.\n"

    assert requested(tmp_path / "search", text) == {
        "http://a.fake.net/thread/<number>/<words>": NO_VALUE,
        "http://<forum>.fake.net/x": NO_VALUE,
    }


def test_an_address_that_is_alone_in_a_code_block_is_complete(tmp_path: Path) -> None:
    """The mark `&` ends a command only in a shell line."""
    text = "```text\nhttps://a.fake.net/s?a=b&url=<image URL>\n```\n"

    assert requested(tmp_path / "search", text) == {
        "https://a.fake.net/s?a=b&url=<image URL>": NO_VALUE
    }


def test_an_address_that_is_only_an_example_is_not_checked(tmp_path: Path) -> None:
    """The names `example.com`, `example.org` and `example.net` belong to nobody."""
    text = "Write [url=https://b.fake.net/web/2003/example.com/a.html]it[/url].\n"

    assert requested(tmp_path / "search", text) == {
        "https://b.fake.net/web/2003/example.com/a.html": (
            "not checked",
            "it is only an example",
        )
    }


def test_an_ftp_address_is_not_checked(sites: FakeSites, tmp_path: Path) -> None:
    """The check sends only HTTP requests."""
    text = block('curl -s --list-only "ftp://ftp.fake.net/gnu/"')

    assert requested(tmp_path / "search", text) == {
        "ftp://ftp.fake.net/gnu/": ("not checked", "it is not HTTP")
    }
    assert sites.requests == []


def test_the_target_of_an_archive_command_is_not_checked(tmp_path: Path) -> None:
    """The agent asks an archive for that address, and it does not call the site."""
    text = "Run `lmt archive list https://a.fake.net/old --json`.\n\n" + block(
        'lmt archive get "https://a.fake.net/older"',
        'lmt captions "https://a.fake.net/video"',
    )
    archived = ("not checked", "a command reads it from an archive")

    assert requested(tmp_path / "search", text) == {
        "https://a.fake.net/old": archived,
        "https://a.fake.net/older": archived,
        "https://a.fake.net/video": ANSWERS,
    }


def test_an_address_that_one_place_can_check_is_checked(tmp_path: Path) -> None:
    """The same address can be the target of an archive command in another place."""
    skill = tmp_path / "search"
    write(skill, "SKILL.md", "`lmt archive changes https://a.fake.net/x`\n")
    write(skill, "sources/web.md", "Read `https://a.fake.net/x`.\n")

    assert states(skill) == {"https://a.fake.net/x": ANSWERS}


def test_the_group_comes_from_each_place(tmp_path: Path) -> None:
    """A `curl` line in a sentence is also a line of a program."""
    skill = tmp_path / "search"
    write(
        skill,
        "SKILL.md",
        "Read `https://a.fake.net/x`.\n"
        "Run `curl -s https://a.fake.net/x | jq .`.\n\n"
        + block("yt-dlp https://a.fake.net/x")
        + "1. A list:\n\n    ```bash\n    curl https://a.fake.net/x\n    ```\n",
    )
    output = tmp_path / "links.json"

    links(skill, "--json", output)

    (row,) = json.loads(output.read_text(encoding="utf-8"))["addresses"]
    assert [(place["line"], place["group"]) for place in row["places"]] == [
        (1, "text"),
        (2, "program"),
        (5, "program"),
        (10, "program"),
    ]


def test_a_skill_with_no_address_passes(tmp_path: Path) -> None:
    """The table is empty, and the counts are zero."""
    write(tmp_path / "search", "SKILL.md", "# Search\n")

    result = links(tmp_path / "search")

    assert result.exit_code == 0
    assert result.output == (
        "\ngone: 0, error: 0, refused: 0, not checked: 0, answers: 0\n"
    )


def test_an_option_limits_the_run_to_a_file_or_a_folder(
    sites: FakeSites, tmp_path: Path
) -> None:
    """The path is relative to the skill folder."""
    skill = tmp_path / "search"
    for name in ("SKILL.md", "media/tv.md", "sources/one.md", "sources/two.md"):
        write(skill, name, f"Read `https://a.fake.net/{name}`.\n")

    links(skill, "--only", "sources/one.md")
    assert sites.urls == ["https://a.fake.net/sources/one.md"]

    sites.requests.clear()
    links(skill, "--only", "sources")
    assert sites.urls == [
        "https://a.fake.net/sources/one.md",
        "https://a.fake.net/sources/two.md",
    ]


def test_a_limit_that_names_no_markdown_file_is_a_usage_error(tmp_path: Path) -> None:
    """A wrong path must not look like a check with no problem."""
    write(tmp_path / "search", "SKILL.md", "# Search\n")
    (tmp_path / "search" / "sources").mkdir()

    outside = write(tmp_path / "other", "notes.md", "# Notes\n")

    for path in ("sources", "sources/gone.md", str(outside), "../other/notes.md"):
        result = links(tmp_path / "search", "--only", path)
        assert result.exit_code == click.UsageError.exit_code
        assert "no Markdown file" in result.output


def test_a_report_file_in_a_folder_that_does_not_exist_is_a_usage_error(
    sites: FakeSites, tmp_path: Path
) -> None:
    """The command stops before the requests, so no run is lost."""
    write(tmp_path / "search", "SKILL.md", "Read `https://a.fake.net/x`.\n")

    result = links(tmp_path / "search", "--json", tmp_path / "gone" / "links.json")

    assert result.exit_code == click.UsageError.exit_code
    assert sites.requests == []
