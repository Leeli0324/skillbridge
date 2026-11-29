"""Shared renderers for the three target families.

Every renderer takes a :class:`~skillbridge.model.Skill` and returns
file *content*; the concrete Target classes decide paths, scopes and
whether content is merged or written verbatim.
"""

from __future__ import annotations

from typing import List, Optional

from ..merge import render_merged_block
from ..model import Skill

CANONICAL_FIELDS = (
    "name",
    "description",
    "license",
    "version",
    "tags",
    "globs",
    "always",
    "allowed-tools",
    "when-to-use",
)


def render_skill_markdown(skill: Skill, fields: Optional[List[str]] = None) -> str:
    """Re-emit the canonical SKILL.md with a (filtered) frontmatter block.

    Output is normalized YAML (single-line scalars) so every agent's
    frontmatter parser — even picky ones — accepts it.
    """
    from ..frontmatter import to_string

    keep = list(fields) if fields is not None else list(CANONICAL_FIELDS)
    lines = ["---"]
    for key in keep:
        if key not in skill.frontmatter:
            continue
        lines.append("{}: {}".format(key, to_string(skill.frontmatter[key])))
    lines.append("---")
    lines.append("")
    lines.append(skill.body.strip())
    lines.append("")
    return "\n".join(lines)


def _title(skill: Skill) -> str:
    return skill.name.replace("-", " ").title()


def auto_header(skill: Skill) -> str:
    """Return a generated title header, or '' when the body already
    starts with its own ``#`` heading (avoid duplicate titles)."""
    first_line = skill.body.lstrip().splitlines()
    if first_line and first_line[0].startswith("#"):
        return ""
    return "# {}".format(_title(skill))


def render_rules_file(
    skill: Skill,
    extra_frontmatter: Optional[dict] = None,
    header: Optional[str] = None,
    include_version: bool = True,
) -> str:
    """Render the common rules-file shape (Cursor .mdc style):

        ---
        description: <skill description>
        globs: <comma/brace list or *>
        version: <skill version>
        alwaysApply: <bool>
        ---
        <body>
    """
    lines = ["---"]
    lines.append("description: {}".format(skill.description))
    globs = skill.globs or ["**/*"]
    lines.append("globs: {}".format(_format_globs(globs)))
    if include_version:
        lines.append("version: {}".format(skill.version))
    lines.append("alwaysApply: {}".format("true" if skill.always else "false"))
    for key, value in (extra_frontmatter or {}).items():
        lines.append("{}: {}".format(key, value))
    lines.append("---")
    lines.append("")
    if header is None:
        header = auto_header(skill)
    if header:
        lines.append(header)
        lines.append("")
    lines.append(skill.body.strip())
    lines.append("")
    return "\n".join(lines)


def render_instructions_block(skill: Skill, heading: str = "Skill: {name}") -> str:
    """Render a marker-delimited section for merged instruction files."""
    return render_merged_block(
        skill, heading=heading.format(name=skill.name.replace("-", " ").title())
    )


def _format_globs(globs: List[str]) -> str:
    if not globs:
        return "**/*"
    if len(globs) == 1:
        return globs[0]
    # Cursor-style brace expansion keeps a single-line value.
    return "{" + ",".join(globs) + "}"
