"""The routing table rule of the `harness skill` command."""

from pathlib import Path

from tests.harness.skill_folder import BODY, make_skill, run_skill


def write(path: Path, text: str = "# Reference\n") -> Path:
    """Write `text` to `path`, and make its folders."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, "utf-8")
    return path


def test_a_skill_md_with_no_routing_section_fails(tmp_path: Path) -> None:
    """A table in another section is not the routing table."""
    skill = make_skill(tmp_path, body=BODY.replace("## Where to read", "## Sources"))

    assert run_skill(skill) == (
        1,
        f"{skill / 'SKILL.md'}: SKILL.md has no section '## Where to read'\n",
    )


def test_the_routing_section_can_end_at_the_end_of_the_file(tmp_path: Path) -> None:
    """The routing section can be the last section of SKILL.md."""
    skill = make_skill(tmp_path, body=BODY[: BODY.index("## Records")])

    assert run_skill(skill) == (0, "")


def test_only_the_tables_of_the_routing_section_are_the_routing_table(
    tmp_path: Path,
) -> None:
    """The section ends at the next level 2 heading, and not at a level 3 heading.

    A code span that is not a reference path is not a row entry.
    """
    write(tmp_path / "search" / "media" / "film.md")
    write(tmp_path / "search" / "regions" / "japan.md")
    body = (
        "\n## Where to read\n\n"
        "| `sources/web.md` | `lmt search` | `sources` |\n"
        "\n### Media\n\n"
        "| `media/film.md` |\n"
        "\n## Lens 1\n\n"
        "| `sources/web.md` | `regions/japan.md` |\n"
    )
    skill = make_skill(tmp_path, body=body)

    assert run_skill(skill) == (
        1,
        (
            f"{skill / 'regions' / 'japan.md'}: "
            "a reference file that the routing table does not name\n"
        ),
    )


def test_a_reference_file_in_more_than_one_row_fails(tmp_path: Path) -> None:
    """A row that names a file two times is one row."""
    body = BODY.replace(
        "| The web | `sources/web.md` |\n",
        "| The web | `sources/web.md` |\n"
        "| Old sites | `sources/web.md` |\n"
        "| Search | `sources/web.md`, then `sources/web.md` |\n",
    )
    skill = make_skill(tmp_path, body=body)

    assert run_skill(skill) == (
        1,
        f"{skill / 'sources' / 'web.md'}: named in 3 rows of the routing table\n",
    )


def test_a_file_in_the_table_must_exist_or_be_not_written_yet(tmp_path: Path) -> None:
    """A file in the list of files that are not written yet can be missing.

    The path rule also finds the missing file, because a code span names it.
    """
    body = BODY.replace(
        "| The web | `sources/web.md` |\n",
        "| The web | `sources/web.md` |\n"
        "| Wikis | `sources/wikis.md` |\n"
        "| Japan | `regions/japan.md` |\n",
    )
    skill = make_skill(tmp_path, body=body)

    assert run_skill(skill, "regions/japan.md") == (
        1,
        (
            f"{skill / 'sources' / 'wikis.md'}: "
            "in the routing table, but the file does not exist\n"
            f"{skill / 'SKILL.md'}:13: names `sources/wikis.md`, which does not exist\n"
        ),
    )


def test_the_list_of_files_that_are_not_written_yet_must_be_correct(
    tmp_path: Path,
) -> None:
    """A file in the list must not exist, and the routing table must name it."""
    skill = make_skill(tmp_path)

    assert run_skill(skill, "sources/web.md", "media/print.md") == (
        1,
        (
            f"{skill / 'sources' / 'web.md'}: "
            "exists, so remove it from the list of files that are not written yet\n"
            f"{skill / 'media' / 'print.md'}: "
            "in the list of files that are not written yet, "
            "but not in the routing table\n"
        ),
    )


def test_each_reference_file_that_the_table_does_not_name_fails(
    tmp_path: Path,
) -> None:
    """A Markdown file at any depth of a reference folder is a reference file.

    A file of another type, and a file in another folder, is not.
    """
    skill = make_skill(tmp_path)
    write(skill / "techniques" / "hoaxes.md")
    write(skill / "sources" / "logo.png")
    write(skill / "toolkit" / "README.md")

    assert run_skill(skill) == (
        1,
        (
            f"{skill / 'techniques' / 'hoaxes.md'}: "
            "a reference file that the routing table does not name\n"
        ),
    )


def test_a_reference_file_in_a_deeper_folder_fails(tmp_path: Path) -> None:
    """A reference file is directly in its reference folder.

    The routing table cannot name a path with more folders.
    """
    skill = make_skill(tmp_path)
    write(skill / "media" / "film" / "tv.md")

    assert run_skill(skill) == (
        1,
        (
            f"{skill / 'media' / 'film' / 'tv.md'}: "
            "a reference file must be directly in its reference folder\n"
        ),
    )
