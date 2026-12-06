"""CLI-level tests: run main() against temp projects."""

import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from skillbridge.cli import main

TESTS_DIR = Path(__file__).parent
REPO_ROOT = TESTS_DIR.parent


class TestCli(unittest.TestCase):
    def _run(self, *argv):
        buf, err = io.StringIO(), io.StringIO()
        with redirect_stdout(buf), redirect_stderr(err):
            code = main(list(argv))
        return code, buf.getvalue(), err.getvalue()

    def test_list(self):
        code, out, _ = self._run("list")
        self.assertEqual(code, 0)
        self.assertIn("claude-code", out)
        self.assertIn("agents-md", out)

    def test_unknown_target_exits_2(self):
        """P1-7: typo in --agents gives a clean error, not a traceback."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "skills" / "demo-skill").mkdir(parents=True)
            (root / "skills" / "demo-skill" / "SKILL.md").write_text(
                "---\nname: demo-skill\ndescription: Demo skill.\n---\n\n# Demo\nBody.\n",
                encoding="utf-8",
            )
            code, _, err = self._run("sync", "--root", tmp, "--agents", "nope")
            self.assertEqual(code, 2)
            self.assertIn("unknown target", err)

    def test_check_repo_skills(self):
        code, out, _ = self._run("check", "--root", str(REPO_ROOT))
        self.assertEqual(code, 0, out)
        self.assertIn("skill(s) valid", out)

    def test_check_broken_skill_no_traceback(self):
        """P1-6: an invalid skill is reported per file, no crash."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "skills" / "broken").mkdir(parents=True)
            (root / "skills" / "broken" / "SKILL.md").write_text(
                "---\nname: Bad_Name\ndescription: d\n---\n\nbody\n", encoding="utf-8"
            )
            (root / "skills" / "good").mkdir(parents=True)
            (root / "skills" / "good" / "SKILL.md").write_text(
                "---\nname: good\ndescription: fine\n---\n\n# b\nbody\n", encoding="utf-8"
            )
            code, out, err = self._run("check", "--root", tmp)
            self.assertEqual(code, 1)
            self.assertIn("ERR", out)
            self.assertIn("ok", out)
            self.assertNotIn("Traceback", err)

    def test_sync_skips_broken_skill(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "skills" / "broken").mkdir(parents=True)
            (root / "skills" / "broken" / "SKILL.md").write_text(
                "---\nname: Bad_Name\ndescription: d\n---\n\nbody\n", encoding="utf-8"
            )
            (root / "skills" / "good").mkdir(parents=True)
            (root / "skills" / "good" / "SKILL.md").write_text(
                "---\nname: good\ndescription: fine\n---\n\n# b\nbody\n", encoding="utf-8"
            )
            code, _, err = self._run("sync", "--root", tmp)
            self.assertEqual(code, 1)  # broken skill reported, but sync proceeds
            self.assertIn("skipped", err)
            self.assertTrue((root / ".claude" / "skills" / "good" / "SKILL.md").exists())
            self.assertFalse((root / ".claude" / "skills" / "broken").exists())

    def test_init_then_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, out, _ = self._run("init", "hello-world", "--root", tmp)
            self.assertEqual(code, 0, out)
            self.assertTrue((Path(tmp) / "skills" / "hello-world" / "SKILL.md").exists())
            code, out, _ = self._run("check", "--root", tmp)
            self.assertEqual(code, 0, out)
            code, _, _ = self._run("init", "hello-world", "--root", tmp)
            self.assertEqual(code, 1)

    def test_sync_and_dry_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "skills" / "demo-skill").mkdir(parents=True)
            (root / "skills" / "demo-skill" / "SKILL.md").write_text(
                "---\nname: demo-skill\ndescription: Demo skill.\n---\n\n# Demo\nBody.\n",
                encoding="utf-8",
            )
            code, out, _ = self._run("sync", "--root", tmp, "--dry-run")
            self.assertEqual(code, 0, out)
            self.assertIn("dry-run", out)
            self.assertFalse((root / ".claude").exists())
            code, _, _ = self._run("sync", "--root", tmp)
            self.assertEqual(code, 0)
            self.assertTrue((root / ".claude" / "skills" / "demo-skill" / "SKILL.md").exists())
            self.assertTrue((root / "AGENTS.md").exists())

    def test_sync_check_mode(self):
        """sync --check: exit 0 when clean, 1 with drift list."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "skills" / "demo-skill").mkdir(parents=True)
            (root / "skills" / "demo-skill" / "SKILL.md").write_text(
                "---\nname: demo-skill\ndescription: Demo skill.\n---\n\n# Demo\nBody.\n",
                encoding="utf-8",
            )
            self._run("sync", "--root", tmp)
            code, out, _ = self._run("sync", "--root", tmp, "--check")
            self.assertEqual(code, 0, out)
            self.assertIn("up to date", out)
            (root / "AGENTS.md").write_text("edited\n", encoding="utf-8")
            code, out, _ = self._run("sync", "--root", tmp, "--check")
            self.assertEqual(code, 1)
            self.assertIn("out of sync", out)

    def test_sync_agents_filter(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "skills" / "demo-skill").mkdir(parents=True)
            (root / "skills" / "demo-skill" / "SKILL.md").write_text(
                "---\nname: demo-skill\ndescription: Demo skill.\n---\n\n# Demo\nBody.\n",
                encoding="utf-8",
            )
            code, _, _ = self._run("sync", "--root", tmp, "--agents", "claude-code")
            self.assertEqual(code, 0)
            self.assertTrue((root / ".claude" / "skills" / "demo-skill" / "SKILL.md").exists())
            self.assertFalse((root / "AGENTS.md").exists())
            self.assertFalse((root / ".cursor").exists())

    def test_clean_after_skill_deleted(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "skills" / "demo-skill").mkdir(parents=True)
            (root / "skills" / "demo-skill" / "SKILL.md").write_text(
                "---\nname: demo-skill\ndescription: Demo skill.\n---\n\n# Demo\nBody.\n",
                encoding="utf-8",
            )
            self._run("sync", "--root", tmp)
            agents_md = root / "AGENTS.md"
            self.assertIn("skillbridge: demo-skill", agents_md.read_text())
            skill_dir = root / ".claude" / "skills" / "demo-skill"
            self.assertTrue(skill_dir.exists())
            (root / "skills" / "demo-skill" / "SKILL.md").unlink()
            (root / "skills" / "demo-skill").rmdir()
            code, out, _ = self._run("clean", "--root", tmp)
            self.assertEqual(code, 0, out)
            self.assertNotIn("skillbridge: demo-skill", agents_md.read_text())
            # P1-9: the orphan skill directory is gone too
            self.assertFalse(skill_dir.exists())

    def test_sync_conflict_then_force(self):
        """P0-4 end to end: foreign file → conflict → --force wins."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "skills" / "demo-skill").mkdir(parents=True)
            (root / "skills" / "demo-skill" / "SKILL.md").write_text(
                "---\nname: demo-skill\ndescription: Demo skill.\n---\n\n# Demo\nBody.\n",
                encoding="utf-8",
            )
            foreign = root / ".claude" / "skills" / "demo-skill" / "SKILL.md"
            foreign.parent.mkdir(parents=True)
            foreign.write_text("hand-written\n", encoding="utf-8")
            code, out, err = self._run("sync", "--root", tmp, "--agents", "claude-code")
            self.assertEqual(code, 1)
            self.assertIn("conflict", out)
            self.assertIn("hand-written", foreign.read_text())
            code, _, _ = self._run("sync", "--root", tmp, "--agents", "claude-code", "--force")
            self.assertEqual(code, 0)
            self.assertIn("name: demo-skill", foreign.read_text())


if __name__ == "__main__":
    unittest.main()
