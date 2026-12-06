"""Direct tests for the shared renderers (P2-3 coverage gap)."""

import unittest

from skillbridge.frontmatter import split_frontmatter, yaml_scalar
from skillbridge.model import Skill
from skillbridge.targets.renderers import (
    auto_header,
    render_plain_rule,
    render_rules_file,
    render_skill_markdown,
    yaml_kv,
    yaml_list,
)


def make_skill(**over):
    fm = {
        "name": "demo-skill",
        "description": "Demo description",
        "license": "MIT",
        "version": "1.0.0",
        "tags": ["a", "b"],
        "globs": ["**/*.sql"],
        "always": False,
        "allowed-tools": ["Read"],
        "when-to-use": "on PRs",
    }
    fm.update(over)
    return Skill(
        name="demo-skill",
        description=str(fm["description"]),
        body="# Body\n\nSome text.\n",
        frontmatter=fm,
        source=None,
        folder="demo-skill",
    )


class TestYamlHelpers(unittest.TestCase):
    def test_yaml_scalar_quotes_dangerous_values(self):
        for value in ("a: b", "# hash", "- dash", "*star", "yes", "no", "true",
                      "1.0", "1.10", "{a,b}", "[a]", "|", ">", "@x", "`x"):
            out = yaml_scalar(value)
            self.assertTrue(
                out.startswith("'") or out.startswith('"'), (value, out)
            )

    def test_yaml_scalar_keeps_plain_values(self):
        for value in ("sql-query-reviewer", "Review SQL queries.", "MIT", "a/b", "v1.2.3"):
            self.assertEqual(yaml_scalar(value), value)
        # globs starting with * must be quoted (YAML alias otherwise)
        self.assertEqual(yaml_scalar("**/*.sql"), "'**/*.sql'")

    def test_yaml_list_quotes_items(self):
        out = yaml_list(["**/*.sql", "a b", "a,b"])
        self.assertTrue(out.startswith("["))
        self.assertIn("'**/*.sql'", out)
        self.assertIn("'a b'", out)
        self.assertIn("'a,b'", out)


class TestRenderers(unittest.TestCase):
    def test_skill_markdown_is_valid_yaml_and_respects_field_map(self):
        skill = make_skill()
        content = render_skill_markdown(
            skill,
            fields=["name", "description", "globs", "when-to-use"],
            field_map={"globs": "paths", "when-to-use": "when_to_use"},
        )
        data, body = split_frontmatter(content)
        self.assertEqual(data["name"], "demo-skill")
        self.assertEqual(data["paths"], ["**/*.sql"])
        self.assertEqual(data["when_to_use"], "on PRs")
        self.assertNotIn("globs", data)
        self.assertIn("# Body", body)

    def test_rules_file_omits_globs_when_empty(self):
        skill = make_skill(globs=[])
        content = render_rules_file(skill)
        data, _ = split_frontmatter(content)
        self.assertNotIn("globs", data)
        self.assertIs(data["alwaysApply"], False)

    def test_rules_file_globs_is_a_list(self):
        skill = make_skill(globs=["**/*.sql", "migrations/**"])
        data, _ = split_frontmatter(render_rules_file(skill))
        self.assertEqual(data["globs"], ["**/*.sql", "migrations/**"])

    def test_plain_rule_has_no_frontmatter(self):
        skill = make_skill()
        content = render_plain_rule(skill)
        self.assertFalse(content.startswith("---"))
        self.assertIn("> Demo description", content)

    def test_auto_header_skips_when_body_has_heading(self):
        self.assertEqual(auto_header(make_skill()), "")
        skill = make_skill()
        skill.body = "No heading body\n"
        self.assertEqual(auto_header(skill), "# Demo Skill")

    def test_yaml_kv_quotes_colons(self):
        self.assertEqual(yaml_kv("description", "a: b"), "description: 'a: b'")


if __name__ == "__main__":
    unittest.main()
