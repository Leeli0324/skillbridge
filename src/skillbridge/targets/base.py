"""Base classes for output targets.

A *target* turns one canonical :class:`~skillbridge.model.Skill` into one
or more native files for a specific agent. Three families:

* ``skill-dir``    — agents with a native ``skills/<name>/SKILL.md`` layout.
                     The canonical file is emitted nearly verbatim.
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
from typing import Dict, List

from ..model import Skill


@dataclass
class OutputFile:
    """One file a target wants to write, relative to the scope root."""

    rel_path: str
    content: str
    merge: bool = False      # insert into existing file via markers


@dataclass
class Target:
    """Subclass and override ``emit`` (and optionally ``label``/``scopes``).

    ``carries`` lists the canonical frontmatter fields this target's
    native format preserves; it powers the loss-aware ``report`` output
    (which fields survive, which are dropped, which mechanism is used).
    """

    id: str = ""
    label: str = ""
    kind: str = "instructions"    # skill-dir | rules | instructions
    scopes: tuple = ("project",)  # which scopes this target supports
    description: str = ""
    carries: tuple = ()           # canonical fields preserved by this target

    def emit(self, skill: Skill, scope: str) -> List[OutputFile]:
        raise NotImplementedError

    def report(self, skill: Skill) -> str:
        carried = [c for c in self.carries if _field_present(skill, c)]
        dropped = [k for k in ("name", "description", "license", "version", "tags",
                               "globs", "always", "allowed-tools", "when-to-use")
                   if _field_present(skill, k) and k not in self.carries]
        return "carries [{}]; drops [{}]".format(
            ", ".join(carried) or "body only",
            ", ".join(dropped) or "—",
        )


def _field_present(skill: Skill, key: str) -> bool:
    if key in ("name", "description"):
        return True
    return key in skill.frontmatter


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
