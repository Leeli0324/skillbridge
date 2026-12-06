"""Ownership manifest: which files did skillbridge write, and how?

Stored at ``<scope-root>/.skillbridge/manifest.json``. The sync engine
uses it to answer three questions safely:

* file exists but is NOT in the manifest → foreign, refuse to overwrite;
* file is in the manifest but its hash changed → user edited it, refuse;
* file matches the manifest → ours; overwrite freely (or skip when the
  desired content is identical).

``clean`` uses the same manifest to delete orphaned skill files when a
skill is removed.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Dict, List, Optional

MANIFEST_VERSION = 1


def digest_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


class Manifest:
    def __init__(self, path: Path):
        self.path = path
        self.data: Dict[str, dict] = {}
        self._dirty = False
        self._load()

    def _load(self) -> None:
        if not self.path.exists():
            return
        try:
            loaded = json.loads(self.path.read_text(encoding="utf-8"))
        except (ValueError, OSError):
            return
        files = loaded.get("files") if isinstance(loaded, dict) else None
        if isinstance(files, dict):
            self.data = {k: v for k, v in files.items() if isinstance(v, dict)}

    def known_digest(self, rel: str) -> Optional[str]:
        entry = self.data.get(rel)
        if not entry:
            return None
        digest = entry.get("sha256")
        return digest if isinstance(digest, str) else None

    def record(self, rel: str, digest: str, targets: List[str], skills: List[str], merge: bool) -> None:
        self.data[rel] = {
            "sha256": digest,
            "targets": targets,
            "skills": skills,
            "merge": merge,
        }
        self._dirty = True

    def remove(self, rel: str) -> None:
        if rel in self.data:
            del self.data[rel]
            self._dirty = True

    def entries(self):
        return list(self.data.items())

    def save(self) -> None:
        if not self._dirty:
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = {"version": MANIFEST_VERSION, "files": self.data}
        self.path.write_text(
            json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
        self._dirty = False
