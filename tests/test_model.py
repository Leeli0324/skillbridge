"""Tests for the Skill model."""

import tempfile
import unittest
from pathlib import Path

from skillbridge.model import Skill, discover_skills, load_skill, new_skill

GOOD = """---
name: sql-query-reviewer
description: Review SQL queries for correctness.
license: MIT
version: 1.0.0
tags: [database, sql]
globs: ["**/*.sql"]
always: false
allowed-tools: [Read]
---

# Body
Do the thing.
"""


class TestLoadSkill(unittest.TestCase):
    def _write(self, root: Path, name: str, content: str) -> Path:
        folder = root / "skills" / name
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / "SKILL.md"
        path.write_text(content, encoding="utf-8")
        return path

    def test_load_good(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skill = load_skill(self._write(root, "sql-query-reviewer", GOOD))
            self.assertEqual(skill.name, "sql-query-reviewer")
            self.assertEqual(skill.description, "Review SQL queries for correctness.")
            self.assertEqual(skill.license, "MIT")
            self.assertEqual(skill.tags, ["database", "sql"])
            self.assertEqual(skill.globs, ["**/*.sql"])
            self.assertFalse(skill.always)
            self.assertEqual(skill.allowed_tools, ["Read"])
            self.assertIn("Do the thing.", skill.body)

    def test_missing_name(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = self._write(root, "x", "---\ndescription: d\n---\nbody\n")
            with self.assertRaises(ValueError):
                load_skill(path)

    def test_name_folder_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = self._write(root, "folder-a", GOOD)  # name inside is different
            with self.assertRaises(ValueError):
                load_skill(path)

    def test_bad_name_chars(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = self._write(root, "Bad Name", "---\nname: Bad Name\ndescription: d\n---\nbody\n")
            with self.assertRaises(ValueError):
                load_skill(path)

    def test_empty_body(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = self._write(
                root, "empty-body", "---\nname: empty-body\ndescription: d\n---\n\n"
            )
            with self.assertRaises(ValueError):
                load_skill(path)

    def test_discover_sorted(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write(root, "b-skill", GOOD.replace("sql-query-reviewer", "b-skill"))
            self._write(root, "a-skill", GOOD.replace("sql-query-reviewer", "a-skill"))
            skills = discover_skills(root)
            self.assertEqual([s.name for s in skills], ["a-skill", "b-skill"])

    def test_new_skill(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = new_skill("my-new-skill", root)
            self.assertTrue(target.exists())
            skill = load_skill(target)
            self.assertEqual(skill.name, "my-new-skill")
            with self.assertRaises(FileExistsError):
                new_skill("my-new-skill", root)


if __name__ == "__main__":
    unittest.main()
