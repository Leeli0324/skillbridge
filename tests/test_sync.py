"""Tests for the target registry, the sync engine and the manifest."""

import tempfile
import unittest
from pathlib import Path

from skillbridge.manifest import Manifest
from skillbridge.merge import (
    MARKER_CLOSE,
    MARKER_OPEN,
    MergeError,
    merge_block,
    remove_stale_blocks,
)
from skillbridge.model import Skill, discover_skills
from skillbridge.sync import (
    DuplicateTargetError,
    apply_writes,
    check_writes,
    plan_sync,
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


def make_manifests(scopes=("project",)):
    return {scope: Manifest(Path("/nonexistent-placeholder")) for scope in scopes}


class TestRegistry(unittest.TestCase):
    def test_unique_ids(self):
        registry = build_registry()
        targets = registry.all()
        ids = [t.id for t in targets]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertGreaterEqual(len(targets), 40)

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
                    self.assertTrue(
                        out.content.strip() or out.source is not None, target.id
                    )

    def test_skill_dir_content(self):
        registry = build_registry()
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
        # globs are carried as Claude's `paths`; when-to-use as snake_case
        self.assertIn("paths:", outs[0].content)
        self.assertIn("when_to_use:", outs[0].content)

    def test_antigravity_is_user_only(self):
        registry = build_registry()
        self.assertEqual(registry.get("antigravity").scopes, ("user",))


class TestMergeBlock(unittest.TestCase):
    def test_insert_into_empty(self):
        content = "<!-- skillbridge: a -->\nbody\n<!-- /skillbridge: a -->\n"
        merged = merge_block("", content)
        self.assertEqual(merged, "<!-- skillbridge: a -->\nbody\n<!-- /skillbridge: a -->\n")

    def test_preserves_user_content(self):
        existing = "# My hand-written instructions\n\nKeep me.\n"
        content = "<!-- skillbridge: a -->\nbody\n<!-- /skillbridge: a -->\n"
        merged = merge_block(existing, content)
        self.assertIn("Keep me.", merged)
        self.assertIn(MARKER_OPEN.format(name="a"), merged)
        self.assertLess(merged.index("Keep me."), merged.index(MARKER_OPEN.format(name="a")))

    def test_replaces_own_block(self):
        content_v1 = "<!-- skillbridge: a -->\nbody v1\n<!-- /skillbridge: a -->\n"
        content_v2 = "<!-- skillbridge: a -->\nbody v2\n<!-- /skillbridge: a -->\n"
        first = merge_block("", content_v1)
        second = merge_block(first, content_v2)
        self.assertIn("body v2", second)
        self.assertNotIn("body v1", second)
        self.assertEqual(second.count("<!-- skillbridge: a -->"), 1)
        # byte-stable: replacing again yields the same result
        self.assertEqual(merge_block(second, content_v2), second)

    def test_multiple_skills_coexist_and_stable(self):
        merged = merge_block("", "<!-- skillbridge: a -->\nA\n<!-- /skillbridge: a -->\n")
        merged = merge_block(merged, "<!-- skillbridge: b -->\nB\n<!-- /skillbridge: b -->\n")
        merged = merge_block(merged, "<!-- skillbridge: a -->\nA2\n<!-- /skillbridge: a -->\n")
        self.assertIn("A2", merged)
        self.assertIn("B", merged)
        self.assertEqual(merged.count(MARKER_OPEN.format(name="a")), 1)
        self.assertEqual(merged.count(MARKER_OPEN.format(name="b")), 1)
        # re-applying the same operations is a no-op
        again = merge_block(merged, "<!-- skillbridge: a -->\nA2\n<!-- /skillbridge: a -->\n")
        again = merge_block(again, "<!-- skillbridge: b -->\nB\n<!-- /skillbridge: b -->\n")
        self.assertEqual(again, merged)

    def test_missing_close_marker_raises(self):
        existing = "<!-- skillbridge: a -->\nuser content after corruption\n"
        content = "<!-- skillbridge: a -->\nbody\n<!-- /skillbridge: a -->\n"
        with self.assertRaises(MergeError):
            merge_block(existing, content)


class TestPlanSync(unittest.TestCase):
    def _manifests(self, root, scopes=("project",)):
        return {scope: Manifest(root / ".skillbridge" / "manifest.json") for scope in scopes}

    def test_sync_writes_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_project(root)
            skills = discover_skills(root)
            registry = build_registry()
            writes = plan_sync(skills, registry.all(), ["project"], project_root=root)
            self.assertTrue(writes)
            apply_writes(writes, self._manifests(root))
            self.assertTrue((root / ".claude" / "skills" / "sql-query-reviewer" / "SKILL.md").exists())
            self.assertTrue((root / ".cursor" / "rules" / "sql-query-reviewer.mdc").exists())
            self.assertTrue((root / "AGENTS.md").exists())
            self.assertIn("skillbridge: sql-query-reviewer", (root / "AGENTS.md").read_text())
            self.assertTrue((root / ".skillbridge" / "manifest.json").exists())

    def test_multiple_skills_merge_into_one_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_project(root, "a-skill")
            make_project(root, "b-skill")
            skills = discover_skills(root)
            registry = build_registry()
            writes = plan_sync(skills, registry.all(), ["project"], project_root=root)
            apply_writes(writes, self._manifests(root))
            agents_md = (root / "AGENTS.md").read_text()
            self.assertIn("<!-- skillbridge: a-skill -->", agents_md)
            self.assertIn("<!-- skillbridge: b-skill -->", agents_md)
            self.assertEqual(agents_md.count("<!-- skillbridge: "), 2)

    def test_resync_is_byte_stable(self):
        """P0-3: two consecutive syncs produce zero diff."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_project(root)
            skills = discover_skills(root)
            registry = build_registry()
            manifests = self._manifests(root)
            apply_writes(plan_sync(skills, registry.all(), ["project"], project_root=root), manifests)
            snapshot = {}
            for p in root.rglob("*"):
                if p.is_file():
                    snapshot[str(p.relative_to(root))] = p.read_bytes()
            # second run
            lines, conflicts, changed = apply_writes(
                plan_sync(skills, registry.all(), ["project"], project_root=root), manifests
            )
            self.assertEqual(changed, 0, lines)
            for rel, data in snapshot.items():
                self.assertEqual((root / rel).read_bytes(), data, rel)

    def test_resync_preserves_user_content(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_project(root)
            skills = discover_skills(root)
            registry = build_registry()
            manifests = self._manifests(root)
            apply_writes(plan_sync(skills, registry.all(), ["project"], project_root=root), manifests)
            agents_md = root / "AGENTS.md"
            agents_md.write_text("# My notes\n\n" + agents_md.read_text(), encoding="utf-8")
            apply_writes(plan_sync(skills, registry.all(), ["project"], project_root=root), manifests)
            text = agents_md.read_text()
            self.assertIn("My notes", text)
            self.assertEqual(text.count("<!-- skillbridge: sql-query-reviewer -->"), 1)

    def test_dry_run_writes_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_project(root)
            skills = discover_skills(root)
            registry = build_registry()
            writes = plan_sync(skills, registry.all(), ["project"], project_root=root)
            apply_writes(writes, self._manifests(root), dry_run=True)
            self.assertFalse((root / ".claude").exists())
            self.assertFalse((root / "AGENTS.md").exists())
            self.assertFalse((root / ".skillbridge").exists())

    def test_foreign_file_conflict(self):
        """P0-4: a hand-written file is not silently overwritten."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_project(root)
            foreign = root / ".claude" / "skills" / "sql-query-reviewer" / "SKILL.md"
            foreign.parent.mkdir(parents=True)
            foreign.write_text("MY HAND-WRITTEN VERSION\n", encoding="utf-8")
            skills = discover_skills(root)
            registry = build_registry()
            writes = plan_sync(skills, [registry.get("claude-code")], ["project"], project_root=root)
            lines, conflicts, _ = apply_writes(writes, self._manifests(root))
            self.assertEqual(conflicts, 1)
            self.assertIn("MY HAND-WRITTEN VERSION", foreign.read_text())
            # --force overwrites
            lines, conflicts, _ = apply_writes(writes, self._manifests(root), force=True)
            self.assertEqual(conflicts, 0)
            self.assertIn("name: sql-query-reviewer", foreign.read_text())

    def test_user_modified_file_conflict(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_project(root)
            skills = discover_skills(root)
            registry = build_registry()
            manifests = self._manifests(root)
            target = registry.get("claude-code")
            apply_writes(plan_sync(skills, [target], ["project"], project_root=root), manifests)
            foreign = root / ".claude" / "skills" / "sql-query-reviewer" / "SKILL.md"
            foreign.write_text("tuned by hand\n", encoding="utf-8")
            lines, conflicts, _ = apply_writes(
                plan_sync(skills, [target], ["project"], project_root=root), manifests
            )
            self.assertEqual(conflicts, 1)
            self.assertIn("tuned by hand", foreign.read_text())

    def test_identical_foreign_file_is_adopted(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_project(root)
            skills = discover_skills(root)
            registry = build_registry()
            manifests = self._manifests(root)
            target = registry.get("claude-code")
            writes = plan_sync(skills, [target], ["project"], project_root=root)
            apply_writes(writes, manifests)  # first run writes it
            # simulate: manifest lost, file identical to desired
            manifests2 = self._manifests(root)
            lines, conflicts, _ = apply_writes(writes, manifests2)
            self.assertEqual(conflicts, 0)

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
            result = remove_stale_blocks(agents_md.read_text(), ["kept"])
            self.assertNotIn("gone", result)
            self.assertIn("kept", result)
            self.assertIn("Notes", result)

    def test_check_writes_reports_drift(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_project(root)
            skills = discover_skills(root)
            registry = build_registry()
            manifests = self._manifests(root)
            writes = plan_sync(skills, registry.all(), ["project"], project_root=root)
            drift = check_writes(writes)
            self.assertTrue(drift)  # nothing on disk yet
            apply_writes(writes, manifests)
            self.assertEqual(check_writes(writes), [])
            # modify one output → drift appears
            (root / "AGENTS.md").write_text("edited\n", encoding="utf-8")
            drift = check_writes(writes)
            self.assertEqual(len(drift), 1)

    def test_duplicate_path_conflict_detected(self):
        """P0-5: two targets emitting different content to one path error out."""
        from skillbridge.targets.skill_dir import SkillDirTarget
        from skillbridge.targets.base import TargetRegistry

        registry = TargetRegistry()
        registry.register(SkillDirTarget("t-a", "A", ".shared", fields=["name", "description"]))
        registry.register(SkillDirTarget("t-b", "B", ".shared", fields=["name", "description", "license"]))
        skill = Skill(
            name="x", description="d", body="# b\nbody\n", frontmatter={
                "name": "x", "description": "d", "license": "MIT",
            }, source=Path(), folder="x",
        )
        with self.assertRaises(DuplicateTargetError):
            plan_sync([skill], registry.all(), ["project"], project_root=Path("/tmp"))


if __name__ == "__main__":
    unittest.main()
