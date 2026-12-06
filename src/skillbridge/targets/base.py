"""Base classes for output targets.

A *target* turns one canonical :class:`~skillbridge.model.Skill` into one
or more native files for a specific agent. Three families:

* ``skill-dir``    — agents with a native ``skills/<name>/SKILL.md`` layout.
                     The canonical file is emitted nearly verbatim, and
                     sidecar files (``scripts/``, ``references/``,
                     ``assets/``...) are copied alongside it.
* ``rules``        — agents that keep one small file per rule (``*.mdc``,
                     ``*.md``) with their own frontmatter schema.
* ``instructions`` — agents that read one merged context file
                     (``copilot-instructions.md``, ``JULES.md``, ...).
                     Skills are appended as marker-delimited sections so
                     re-running the sync is idempotent.

``emit`` receives the requested ``scope`` ("project" or "user") because
each agent has different conventions for where skills live at each level
(e.g. ``.claude/skills/`` vs ``~/.claude/skills/``).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional

from ..model import Skill


@dataclass
class OutputFile:
    """One file a target wants to write, relative to the scope root.

    Either ``content`` (text) or ``source`` (a path whose bytes are
    copied verbatim — used for sidecar files) is set.
    """

    rel_path: str
    content: str = ""
    merge: bool = False      # insert into existing file via markers
    source: Optional[Path] = None  # copy bytes from here instead of content


@dataclass
class Target:
    """Subclass and override ``emit`` (and optionally ``label``/``scopes``).

    ``carries`` lists the canonical frontmatter fields this target's
    native format preserves; it powers the loss-aware ``report`` output
    (which fields survive, which are dropped, which mechanism is used).
    Keep ``carries`` in sync with what ``emit`` actually writes — it is
    the single source of truth for the report.
    """

    id: str = ""
    label: str = ""
    kind: str = "instructions"    # skill-dir | rules | instructions
    scopes: tuple = ("project",)  # which scopes this target supports
    description: str = ""
    carries: tuple = ()           # canonical fields preserved by this target

    def emit(self, skill: Skill, scope: str) -> List[OutputFile]:
        raise NotImplementedError

    def merged_path(self, scope: str) -> Optional[str]:
        """Path of this target's merged context file, if any.

        Used by ``clean`` to locate files without probing with a dummy
        skill (which would be fragile for empty descriptions/bodies).
        """
        return None

    def report(self, skill: Skill) -> str:
        carried = [c for c in self.carries if _field_present(skill, c)]
        dropped = [k for k in ("name", "description", "license", "version", "tags",
                               "globs", "always", "allowed-tools", "when-to-use")
                   if _field_present(skill, k) and k not in self.carries]
        extras = []
        if self.kind != "skill-dir" and _has_sidecars(skill):
            extras.append("sidecar files (scripts/references/assets)")
        text = "carries [{}]; drops [{}]".format(
            ", ".join(carried) or "body only",
            ", ".join(dropped) or "—",
        )
        if extras:
            text += "; also drops {}".format(", ".join(extras))
        return text


def _field_present(skill: Skill, key: str) -> bool:
    if key in ("name", "description"):
        return True
    return key in skill.frontmatter


def _has_sidecars(skill: Skill) -> bool:
    if not skill.source or not skill.source.parent.is_dir():
        return False
    for path in skill.source.parent.rglob("*"):
        if path.is_file() and path.name != "SKILL.md":
            return True
    return False


@dataclass
class TargetRegistry:
    targets: Dict[str, Target] = field(default_factory=dict)

    def register(self, target: Target) -> None:
        self.targets[target.id] = target

    def all(self) -> List[Target]:
        return sorted(self.targets.values(), key=lambda t: t.id)

    def get(self, target_id: str) -> Target:
        if target_id not in self.targets:
            raise KeyError(
                "unknown target {!r}; run `skillbridge list` for supported agents".format(
                    target_id
                )
            )
        return self.targets[target_id]
