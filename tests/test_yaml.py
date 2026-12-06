"""P0-2 regression net: every emitted frontmatter must parse as real YAML.

Uses PyYAML when available (dev dependency, CI installs it); skips
otherwise so the zero-runtime-dependency promise is untouched.
"""

import unittest
from pathlib import Path

try:
    import yaml  # type: ignore

    HAS_YAML = True
except ImportError:  # pragma: no cover
    HAS_YAML = False

from skillbridge.frontmatter import split_frontmatter
from skillbridge.model import Skill, discover_skills
from skillbridge.targets import build_registry

REPO_ROOT = Path(__file__).parent.parent


def _skills():
    return discover_skills(REPO_ROOT)


def _yaml_blocks(content: str):
    """Every ``---...---`` frontmatter block inside emitted content."""
    data, _ = split_frontmatter(content)
    return data


@unittest.skipUnless(HAS_YAML, "PyYAML not installed (dev dependency)")
class TestYamlValidity(unittest.TestCase):
    def test_every_frontmatter_parses(self):
        """All targets × all bundled skills: emitted frontmatter must
        parse with a real YAML parser."""
        skills = _skills()
        self.assertTrue(skills)
        registry = build_registry()
        checked = 0
        for target in registry.all():
            for scope in target.scopes:
                for skill in skills:
                    for out in target.emit(skill, scope):
                        if out.source is not None or not out.content.strip():
                            continue
                        try:
                            data, _ = split_frontmatter(out.content)
                        except Exception as exc:  # noqa: BLE001
                            self.fail(
                                "{}/{} ({}) frontmatter rejected by our parser: {}".format(
                                    target.id, skill.name, scope, exc
                                )
                            )
                        if not data:
                            continue  # no frontmatter — allowed (plain rules etc.)
                        checked += 1
                        # re-serialize the block exactly as emitted and feed
                        # it to a REAL parser
                        block = out.content.split("---", 2)
                        if len(block) < 3:
                            continue
                        raw = block[1]
                        try:
                            yaml.safe_load(raw)
                        except yaml.YAMLError as exc:
                            self.fail(
                                "{}/{} ({}) emitted invalid YAML: {}\n---frontmatter---\n{}".format(
                                    target.id, skill.name, scope, exc, raw
                                )
                            )
        self.assertGreater(checked, 100)

    def test_globs_never_brace_or_bare_star(self):
        for target in build_registry().all():
            if target.kind != "rules" and target.id not in ("cursor-rules",):
                continue
            skill = _skills()[0]
            for scope in target.scopes:
                for out in target.emit(skill, scope):
                    if out.source is not None:
                        continue
                    for line in out.content.splitlines():
                        if line.startswith("globs:") and ("{" in line or line.endswith("*.sql") or line.endswith("*")):
                            self.fail("{} emitted bad globs line: {}".format(target.id, line))

    def test_known_frontmatter_fields_are_valid_yaml_keys(self):
        skill = _skills()[0]
        for target in build_registry().all():
            for scope in target.scopes:
                for out in target.emit(skill, scope):
                    if out.source is not None:
                        continue
                    data, _ = split_frontmatter(out.content)
                    for key, value in data.items():
                        if key == "paths" and target.id == "claude-code":
                            # claude-code maps globs -> paths as a list
                            self.assertIsInstance(value, list, (target.id, key))


if __name__ == "__main__":
    unittest.main()
