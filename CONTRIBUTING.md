# Contributing to skillbridge

Thanks for helping! The most valuable contribution right now is **a new
agent target** or **a fix for a target whose format drifted**.

## Adding a new target

1. Pick the family:

   - `SkillDirTarget` — agent has `skills/<name>/SKILL.md`:
     ```python
     SkillDirTarget("myagent", "My Agent", ".myagent/skills",
                    user_dir=".myagent/skills", fields=[...])
     ```
   - `RulesTarget` — one file per rule:
     ```python
     RulesTarget("myagent-rules", "My Agent Rules", ".myagent/rules",
                 extension=".md")
     ```
   - `InstructionsTarget` — one merged context file:
     ```python
     InstructionsTarget("myagent-md", "My Agent (MYAGENT.md)", "MYAGENT.md")
     ```
   - Custom — subclass `Target` and override `emit(skill, scope)`.

2. Register it in the matching `build_*_targets()` list in
   `src/skillbridge/targets/`.

3. Add a test asserting the emitted path + content shape in
   `tests/test_sync.py` (the registry test already ensures every target
   emits non-empty output for every scope).

4. Cite the agent's official docs in the PR description — formats change
   fast and we verify against primary sources.

5. Update the family tables in `README.md`.

## Running the tests

```bash
pip install pyyaml             # dev dependency, test-only
PYTHONPATH=src python -m unittest discover -s tests -v
```

The runtime has **zero** dependencies on Python 3.9+ — that is a core
promise. The YAML-validity tests use PyYAML but skip automatically
when it is not installed.

## Conventions

- Zero runtime dependencies, forever. That is a core promise.
- Target ids are lowercase kebab-case; keep them stable.
- Merged files MUST use the marker format from `skillbridge.merge`
  so sync stays idempotent and `clean` works.
- Never overwrite user content outside skillbridge markers, and never
  overwrite files not recorded in the ownership manifest.
- `carries` on every target MUST match what `emit` actually writes —
  the loss report is derived from it.
