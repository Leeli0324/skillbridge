---
name: release-notes-writer
description: |
  Turn a git history into crisp, user-facing release notes.
  Use when the user asks for release notes, a changelog entry,
  or "what changed since the last release".
license: MIT
version: 1.0.0
tags: [release, changelog, writing]
globs: []
always: false
allowed-tools: []
when-to-use: "Before a release or tag"
---

# Release Notes Writer

## Purpose

Convert raw commit history into release notes a non-engineer can read:
grouped by impact, written in user language, with breaking changes first.

## When to use

- The user asks for release notes, a changelog, or a release summary.
- A tag or release is about to be cut.

## Instructions

1. Collect commits since the last tag (or the given range).
2. Classify each commit: Breaking / Feature / Fix / Performance / Chore.
   NEVER invent changes that are not in the history.
3. Drop pure Chore commits (CI, formatting) unless they affect users.
4. Write one line per change: past tense, user-visible outcome,
   no jargon ("deps", "refactor", "bump" are banned).
5. Put breaking changes in their own "⚠️ Breaking changes" section
   with migration steps when the diff reveals them.
6. Prefix with a one-sentence summary of the release's theme.

## Output

Markdown release notes: theme summary, then sections for Breaking /
Features / Fixes / Performance, plus a footer crediting contributors
from the commit authors.
