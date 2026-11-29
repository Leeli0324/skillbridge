"""Tests for the target registry and the sync engine."""

import tempfile
import unittest
from pathlib import Path

from skillbridge.model import Skill, discover_skills, load_skill
from skillbridge.sync import (
    MARKER_CLOSE,
    MARKER_OPEN,
    apply_writes,
    merge_block,
    plan_sync,
    remove_stale_blocks,
)
from skillbridge.targets import build_registry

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


def make_project(root: Path, skill_name: str = "sql-query-reviewer") -> Path:
    (root / "skills" / skill_name).mkdir(parents=True, exist_ok=True)
    content = GOOD if skill_name == "sql-query-reviewer" else GOOD.replace(
        "sql-query-reviewer", skill_name
    )
    (root / "skills" / skill_name / "SKILL.md").write_text(content, encoding="utf-8")
    return root


class TestRegistry(unittest.TestCase):
    def test_unique_ids(self):
        registry = build_registry()
        targets = registry.all()
        ids = [t.id for t in targets]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertGreaterEqual(len(targets), 30)

    def test_every_target_emits(self):
        registry = build_registry()
        skill = Skill(
            name="sql-query-reviewer",
            description="Review SQL queries for correctness.",
            body="# Body\nDo the thing.\n",
            frontmatter={
                "name": "sql-query-reviewer",
                "description": "Review SQL queries for correctness.",
                "license": "MIT",
                "version": "1.0.0",
                "tags": ["database", "sql"],
                "globs": ["**/*.sql"],
                "always": False,
                "allowed-tools": ["Read"],
            },
            source=Path(),
            folder="sql-query-reviewer",
        )
        for target in registry.all():
            for scope in target.scopes:
                outs = target.emit(skill, scope)
                self.assertTrue(outs, "{} emits nothing for scope {}".format(target.id, scope))
                for out in outs:
                    self.assertTrue(out.rel_path, target.id)
                    self.assertTrue(out.content.strip(), target.id)

    def test_skill_dir_content(self):
        registry = build_registry()
        # Load a real skill from the repo's own skills/
        repo_skill = None
        for s in discover_skills(Path(__file__).parent.parent):
            if s.name == "sql-query-reviewer":
                repo_skill = s
        self.assertIsNotNone(repo_skill)
        claude = registry.get("claude-code")
        outs = claude.emit(repo_skill, "project")
        self.assertEqual(outs[0].rel_path, ".claude/skills/sql-query-reviewer/SKILL.md")
        self.assertIn("name: sql-query-reviewer", outs[0].content)
        self.assertIn("# SQL Query Reviewer", outs[0].content)
        # 'globs' is not in claude-code's frontmatter filter
        self.assertNotIn("globs:", outs[0].content)


class TestMergeBlock(unittest.TestCase):
    def test_insert_into_empty(self):
        content = "<!-- skillbridge: a -->\nbody\n<!-- /skillbridge: a -->\n"
        merged = merge_block("", content)
        self.assertIn(MARKER_OPEN.format(name="a"), merged)
        self.assertIn("body", merged)

    def test_preserves_user_content(self):
        existing = "# My hand-written instructions\n\nKeep me.\n"
        content = "<!-- skillbridge: a -->\nbody\n<!-- /skillbridge: a -->\n"
        merged = merge_block(existing, content)
        self.assertIn("Keep me.", merged)
        self.assertIn(MARKER_OPEN.format(name="a"), merged)
        # user content comes first
        self.assertLess(merged.index("Keep me."), merged.index(MARKER_OPEN.format(name="a")))

    def test_replaces_own_block(self):
        content_v1 = "<!-- skillbridge: a -->\nbody v1\n<!-- /skillbridge: a -->\n"
        content_v2 = "<!-- skillbridge: a -->\nbody v2\n<!-- /skillbridge: a -->\n"
        first = merge_block("", content_v1)
        second = merge_block(first, content_v2)
        self.assertIn("body v2", second)
        self.assertNotIn("body v1", second)
        self.assertEqual(second.count("<!-- skillbridge: a -->"), 1)

    def test_multiple_skills_coexist(self):
        merged = merge_block("", "<!-- skillbridge: a -->\nA\n<!-- /skillbridge: a -->\n")
        merged = merge_block(merged, "<!-- skillbridge: b -->\nB\n<!-- /skillbridge: b -->\n")
        merged = merge_block(merged, "<!-- skillbridge: a -->\nA2\n<!-- /skillbridge: a -->\n")
        self.assertIn("A2", merged)
        self.assertIn("B", merged)
        self.assertEqual(merged.count(MARKER_OPEN.format(name="a")), 1)
        self.assertEqual(merged.count(MARKER_OPEN.format(name="b")), 1)


