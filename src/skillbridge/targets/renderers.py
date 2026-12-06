"""Shared renderers for the three target families.

Every renderer takes a :class:`~skillbridge.model.Skill` and returns
file *content*; the concrete Target classes decide paths, scopes and
whether content is merged or written verbatim.

YAML contract (enforced by tests): every rendered frontmatter block
must parse with a real YAML parser. Scalars go through
:func:`skillbridge.frontmatter.yaml_scalar`, and glob lists are always
emitted as a quoted YAML list.
"""

from __future__ import annotations

from typing import List, Optional

from ..frontmatter import to_string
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


def yaml_kv(key: str, value) -> str:
    """One ``key: value`` frontmatter line with a YAML-safe scalar."""
    return "{}: {}".format(key, to_string(value))


def yaml_list(items: List[str]) -> str:
    """A YAML flow list with every item single-quoted.

    Forced quoting keeps flow lists safe for items containing commas,
    brackets or leading ``*`` (glob patterns), which would otherwise
    split the list or be parsed as an alias.
    """
    quoted = ["'" + str(i).replace("'", "''") + "'" for i in items]
    return "[" + ", ".join(quoted) + "]"


def _title(skill: Skill) -> str:
    return skill.name.replace("-", " ").title()


def auto_header(skill: Skill) -> str:
    """Return a generated title header, or '' when the body already
    starts with its own ``#`` heading (avoid duplicate titles)."""
    first_line = skill.body.lstrip().splitlines()
    if first_line and first_line[0].startswith("#"):
        return ""
    return "# {}".format(_title(skill))


def render_skill_markdown(
    skill: Skill, fields: Optional[List[str]] = None, field_map: Optional[dict] = None
) -> str:
    """Re-emit the canonical SKILL.md with a (filtered) frontmatter block.

    ``fields`` lists canonical keys to emit; ``field_map`` renames
    canonical keys to the agent's native key (e.g. ``when-to-use`` →
    ``when_to_use``, ``globs`` → ``paths``). Output is normalized,
    YAML-valid single-line scalars.
    """
    keep = list(fields) if fields is not None else list(CANONICAL_FIELDS)
    rename = field_map or {}
    lines = ["---"]
    for key in keep:
        if key not in skill.frontmatter:
            continue
        native = rename.get(key, key)
        lines.append(yaml_kv(native, skill.frontmatter[key]))
    lines.append("---")
    lines.append("")
    lines.append(skill.body.strip())
    lines.append("")
    return "\n".join(lines)


def render_rules_file(
    skill: Skill,
    extra_frontmatter: Optional[dict] = None,
    header: Optional[str] = None,
    include_version: Optional[bool] = None,
) -> str:
    """Render the common rules-file shape (Cursor .mdc style):

        ---
        description: <skill description>
        globs: ["**/*.sql"]        # only when the skill declares globs
        version: <skill version>   # when requested
        alwaysApply: <bool>
        ---
        <body>

    ``include_version`` defaults to True; callers pass False for agents
    whose schema has no version field (Cursor).
    """
    if include_version is None:
        include_version = True
    lines = ["---"]
    lines.append(yaml_kv("description", skill.description))
    if skill.globs:
        lines.append("globs: " + _format_globs(skill.globs))
    if include_version:
        lines.append(yaml_kv("version", skill.version))
    lines.append(yaml_kv("alwaysApply", skill.always))
    for key, value in (extra_frontmatter or {}).items():
        lines.append(yaml_kv(key, value))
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


def render_plain_rule(skill: Skill) -> str:
    """Plain-markdown rule for agents whose rules have no frontmatter
    (Roo Code, Kilo Code, Amazon Q, Qwen...). The description is kept
    as a leading blockquote so nothing is silently lost."""
    lines = []
    if skill.description.strip():
        lines.append("> {}".format(" ".join(skill.description.split())))
        lines.append("")
    lines.append(skill.body.strip())
    lines.append("")
    return "\n".join(lines)


def render_instructions_block(skill: Skill, heading: str = "Skill: {name}") -> str:
    """Render a marker-delimited section for merged files."""
    return render_merged_block(
        skill, heading=heading.format(name=skill.name.replace("-", " ").title())
    )


def _format_globs(globs: List[str]) -> str:
    """Globs as a quoted YAML list — never brace-expansion (that is a
    flow mapping in YAML) and never a bare ``*.sql`` (that is an alias)."""
    return yaml_list(globs)
