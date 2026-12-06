"""Idempotent sync engine with an ownership manifest.

Two write modes:

* plain files (skill-dir/rules targets): written verbatim. Before
  overwriting an existing file the ownership manifest is consulted —
  foreign files (not written by skillbridge) and user-modified files are
  refused unless ``--force`` is given. Files whose desired content is
  identical to what is on disk are skipped, so re-syncs are no-ops.
* merged files (instructions targets): skills are inserted as blocks
  delimited by HTML comments (see :mod:`skillbridge.merge`). On every
  sync each block is replaced in place and the separator padding is
  consumed, so the file is byte-stable across runs; anything outside
  the markers is never touched.

``plan_sync`` also rejects two targets emitting different content to the
same path (they would silently shadow each other).
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from .manifest import Manifest, digest_bytes
from .merge import MARKER_CLOSE, MARKER_OPEN, merge_block, remove_stale_blocks  # noqa: F401 (re-export)
from .model import Skill
from .targets.base import Target


class DuplicateTargetError(ValueError):
    """Two targets emit different content to the same path."""


class PlannedWrite:
    """One planned file operation (created first, applied on commit)."""

    def __init__(
        self,
        rel_path: str,
        scope: str,
        content: str = "",
        merge: bool = False,
        source: Optional[Path] = None,
        target_ids: Optional[List[str]] = None,
        skill_name: str = "",
    ):
        self.rel_path = rel_path
        self.scope = scope
        self.content = content
        self.merge = merge
        self.source = source
        self.target_ids = target_ids or []
        self.skill_name = skill_name
        self.path: Optional[Path] = None  # set by plan_sync

    def describe(self) -> str:
        verb = "merge into" if self.merge else "write"
        return "{} {}".format(verb, self.path)

    def desired_bytes(self) -> bytes:
        if self.source is not None:
            return self.source.read_bytes()
        return self.content.encode("utf-8")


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
    grouped: Dict[Tuple[str, str], List[PlannedWrite]] = {}
    for target in targets:
        for scope in scopes:
            if scope not in target.scopes:
                continue
            root = project_root if scope == "project" else user_home
            for skill in skills:
                for out in target.emit(skill, scope):
                    write = PlannedWrite(
                        rel_path=out.rel_path,
                        scope=scope,
                        content=out.content,
                        merge=out.merge,
                        source=out.source,
                        target_ids=[target.id],
                        skill_name=skill.name,
                    )
                    write.path = root / out.rel_path
                    grouped.setdefault((scope, out.rel_path), []).append(write)

    writes: List[PlannedWrite] = []
    for key, group in grouped.items():
        if any(w.merge for w in group) and not all(w.merge for w in group):
            raise DuplicateTargetError(
                "targets {} and {} disagree on how to write {}".format(
                    _ids_merged(group), _ids_plain(group), key[1]
                )
            )
        if all(not w.merge for w in group):
            contents = {w.desired_bytes() for w in group}
            if len(contents) > 1:
                raise DuplicateTargetError(
                    "targets {} write different content to the same path {}; "
                    "select one with --agents".format(
                        ", ".join(sorted({t for w in group for t in w.target_ids})), key[1]
                    )
                )
            merged = group[-1]
            merged.target_ids = sorted({t for w in group for t in w.target_ids})
            writes.append(merged)
        else:
            for w in group:
                w.target_ids = sorted({t for x in group for t in x.target_ids})
            writes.extend(group)
    return writes


def _ids_merged(group: List[PlannedWrite]) -> str:
    return ", ".join(sorted({t for w in group if w.merge for t in w.target_ids}))


def _ids_plain(group: List[PlannedWrite]) -> str:
    return ", ".join(sorted({t for w in group if not w.merge for t in w.target_ids}))


def _fold_merged(existing: str, group: List[PlannedWrite]) -> str:
    merged = existing
    for write in group:
        merged = merge_block(merged, write.content)
    return merged


def _group_by_path(writes: List[PlannedWrite]):
    by_path: Dict[Tuple[str, str], List[PlannedWrite]] = {}
    for write in writes:
        by_path.setdefault((write.scope, str(write.path)), []).append(write)
    return by_path


def check_writes(writes: List[PlannedWrite]) -> List[str]:
    """Compare planned output with what is on disk; return drift lines."""
    drift: List[str] = []
    for (scope, path_str), group in _group_by_path(writes).items():
        path = Path(path_str)
        if all(w.merge for w in group):
            existing = path.read_text(encoding="utf-8") if path.exists() else ""
            desired = _fold_merged(existing, group)
            if not path.exists() or desired != existing:
                drift.append("{} (merged content differs)".format(path))
        else:
            write = group[-1]
            if not path.exists():
                drift.append("{} (missing)".format(path))
            elif path.read_bytes() != write.desired_bytes():
                drift.append("{} (content differs)".format(path))
    return drift


def apply_writes(
    writes: List[PlannedWrite],
    manifests: Dict[str, Manifest],
    force: bool = False,
    dry_run: bool = False,
):
    """Apply writes; returns (lines, conflicts, changed)."""
    lines: List[str] = []
    conflicts = 0
    changed = 0

    for (scope, path_str), group in _group_by_path(writes).items():
        path = Path(path_str)
        manifest = manifests[scope]
        rel = group[0].rel_path
        skills = sorted({w.skill_name for w in group if w.skill_name})
        targets = sorted({t for w in group for t in w.target_ids})

        if all(w.merge for w in group):
            existing = path.read_text(encoding="utf-8") if path.exists() else ""
            desired = _fold_merged(existing, group)
            if path.exists() and desired == existing:
                continue  # up to date
            if dry_run:
                lines.append("[dry-run] would merge into {}".format(path))
                continue
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(desired, encoding="utf-8")
            manifest.record(rel, digest_bytes(desired.encode("utf-8")), targets, skills, merge=True)
            lines.append("merge into {}".format(path))
            changed += 1
            continue

        write = group[-1]
        desired = write.desired_bytes()
        desired_digest = digest_bytes(desired)
        if not path.exists():
            if dry_run:
                lines.append("[dry-run] would " + write.describe())
                continue
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(desired)
            manifest.record(rel, desired_digest, targets, skills, merge=False)
            lines.append(write.describe())
            changed += 1
            continue

        current = path.read_bytes()
        current_digest = digest_bytes(current)
        known = manifest.known_digest(rel)
        if current_digest == desired_digest:
            # Identical content: adopt it (if foreign) and move on.
            if known is None:
                manifest.record(rel, desired_digest, targets, skills, merge=False)
            continue
        if known is None:
            if force:
                action = "overwrite"
            else:
                lines.append(
                    "[conflict] {} exists but is not managed by skillbridge "
                    "(use --force to overwrite)".format(path)
                )
                conflicts += 1
                continue
        elif known != current_digest:
            if force:
                action = "overwrite"
            else:
                lines.append(
                    "[conflict] {} was modified after skillbridge wrote it "
                    "(use --force to overwrite)".format(path)
                )
                conflicts += 1
                continue
        else:
            action = "write"

        if dry_run:
            verb = "overwrite (forced)" if action == "overwrite" else "write"
            lines.append("[dry-run] would {} {}".format(verb, path))
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(desired)
        manifest.record(rel, desired_digest, targets, skills, merge=False)
        verb = "overwrite (forced)" if action == "overwrite" else "write"
        lines.append("{} {}".format(verb, path))
        changed += 1

    for manifest in manifests.values():
        manifest.save()
    return lines, conflicts, changed
