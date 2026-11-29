"""Marker-delimited block merging (no imports from sync or targets).

Kept separate from ``sync.py`` so ``targets.renderers`` can use these
helpers without circular imports.
"""

from __future__ import annotations

import re
from typing import List

from .model import Skill

MARKER_OPEN = "<!-- skillbridge: {name} -->"
MARKER_CLOSE = "<!-- /skillbridge: {name} -->"


def merge_block(existing: str, content: str) -> str:
    """Insert/replace the skillbridge block for ``content`` in ``existing``.

    ``content`` must start with its own ``<!-- skillbridge: name -->``
    marker and end with its own close marker (as produced by
    :func:`render_merged_block`), so the block can be located and
    replaced on re-sync.
    """
    name = _block_name(content)
    if not name:
        return existing.rstrip("\n") + "\n\n" + content.rstrip() + "\n"
    open_marker = MARKER_OPEN.format(name=name)
    close_marker = MARKER_CLOSE.format(name=name)
    start = existing.find(open_marker)
    if start == -1:
        return existing.rstrip("\n") + "\n\n" + content.rstrip() + "\n"
    end = existing.find(close_marker, start)
    if end == -1:  # corrupted: treat everything after the marker as ours
        end = len(existing)
    else:
        end += len(close_marker)
    return existing[:start] + content.rstrip() + "\n" + existing[end:]


def _block_name(content: str) -> str:
    marker = "<!-- skillbridge: "
    idx = content.find(marker)
    if idx == -1:
        return ""
    rest = content[idx + len(marker):]
    end = rest.find(" -->")
    if end == -1:
        return ""
    return rest[:end].strip()


def render_merged_block(skill: Skill, heading: str = "") -> str:
    """Render a skill as a marker-delimited section for merged files."""
    lines = [
        MARKER_OPEN.format(name=skill.name),
        "",
    ]
    if heading:
        lines.append("## {}".format(heading))
        lines.append("")
    lines.append("> {}".format(skill.description.strip()))
    lines.append("")
    lines.append(skill.body.strip())
    lines.append("")
    lines.append(MARKER_CLOSE.format(name=skill.name))
    return "\n".join(lines)


_BLOCK_PATTERN = re.compile(
    r"<!-- skillbridge: ([A-Za-z0-9\-]+) -->.*?<!-- /skillbridge: \1 -->",
    re.DOTALL,
)


def remove_stale_blocks(text: str, keep_names: List[str]) -> str:
    """Remove blocks whose skill no longer exists. Returns the new text."""
    keep = set(keep_names)
    out = _BLOCK_PATTERN.sub(
        lambda m: m.group(0) if m.group(1) in keep else "", text
    )
    if out != text:
        out = re.sub(r"\n{3,}", "\n\n", out).rstrip("\n") + "\n"
    return out
