"""CLI-level tests: run main() against temp projects."""

import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from skillbridge.cli import main

TESTS_DIR = Path(__file__).parent
REPO_ROOT = TESTS_DIR.parent


class TestCli(unittest.TestCase):
    def _run(self, *argv):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = main(list(argv))
        return code, buf.getvalue()

    def test_list(self):
        code, out = self._run("list")
        self.assertEqual(code, 0)
        self.assertIn("claude-code", out)
        self.assertIn("agents-md", out)

    def test_check_repo_skills(self):
        code, out = self._run("check", "--root", str(REPO_ROOT))
        self.assertEqual(code, 0, out)
        self.assertIn("skill(s) valid", out)

    def test_init_then_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, out = self._run("init", "hello-world", "--root", tmp)
            self.assertEqual(code, 0, out)
            self.assertTrue((Path(tmp) / "skills" / "hello-world" / "SKILL.md").exists())
            code, out = self._run("check", "--root", tmp)
            self.assertEqual(code, 0, out)
            # re-init refuses to overwrite
            code, _ = self._run("init", "hello-world", "--root", tmp)
            self.assertEqual(code, 1)

    def test_sync_and_dry_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "skills" / "demo-skill").mkdir(parents=True)
            (root / "skills" / "demo-skill" / "SKILL.md").write_text(
                "---\nname: demo-skill\ndescription: Demo skill.\n---\n\n# Demo\nBody.\n",
                encoding="utf-8",
            )
            code, out = self._run("sync", "--root", tmp, "--dry-run")
            self.assertEqual(code, 0, out)
            self.assertIn("dry-run", out)
            self.assertFalse((root / ".claude").exists())
            code, out = self._run("sync", "--root", tmp)
            self.assertEqual(code, 0, out)
            self.assertTrue((root / ".claude" / "skills" / "demo-skill" / "SKILL.md").exists())
            self.assertTrue((root / "AGENTS.md").exists())

    def test_sync_agents_filter(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "skills" / "demo-skill").mkdir(parents=True)
            (root / "skills" / "demo-skill" / "SKILL.md").write_text(
                "---\nname: demo-skill\ndescription: Demo skill.\n---\n\n# Demo\nBody.\n",
                encoding="utf-8",
            )
            code, out = self._run("sync", "--root", tmp, "--agents", "claude-code")
            self.assertEqual(code, 0, out)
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
            # delete the skill and clean
            (root / "skills" / "demo-skill" / "SKILL.md").unlink()
            (root / "skills" / "demo-skill").rmdir()
            code, out = self._run("clean", "--root", tmp)
            self.assertEqual(code, 0, out)
            self.assertNotIn("skillbridge: demo-skill", agents_md.read_text())


if __name__ == "__main__":
    unittest.main()
