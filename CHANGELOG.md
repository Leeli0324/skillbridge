# Changelog

All notable changes to this project are documented here.

## [0.2.1] - 2026-12-06

Follow-up to the second external review. v0.2.0 was published against a
stale tree (the uploaded repo still contained v0.1.0 sources), so this
release exists to make the published code match the published docs, and
fixes the remaining findings.

### Fixed

- **YAML 1.2 scalar semantics**: only `true`/`false` are booleans
  (`no`/`yes` stay strings); numbers stay strings, so versions like
  `1.10` are not mangled into floats.
- **Inline comments**: `name: x # comment` now parses as `x`.
- **`Skill.always` type safety**: a quoted `"false"` can no longer
  become `True` through truthiness.
- **`clean` path probing**: `Target.merged_path(scope)` replaces the
  dummy-skill probing hack.
- **Version single source**: `pyproject.toml` reads
  `skillbridge.__version__` via `dynamic = ["version"]`.
- **Packaging**: `setuptools>=77` (required by the SPDX `license = "MIT"`
  string).
- **Test coverage hole**: direct tests for renderers (yaml helpers,
  field mapping, globs list, plain rules) — 68 tests total.

## [0.2.0] - 2026-12-06

Hardening release after an external code review. No breaking changes to
the canonical format; CLI gains safety flags.

### Fixed (P0)

- **YAML validity**: every emitted frontmatter is now guaranteed to
  parse with a real YAML parser (scalars quoted unless provably
  plain-safe, globs always quoted lists, multiline descriptions
  collapsed). Regression-tested against all targets × bundled skills.
- **Idempotency**: re-running `sync` is byte-stable; merged files no
  longer grow blank lines per run. Regression test: two syncs → zero
  diff.
- **Silent overwrites**: a `.skillbridge/manifest.json` ownership
  manifest now tracks every written file (content hash). Foreign files
  and user-modified files are refused with `[conflict]` unless
  `--force` is passed.
- **`.agents/skills` shadowing**: two targets emitting different content
  to the same path now raise an error naming both targets; the
  `antigravity` target no longer duplicates the project-level
  `agents-standard` path (user scope only).

### Fixed (P1)

- `check` and `sync` no longer crash on one invalid skill; broken
  skills are reported and skipped, others still sync.
- CLI boundary catches errors (unknown target, corrupted markers,
  invalid skills) and exits 2 with a message instead of a traceback.
- Sidecar files (`scripts/`, `references/`, `assets/`) are copied
  verbatim to skill-dir targets; `--report` flags them as dropped for
  rules/instructions targets.
- `clean` deletes orphaned skill directories (via the manifest) in
  addition to stripping merged blocks; refuses user-modified orphans
  without `--force`.
- `--report` now derives from the same field table the renderers use
  (single source of truth); Claude Code target re-gained `paths` and
  `when_to_use` mapping.
- Rules schemas corrected: Roo/Kilo/Amazon Q/Qwen rules are plain
  Markdown (no Cursor-style frontmatter); empty `globs` no longer
  emit `**/*` (which made rules always-on).
- Merged files with a missing close marker abort with an error instead
  of truncating user content.
- `ClineRulesTarget` kind corrected to `rules`.

### Added

- `skillbridge sync --check`: exits 1 when the tree drifts (CI mode).
- `skillbridge sync --force` / `clean --force`.
- PyPI package renamed to `skillbridge-cli` (the `skillbridge` name on
  PyPI belongs to an unrelated EDA project); the command stays
  `skillbridge`.
- CI matrix: Python 3.9/3.12/3.13 × Linux/macOS/Windows + release job.
- pyproject metadata: SPDX license, project URLs, classifiers, `dev`
  extra (PyYAML).
- 54 tests (was 38), including YAML-validity, idempotency, conflict,
  and manifest tests.

## [0.1.0] - 2026-11-29

Initial release: 45 targets, zero dependencies, loss-aware `--report`,
marker-based merged instructions, bilingual README, research corpus.
