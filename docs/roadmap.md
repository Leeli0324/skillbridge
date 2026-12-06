# Roadmap

Current state: 45 targets, zero runtime dependencies, MIT.

## Done (v0.2.0, 2026-12-06)

- [x] Ownership manifest (`.skillbridge/manifest.json`) — foreign and
      user-modified files are refused without `--force`.
- [x] Byte-stable idempotent merge; corrupted markers raise instead of
      truncating.
- [x] YAML-validity guarantee + PyYAML regression test over all
      targets × bundled skills.
- [x] `sync --check` (CI mode), `--force`, clean CLI error boundary.
- [x] Sidecar files copied to skill-dir targets; flagged in `--report`
      and `check` for other families.
- [x] `clean` deletes orphaned skill dirs via the manifest.
- [x] `--report` single source of truth (carries table drives both
      rendering and reporting); Claude Code re-gained `paths` +
      `when_to_use`.
- [x] Rules schemas corrected (plain Markdown for Roo/Kilo/Q/Amazon Q;
      empty globs no longer emit `**/*`).
- [x] PyPI name `skillbridge-cli`; SPDX license; project URLs;
      CI matrix 3.9/3.12/3.13 × Linux/macOS/Windows.

## Near term (v0.3)

- [ ] Follow up on research leads: Grok Build, Mistral Vibe, Pi,
      Continue, GitHub Spark, Bolt.diy (verify formats first).
- [ ] `skillbridge doctor` — report which agents are *installed* on the
      machine and whether their dirs are in sync.
- [ ] `skillbridge add-target` — scaffold a new Target class + test
      interactively.
- [ ] Rich metadata support in the canonical format: nested
      `metadata.<agent>` maps (`metadata.opencode/autoinvoke`,
      `metadata.hermes.*`, manual-only toggles per agent).
- [ ] Windows user-dir audit per target.

## Medium term (v0.4)

- [ ] Watch mode: `skillbridge sync --watch` re-syncs on SKILL.md edits.
- [ ] JSON output (`--format json`) for CI diffs.
- [ ] A hosted skills registry (opt-in): `skillbridge install <skill>`.
- [ ] Import: `skillbridge import .cursor/rules/foo.mdc` → canonical.
- [ ] Aider `.aider.conf.yml` `read:` auto-insertion (safely, with
      YAML comments as markers).

## Principles (non-negotiable)

1. Zero runtime dependencies.
2. Never overwrite files outside the ownership manifest.
3. Never touch user content outside skillbridge markers.
4. Every target verified against the agent's official docs, cited in
   `research/`; unverified targets are marked.
5. Target ids stay stable; formats that drift get fixed, not renamed.
6. `--report` and rendering share one field table — the report must
   never contradict the output.
