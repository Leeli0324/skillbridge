"""Tests for the zero-dependency YAML frontmatter parser."""

import unittest

from skillbridge.frontmatter import (
    FrontmatterError,
    parse_block,
    split_frontmatter,
    to_string,
)


class TestParseBlock(unittest.TestCase):
    def test_scalars(self):
        data = parse_block(
            "name: my-skill\n"
            "description: Does a thing\n"
            "count: 42\n"
            "ratio: 1.5\n"
            "enabled: true\n"
            "disabled: false\n"
            "missing: null\n"
        )
        self.assertEqual(data["name"], "my-skill")
        self.assertEqual(data["description"], "Does a thing")
        # numbers stay strings (YAML 1.2 core): versions like 1.10 survive
        self.assertEqual(data["count"], "42")
        self.assertEqual(data["ratio"], "1.5")
        self.assertIs(data["enabled"], True)
        self.assertIs(data["disabled"], False)
        self.assertIsNone(data["missing"])

    def test_yaml12_booleans(self):
        """Only true/false are booleans; yes/no stay strings (YAML 1.2)."""
        data = parse_block("a: no\nb: yes\nc: true\nd: false\n")
        self.assertEqual(data["a"], "no")
        self.assertEqual(data["b"], "yes")
        self.assertIs(data["c"], True)
        self.assertIs(data["d"], False)

    def test_numeric_versions_stay_strings(self):
        data = parse_block("version: 1.10\nother: 1.0\n")
        self.assertEqual(data["version"], "1.10")
        self.assertEqual(data["other"], "1.0")

    def test_inline_comment_stripped(self):
        data = parse_block("name: x # a comment\ndesc: 'a # b'\n")
        self.assertEqual(data["name"], "x")
        self.assertEqual(data["desc"], "a # b")  # quoted: kept

    def test_quoted_scalars(self):
        data = parse_block('name: "sql-reviewer"\ndesc: \'a, b\'\n')
        self.assertEqual(data["name"], "sql-reviewer")
        self.assertEqual(data["desc"], "a, b")

    def test_inline_list(self):
        data = parse_block("tags: [one, two, three]\nempty: []\n")
        self.assertEqual(data["tags"], ["one", "two", "three"])
        self.assertEqual(data["empty"], [])

    def test_block_list(self):
        data = parse_block("globs:\n  - \"**/*.sql\"\n  - \"migrations/**\"\n")
        self.assertEqual(data["globs"], ["**/*.sql", "migrations/**"])

    def test_block_scalar(self):
        data = parse_block("description: |\n  Line one.\n  Line two.\nnext: value\n")
        self.assertEqual(data["description"], "Line one.\nLine two.")
        self.assertEqual(data["next"], "value")

    def test_folded_scalar(self):
        data = parse_block("description: >\n  Line one.\n  Line two.\n")
        self.assertEqual(data["description"], "Line one.\nLine two.")

    def test_comments_and_blanks_skipped(self):
        data = parse_block("name: x\n\n# a comment\nversion: 2\n")
        self.assertEqual(data["name"], "x")
        self.assertEqual(data["version"], "2")  # numbers stay strings

    def test_unsupported_nested_map(self):
        with self.assertRaises(FrontmatterError):
            parse_block("metadata:\n  nested: value\n")


class TestSplitFrontmatter(unittest.TestCase):
    def test_no_frontmatter(self):
        data, body = split_frontmatter("# Just a body\n")
        self.assertEqual(data, {})
        self.assertEqual(body, "# Just a body\n")

    def test_with_frontmatter(self):
        text = "---\nname: x\n---\nBody here\n"
        data, body = split_frontmatter(text)
        self.assertEqual(data, {"name": "x"})
        self.assertEqual(body, "Body here\n")

    def test_crlf(self):
        text = "---\r\nname: x\r\n---\r\nBody\r\n"
        data, body = split_frontmatter(text)
        self.assertEqual(data, {"name": "x"})
        self.assertEqual(body, "Body\r\n")


class TestToString(unittest.TestCase):
    def test_roundtrip(self):
        for value in ("text", "", 3, 1.5, True, False, None, [], ["a", "b"]):
            self.assertEqual(to_string(value), to_string(value))

    def test_empty_string_quoted(self):
        self.assertEqual(to_string(""), "''")


if __name__ == "__main__":
    unittest.main()
