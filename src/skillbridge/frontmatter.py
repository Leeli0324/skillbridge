"""A tiny, zero-dependency YAML-frontmatter parser.

Skill frontmatter in the wild is a small, predictable subset of YAML:
flat key/value pairs, inline or block lists, and block scalars (| or >).
This module parses exactly that subset and raises clear errors for
anything else, so users get actionable messages instead of silent
mis-parses.
"""

from __future__ import annotations

import re
from typing import Dict, List, Tuple, Union

Frontmatter = Dict[str, Union[str, int, float, bool, None, List[Union[str, int, float, bool]]]]

_FRONTMATTER_RE = re.compile(
    r"\A(?:\xef\xbb\xbf)?---[ \t]*\r?\n(.*?)\r?\n---[ \t]*(\r?\n|$)", re.DOTALL
)


class FrontmatterError(ValueError):
    """Raised when the YAML frontmatter subset cannot be parsed."""


def split_frontmatter(text: str) -> Tuple[Frontmatter, str]:
    """Split ``text`` into (frontmatter dict, body).

    Returns ({}, text) when the document has no leading ``---`` block.
    Raises FrontmatterError when a block exists but cannot be parsed.
    """
    match = _FRONTMATTER_RE.match(text)
    if not match:
        return {}, text
    raw = match.group(1)
    body = text[match.end():]
    return parse_block(raw), body


def parse_block(raw: str) -> Frontmatter:
    lines = raw.splitlines()
    data: Frontmatter = {}
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip() or line.lstrip().startswith("#"):
            i += 1
            continue
        m = re.match(r"^([A-Za-z0-9_][A-Za-z0-9_.\-]*):(.*)$", line)
        if not m:
            raise FrontmatterError(
                f"unsupported frontmatter line {i + 1}: {line!r} "
                "(only flat 'key: value', block scalars and '- item' lists are supported)"
            )
        key, rest = m.group(1), m.group(2)
        stripped = rest.strip()
        # Block scalar: `key: |` or `key: >` followed by indented lines
        if stripped in ("|", "|-", "|+", ">", ">-", ">+"):
            block_lines = []
            j = i + 1
            indent = None
            while j < len(lines):
                nxt = lines[j]
                if not nxt.strip():
                    block_lines.append("")
                    j += 1
                    continue
                cur_indent = len(nxt) - len(nxt.lstrip(" "))
                if indent is None:
                    indent = cur_indent
                if cur_indent < indent:
                    break
                block_lines.append(nxt[indent:])
                j += 1
            data[key] = "\n".join(block_lines)
            i = j
            continue
        # Empty value followed by an indented block-list on next lines
        if stripped == "":
            j = i + 1
            items: List[Union[str, int, float, bool]] = []
            indent = None
            while j < len(lines):
                nxt = lines[j]
                if not nxt.strip():
                    j += 1
                    continue
                cur_indent = len(nxt) - len(nxt.lstrip(" "))
                if indent is None:
                    indent = cur_indent
                if cur_indent < indent or not nxt.lstrip().startswith("-"):
                    break
                item = nxt.lstrip()[1:].strip()
                items.append(_parse_scalar(item))
                j += 1
            if items:
                data[key] = items
                i = j
            else:
                data[key] = None
                i += 1
            continue
        # Inline list: `key: [a, b, c]`
        if stripped.startswith("[") and stripped.endswith("]"):
            inner = stripped[1:-1].strip()
            if inner == "":
                data[key] = []
            else:
                parts = _split_inline_list(inner)
                data[key] = [_parse_scalar(p) for p in parts]
            i += 1
            continue
        data[key] = _parse_scalar(stripped)
        i += 1
    return data


def _split_inline_list(inner: str) -> List[str]:
    parts, buf, depth, quote = [], "", 0, None
    for ch in inner:
        if quote:
            buf += ch
            if ch == quote:
                quote = None
            continue
        if ch in "\"'":
            quote = ch
            buf += ch
        elif ch == "[":
            depth += 1
            buf += ch
        elif ch == "]":
            depth -= 1
            buf += ch
        elif ch == "," and depth == 0:
            parts.append(buf.strip())
            buf = ""
        else:
            buf += ch
    if buf.strip():
        parts.append(buf.strip())
    return parts


def _parse_scalar(raw: str) -> Union[str, bool, None]:
    """Parse one scalar with YAML 1.2 core-schema semantics.

    Only ``true``/``false`` are booleans (``yes``/``no`` stay strings, as
    in YAML 1.2), numbers stay strings (so versions like ``1.10`` are
    not mangled into floats), and trailing `` # comment`` is stripped
    from unquoted values.
    """
    s = raw.strip()
    if len(s) >= 2 and s[0] == s[-1] and s[0] in "\"'":
        return s[1:-1]
    low = s.lower()
    if low in ("true", "false"):
        return low == "true"
    if low in ("null", "~"):
        return None
    # inline comment: only when preceded by whitespace, and only unquoted
    s = re.split(r"\s+#", s, 1)[0].rstrip()
    return s


def to_string(value: Union[str, int, float, bool, None, List]) -> str:
    """Render a parsed value back into YAML-valid text (for re-emitting).

    Every string is either proven YAML-plain-safe or single-quoted, so
    downstream agents' strict parsers accept the output. Multi-line
    strings are collapsed to one line (several agents require
    single-line descriptions anyway).
    """
    if value is None:
        return "null"
    if value is True:
        return "true"
    if value is False:
        return "false"
    if isinstance(value, (int, float)):
        return str(value)
    if isinstance(value, str):
        return yaml_scalar(value)
    if isinstance(value, list):
        if not value:
            return "[]"
        return "[" + ", ".join(to_string(v) for v in value) + "]"
    return yaml_scalar(str(value))


# Characters that are safe inside a YAML plain scalar. The first
# character is restricted further: plain scalars must not START with an
# indicator character (*, &, ?, -, :, ,, [, ], {, }, #, |, >, %, @, `).
_PLAIN_OK = re.compile(r"^[A-Za-z0-9_./][A-Za-z0-9_ ./,*@+()\-]*$")
_RESERVED = {"true", "false", "yes", "no", "null", "~", "on", "off", "y", "n"}


_NUMBERISH = re.compile(r"[-+]?[0-9][0-9.eE+-]*")


def yaml_scalar(value: str) -> str:
    """Return ``value`` as a YAML-safe scalar (plain when provably safe,
    otherwise single-quoted with YAML ''-escaping)."""
    s = " ".join(str(value).split())  # collapse newlines / runs of whitespace
    if (
        s
        and _PLAIN_OK.match(s)
        and s.lower() not in _RESERVED
        and not _NUMBERISH.fullmatch(s)
        and ": " not in s
        and " #" not in s
        and not s.endswith(":")
    ):
        return s
    return "'" + s.replace("'", "''") + "'"
