"""The rule of the `harness skill` command for paths in code spans.

The Markdown link check does not see a path in a code span, so this rule checks it.
"""

from pathlib import Path

from tests.harness.skill_folder import BODY, make_skill, run_skill


def write_reference(skill: Path, text: str) -> Path:
    """Write `text` as the reference file `sources/web.md` of `skill`."""
    path = skill / "sources" / "web.md"
    path.write_text(text, "utf-8")
    return path


def test_each_path_that_exists_passes(tmp_path: Path) -> None:
    """A file, a folder with a final slash, and a file that is not written yet pass.

    A code span that is not a path in the skill folder is not checked.
    """
    body = BODY.replace(
        "| The web | `sources/web.md` |\n",
        "| The web | `sources/web.md` |\n| Japan | `regions/japan.md` |\n",
    )
    skill = make_skill(tmp_path, body=body)
    (skill / "toolkit" / "src").mkdir(parents=True)
    (skill / "toolkit" / "README.md").write_text("# Toolkit\n", "utf-8")
    write_reference(
        skill,
        "# The web\n\n"
        "Read `toolkit/README.md`, `toolkit/src/`, `toolkit/src` and `sources/`.\n"
        "Read `regions/japan.md` later.\n"
        "Not paths: `INVESTIGATION.md`, `files/`, `contacts/<slug>.md`, `lmt search`,\n"
        "`toolkit[torrent]`, `https://example.org/a`, `~/.bashrc`, `sources/a b.md`.\n",
    )

    assert run_skill(skill, "regions/japan.md") == (0, "")


def test_each_path_that_does_not_exist_fails(tmp_path: Path) -> None:
    """A path with a final slash must be a folder.

    The findings are in the order of the file, then of the line.
    """
    skill = make_skill(tmp_path, body=BODY + "\nSee `media/film.md`.\n")
    reference = write_reference(
        skill,
        "# The web\n\n"
        "Read `sources/old.md` and `toolkit/missing.py`.\n"
        "The file ``sources/web.md/`` is not a folder.\n",
    )
    skill_md = skill / "SKILL.md"

    assert run_skill(skill) == (
        1,
        (
            f"{skill_md}:18: names `media/film.md`, which does not exist\n"
            f"{reference}:3: names `sources/old.md`, which does not exist\n"
            f"{reference}:3: names `toolkit/missing.py`, which does not exist\n"
            f"{reference}:4: names `sources/web.md/`, which does not exist\n"
        ),
    )


def test_a_path_in_a_fenced_code_block_is_not_checked(tmp_path: Path) -> None:
    """A fence ends only at a fence of the same character that is not shorter."""
    skill = make_skill(tmp_path)
    reference = write_reference(
        skill,
        "```bash\n"
        "echo `sources/one.md`\n"
        "~~~\n"
        "echo `sources/two.md`\n"
        "```\n"
        "~~~~\n"
        "`sources/three.md`\n"
        "~~~~~\n"
        "After the blocks, `sources/gone.md`.\n",
    )

    assert run_skill(skill) == (
        1,
        f"{reference}:9: names `sources/gone.md`, which does not exist\n",
    )