class TestPlanSync(unittest.TestCase):
    def test_sync_writes_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_project(root)
            skills = discover_skills(root)
            registry = build_registry()
            writes = plan_sync(skills, registry.all(), ["project"], project_root=root)
            self.assertTrue(writes)
            apply_writes(writes)
            # spot-check a few outputs
            self.assertTrue((root / ".claude" / "skills" / "sql-query-reviewer" / "SKILL.md").exists())
            self.assertTrue((root / ".cursor" / "rules" / "sql-query-reviewer.mdc").exists())
            self.assertTrue((root / "AGENTS.md").exists())
            self.assertIn("skillbridge: sql-query-reviewer", (root / "AGENTS.md").read_text())

    def test_multiple_skills_merge_into_one_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_project(root, "a-skill")
            make_project(root, "b-skill")
            skills = discover_skills(root)
            registry = build_registry()
            writes = plan_sync(skills, registry.all(), ["project"], project_root=root)
            apply_writes(writes)
            agents_md = (root / "AGENTS.md").read_text()
            self.assertIn("<!-- skillbridge: a-skill -->", agents_md)
            self.assertIn("<!-- skillbridge: b-skill -->", agents_md)
            self.assertEqual(agents_md.count("<!-- skillbridge: "), 2)
            # re-sync: still exactly one block per skill
            writes = plan_sync(skills, registry.all(), ["project"], project_root=root)
            apply_writes(writes)
            agents_md = (root / "AGENTS.md").read_text()
            self.assertEqual(agents_md.count("<!-- skillbridge: a-skill -->"), 1)
            self.assertEqual(agents_md.count("<!-- skillbridge: b-skill -->"), 1)

    def test_dry_run_writes_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_project(root)
            skills = discover_skills(root)
            registry = build_registry()
            writes = plan_sync(skills, registry.all(), ["project"], project_root=root)
            apply_writes(writes, dry_run=True)
            self.assertFalse((root / ".claude").exists())
            self.assertFalse((root / "AGENTS.md").exists())

    def test_resync_is_idempotent(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_project(root)
            skills = discover_skills(root)
            registry = build_registry()
            writes = plan_sync(skills, registry.all(), ["project"], project_root=root)
            apply_writes(writes)
            agents_md = root / "AGENTS.md"
            first = agents_md.read_text()
            # add hand-written content, then re-sync
            agents_md.write_text("# My notes\n\n" + first, encoding="utf-8")
            writes = plan_sync(skills, registry.all(), ["project"], project_root=root)
            apply_writes(writes)
            second = agents_md.read_text()
            self.assertIn("My notes", second)
            self.assertEqual(second.count("<!-- skillbridge: sql-query-reviewer -->"), 1)
            self.assertEqual(
                second.count("<!-- /skillbridge: sql-query-reviewer -->"), 1
            )

    def test_clean_removes_stale_blocks(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            agents_md = root / "AGENTS.md"
            text = (
                "# Notes\n\n"
                "<!-- skillbridge: gone -->\nstale\n<!-- /skillbridge: gone -->\n\n"
                "<!-- skillbridge: kept -->\nkeep\n<!-- /skillbridge: kept -->\n"
            )
            agents_md.write_text(text)
            changed_text = remove_stale_blocks(agents_md.read_text(), ["kept"])
            agents_md.write_text(changed_text)
            result = agents_md.read_text()
            self.assertNotIn("gone", result)
            self.assertIn("kept", result)
            self.assertIn("Notes", result)


if __name__ == "__main__":
    unittest.main()
