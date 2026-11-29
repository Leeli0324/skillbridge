"""Idempotent sync engine.

Two write modes:

* plain files (skill-dir targets): written verbatim, overwriting previous
  skillbridge output (the file *is* the skill, so overwrite is correct).
* merged files (instructions targets): skills are inserted as blocks
  delimited by HTML comments (see :mod:`skillbridge.merge`). On every
  sync the block is replaced in place; anything outside the markers is
  never touched, so users can keep their own hand-written instructions.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import List

from .merge import (  # re-exported for convenience/back-compat
    MARKER_CLOSE,
    MARKER_OPEN,
    merge_block,
    remove_stale_blocks,
)
from .model import Skill
from .targets.base import Target


class PlannedWrite:
    """One planned file operation (created first, applied on commit)."""

    def __init__(self, path: Path, content: str, merge: bool):
        self.path = path
        self.content = content
        self.merge = merge
        self._existed = path.exists()

    def describe(self) -> str:
        verb = "merge into" if self.merge else "write"
        return "{} {}".format(verb, self.path)

    def apply(self) -> None:
        if self.merge and self._existed:
            existing = self.path.read_text(encoding="utf-8")
            self.path.write_text(merge_block(existing, self.content), encoding="utf-8")
        else:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.write_text(self.content, encoding="utf-8")


def plan_sync(
    skills: List[Skill],
    targets: List[Target],
    scopes: List[str],
    project_root: Path,
    user_home: Path = Path(os.path.expanduser("~")),
) -> List[PlannedWrite]:
    """Compute every write for the given skills/targets/scopes.

    ``scopes`` items are "project" (resolve rel paths against
    ``project_root``) or "user" (resolve against ``user_home``); targets
    that do not support a requested scope are skipped.
    """
    writes: List[PlannedWrite] = []
    for target in targets:
        for scope in scopes:
            if scope not in target.scopes:
                continue
            root = project_root if scope == "project" else user_home
            for skill in skills:
                for out in target.emit(skill, scope):
                    path = root / out.rel_path
                    writes.append(PlannedWrite(path=path, content=out.content, merge=out.merge))
    return writes


def apply_writes(writes: List[PlannedWrite], dry_run: bool = False) -> List[str]:
    """Apply writes (or print what would happen), returning descriptions.

    Writes targeting the same merged file are applied as one group so
    multiple skills coexist in the file; plain writes keep last-wins
    semantics (only relevant if two targets emit the same path).
    """
    lines: List[str] = []
    by_path = {}
    for write in writes:
        by_path.setdefault(write.path, []).append(write)

    for path, group in by_path.items():
        if all(not w.merge for w in group):
            write = group[-1]
            if dry_run:
                lines.append("[dry-run] would " + write.describe())
            else:
                write.apply()
                lines.append(write.describe())
            continue

        # Merged file: fold every block into the existing content in order.
        if dry_run:
            lines.append("[dry-run] would merge {} block(s) into {}".format(len(group), path))
            continue
        existing = path.read_text(encoding="utf-8") if path.exists() else ""
        if not existing.strip():
            merged = "\n\n".join(w.content.rstrip() for w in group).rstrip() + "\n"
        else:
            merged = existing
            for write in group:
                merged = merge_block(merged, write.content)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(merged, encoding="utf-8")
        lines.append("merge into {}".format(path))

    return lines
