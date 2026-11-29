# Roadmap

Current state: 45 targets, zero dependencies, MIT.

## Done (v0.1)

- [x] 45 targets across 3 families, verified against vendor docs
      (see `research/agents-group-a|b|c.md`).
- [x] Loss-aware mapping report (`sync --report`).
- [x] Non-skill mechanism mapping: Aider conventions, Cline workflows,
      Copilot instructions/agents/prompts, Factory commands, Amazon Q
      prompts, Kiro steering.
- [x] Idempotent marker merging + `clean`.
- [x] `init` / `list` / `check` / `sync` / `clean` CLI, zero deps.

## Near term (v0.2)

- [ ] Follow up on leads from research: Grok Build, Mistral Vibe, Pi,
      Continue, GitHub Spark, Bolt.diy (verify formats first).
- [ ] `skillbridge doctor` — report which agents are *installed* on the
      machine and whether their dirs are in sync.
- [ ] `skillbridge add-target` — scaffold a new Target class + test
      interactively.
- [ ] Spec validation: description ≤1024 chars, reserved folder names
      (`synced/`), Gemini single-line enforcement warnings in `check`.

## Medium term (v0.3)

- [ ] Watch mode: `skillbridge sync --watch` re-syncs on SKILL.md edits.
- [ ] JSON output (`--format json`) for CI diffs.
- [ ] A hosted skills registry (opt-in) where teams publish canonical
      skills: `skillbridge install <registry-skill>`.
- [ ] Conversion *into* the canonical format: `skillbridge import
      .cursor/rules/foo.mdc` reverse-engineers an existing rule/skill.
- [ ] Aider `.aider.conf.yml` `read:` auto-insertion (safely, with
      YAML comments as markers).

## Principles (non-negotiable)

1. Zero runtime dependencies.
2. Never touch user content outside skillbridge markers.
3. Every target verified against the agent's official docs, cited in
   `research/`.
4. Target ids stay stable; formats that drift get fixed, not renamed.
