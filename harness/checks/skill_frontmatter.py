"""The frontmatter rule of a skill: valid YAML with the fields of the standard.

The standard is the Agent Skills standard.
"""

lazy from pathlib import Path

import yaml

from harness.models.finding import Finding

# A claude.ai upload refuses a skill with a field that is not in the standard.
FIELDS = frozenset(
    {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
)
DESCRIPTION_LIMIT = 1024
COMPATIBILITY_LIMIT = 500


def frontmatter_text(text: str) -> str | None:
    """Return the text between the first line `---` and the next line `---`."""
    lines = text.splitlines()
    if lines[:1] != ["---"] or "---" not in lines[1:]:
        return None
    return "\n".join(lines[1 : lines.index("---", 1)])


def check_fields(fields: dict[object, object], folder: str) -> list[str]:
    """Return a message for each field of the frontmatter with a problem."""
    messages = [
        f"the field '{field}' is not in the Agent Skills standard"
        for field in sorted(map(str, fields))
        if field not in FIELDS
    ]
    if fields.get("name") != folder:
        messages.append(f"the name must be the name of the folder, '{folder}'")
    description = fields.get("description")
    if not isinstance(description, str) or not description.strip():
        messages.append("the description is missing or empty")
    elif len(description) > DESCRIPTION_LIMIT:
        messages.append(
            f"the description has {len(description)} characters, "
            f"the limit is {DESCRIPTION_LIMIT}"
        )
    compatibility = fields.get("compatibility")
    if isinstance(compatibility, str) and len(compatibility) > COMPATIBILITY_LIMIT:
        messages.append(
            f"the compatibility field has {len(compatibility)} characters, "
            f"the limit is {COMPATIBILITY_LIMIT}"
        )
    return messages


def check_frontmatter(skill: Path) -> list[Finding]:
    """Return a finding for each problem in the frontmatter of `skill`."""
    path = skill / "SKILL.md"
    text = frontmatter_text(path.read_text(encoding="utf-8"))
    if text is None:
        return [Finding(str(path), "no frontmatter between two lines '---'")]
    try:
        fields = yaml.safe_load(text)
    except yaml.YAMLError:
        return [Finding(str(path), "the frontmatter is not valid YAML")]
    if not isinstance(fields, dict):
        return [Finding(str(path), "the frontmatter is not a YAML mapping")]
    return [Finding(str(path), message) for message in check_fields(fields, skill.name)]
