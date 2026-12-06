"""The canonical Skill model shared by every target.

Canonical skill layout (in the project root)::

    skills/<skill-name>/SKILL.md

The frontmatter block is a small YAML subset:

    ---
    name: sql-query-reviewer          # required, kebab-case
    description: Review SQL queries... # required; agents trigger on this
    license: MIT                      # optional, defaults to MIT
    version: 1.0.0                    # optional
    tags: [database, sql, review]     # optional
    globs: ["**/*.sql"]               # optional: relevant file patterns
    always: false                     # optional: also ship as an always-on rule
    allowed-tools: [Bash, Read]       # optional: tool allow-list hint
    when-to-use: Run on PRs...        # optional: extra trigger guidance
    ---
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Union

from .frontmatter import split_frontmatter

_NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


@dataclass
class Skill:
    """One canonical skill."""

    name: str
    description: str
    body: str
    frontmatter: Dict[str, object]
    source: Path
    folder: str

    @property
    def license(self) -> str:
        return str(self.frontmatter.get("license", "MIT"))

    @property
    def version(self) -> str:
        return str(self.frontmatter.get("version", "1.0.0"))

    @property
    def tags(self) -> List[str]:
        tags = self.frontmatter.get("tags", [])
        return [str(t) for t in tags] if isinstance(tags, list) else []

    @property
    def globs(self) -> List[str]:
        globs = self.frontmatter.get("globs", [])
        return [str(g) for g in globs] if isinstance(globs, list) else []

    @property
    def always(self) -> bool:
        """True only for an actual boolean true (or the string "true").

        A quoted ``"false"`` must NOT become True via truthiness.
        """
        value = self.frontmatter.get("always", False)
        if isinstance(value, bool):
            return value
        if isinstance(value, str):
            return value.strip().lower() == "true"
        return False

    @property
    def allowed_tools(self) -> List[str]:
        tools = self.frontmatter.get("allowed-tools", [])
        return [str(t) for t in tools] if isinstance(tools, list) else []

    @property
    def when_to_use(self) -> str:
        return str(self.frontmatter.get("when-to-use", ""))


def load_skill(path: Path) -> Skill:
    """Load and validate one skills/<name>/SKILL.md file."""
    text = path.read_text(encoding="utf-8")
    frontmatter, body = split_frontmatter(text)
    folder = path.parent.name
    name = str(frontmatter.get("name", "")).strip()
    description = str(frontmatter.get("description", "")).strip()
    if not name:
        raise ValueError(f"{path}: frontmatter is missing required field 'name'")
    if not _NAME_RE.match(name):
        raise ValueError(
            f"{path}: 'name' must be lowercase kebab-case (got {name!r})"
        )
    if name != folder:
        raise ValueError(
            f"{path}: 'name' ({name!r}) must match the skill folder ({folder!r})"
        )
    if not description:
        raise ValueError(f"{path}: frontmatter is missing required field 'description'")
    if not body.strip():
        raise ValueError(f"{path}: skill body is empty")
    return Skill(
        name=name,
        description=description,
        body=body,
        frontmatter=frontmatter,
        source=path,
        folder=folder,
    )


def discover_skills(root: Path) -> List[Skill]:
    """Find every skills/<name>/SKILL.md under ``root``, sorted by name.

    Raises ValueError on the first invalid skill.
    """
    skills, errors = discover_skills_with_errors(root)
    if errors:
        raise ValueError(errors[0])
    return skills


def discover_skills_with_errors(root: Path):
    """Like :func:`discover_skills` but returns ``(skills, errors)`` and
    keeps the valid skills when some files are broken."""
    skills_dir = root / "skills"
    if not skills_dir.is_dir():
        return [], []
    skills: List[Skill] = []
    errors: List[str] = []
    for path in sorted(skills_dir.glob("*/SKILL.md")):
        try:
            skills.append(load_skill(path))
        except ValueError as exc:
            errors.append(str(exc))
    skills.sort(key=lambda s: s.name)
    return skills, errors


SKILL_TEMPLATE = """---
name: {name}
description: What this skill does and when the agent should use it. Include trigger phrases like "Use when the user asks to ...".
license: MIT
version: 1.0.0
tags: []
globs: []
always: false
allowed-tools: []
when-to-use: ""
---

# {title}

## Purpose

One paragraph: the problem this skill solves.

## When to use

- Concrete trigger conditions the agent can match on.
- File patterns, user intents, or project states.

## Instructions

1. Step-by-step guidance. Be opinionated: say what MUST happen, what NEVER happens.
2. Reference files, commands, and conventions explicitly.

## Output

What the agent should produce or report after following this skill.
"""


def new_skill(name: str, root: Path) -> Path:
    """Scaffold a new canonical skill folder, refusing to overwrite."""
    if not _NAME_RE.match(name):
        raise ValueError(f"skill name must be lowercase kebab-case, got {name!r}")
    folder = root / "skills" / name
    if folder.exists():
        raise FileExistsError(f"{folder} already exists")
    folder.mkdir(parents=True)
    title = name.replace("-", " ").title()
    target = folder / "SKILL.md"
    target.write_text(SKILL_TEMPLATE.format(name=name, title=title), encoding="utf-8")
    return target
