# skillbridge

**Write one skill. Ship it to every agent.**

A zero-dependency CLI that compiles a single canonical `SKILL.md` into
the native skill/rule/instruction formats of **45 targets across the
major AI coding agents** — Claude Code, Cursor, Codex, Gemini CLI,
OpenCode, Amp, Cline, Roo Code, Kilo Code, Crush, OpenClaw, Hermes
Agent, GitHub Copilot, Windsurf, Jules, Qwen Code, Trae, Kiro, Augment,
Zed, Goose, Factory, Qoder, Warp, Aider, Kimi CLI, CodeBuddy, Junie,
WorkBuddy, Amazon Q, AntiGravity, and the cross-agent
[agentskills.io](https://agentskills.io) standard directory.

[English](README.md) | [中文](README.zh-CN.md)

[![ci](https://github.com/leeli0324/skillbridge/actions/workflows/ci.yml/badge.svg)](https://github.com/leeli0324/skillbridge/actions)
[![license: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![python: 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/)

---

## Why

Every coding agent grew its own skill system in 2025–2026:

| Agent | Where skills live |
|---|---|
| Claude Code | `.claude/skills/<name>/SKILL.md` |
| Cursor | `.cursor/skills/<name>/SKILL.md` + `.cursor/rules/*.mdc` |
| Codex | `.agents/skills/<name>/SKILL.md` (+ legacy `.codex/skills/`) |
| Gemini CLI | `.gemini/skills/<name>/SKILL.md` (name+description *only*) |
| Copilot | `.github/skills/`, `copilot-instructions.md`, `.github/agents/`, `.github/prompts/` |
| Cline | no SKILL.md at all — rules with `paths:` + workflows |
| Aider | no SKILL.md at all — conventions + `read:` config |
| Kiro | `.kiro/skills/` + steering files with `inclusion:` |
| ... | ... |

Maintaining the same skill for 20+ agents by hand means 20 copies that
drift apart. **skillbridge keeps one source of truth and renders the
rest** — including agents that don't have a skills system at all.

```bash
# one canonical skill, one command:
skillbridge sync
# -> .claude/skills/..., .cursor/rules/..., AGENTS.md, JULES.md, ...
```

## Quickstart

```bash
# install (no dependencies)
pip install skillbridge        # or: git clone + PYTHONPATH=src

# scaffold a new skill
skillbridge init sql-query-reviewer

# edit skills/sql-query-reviewer/SKILL.md, then ship it everywhere:
skillbridge sync               # project-level, all agents
skillbridge sync --scope user  # also install into your ~/ agent dirs
skillbridge sync --agents claude-code,cursor,copilot-instructions

# see what would be written without writing:
skillbridge sync --dry-run

# see exactly which fields survive in each agent (loss-aware report):
skillbridge sync --report

# validate your skills:
skillbridge check

# remove blocks left by deleted skills:
skillbridge clean
```

Run `skillbridge list` for the full support matrix.

## Example: one SQL-review skill → every agent

Start from the canonical skill
[`skills/sql-query-reviewer/SKILL.md`](skills/sql-query-reviewer/SKILL.md):

```markdown
---
name: sql-query-reviewer
description: Review SQL queries, migrations and ORM query code for correctness, performance and injection risk. Use when the user asks to review, optimize, explain or write SQL, when a PR touches migrations, or when a query is slow.
license: MIT
version: 1.0.0
tags: [database, sql, review, performance]
globs: ["**/*.sql", "**/migrations/**", "**/*.prisma"]
always: false
allowed-tools: []
when-to-use: "On PRs touching .sql, migrations, or ORM query code"
---

# SQL Query Reviewer

## When to use
- The user asks to review, optimize, explain, or write SQL.
- ...

## Instructions
1. ...
```

Run `skillbridge sync` and it lands in every agent's native dialect:

```text
demo/
├── .claude/skills/sql-query-reviewer/SKILL.md       # Claude Code
├── .cursor/skills/sql-query-reviewer/SKILL.md       # Cursor (paths: not globs:)
├── .cursor/rules/sql-query-reviewer.mdc             # Cursor rules
├── .codex/skills/sql-query-reviewer/SKILL.md        # Codex (space-delimited allowed-tools)
├── .gemini/skills/sql-query-reviewer/SKILL.md       # Gemini (name+description only)
├── .agents/skills/sql-query-reviewer/SKILL.md       # agentskills.io standard (12+ agents)
├── .kiro/skills/ + .kiro/steering/sql-query-reviewer.md  # Kiro (inclusion: fileMatch)
├── .windsurf/rules/sql-query-reviewer.md            # Windsurf (trigger: glob)
├── .augment/rules/sql-query-reviewer.md             # Augment (type: agent_requested)
├── .clinerules/sql-query-reviewer.md                # Cline rule (paths: frontmatter)
├── .clinerules/workflows/sql-query-reviewer.md      # Cline workflow (/name.md)
├── .aider/rules/sql-query-reviewer.md               # Aider convention
├── .github/copilot-instructions.md                  # Copilot (merged, always-on)
├── .github/agents/ · .github/prompts/ · .github/instructions/
├── AGENTS.md · GEMINI.md · JULES.md · QWEN.md · QODER.md · CRUSH.md · .goosehints
└── ... (45 targets in total)
```

The **same skill** rendered in three different dialects:

Cursor rules (`.mdc`) — brace-expanded globs:

```markdown
---
description: Review SQL queries, migrations and ORM query code for ...
globs: {**/*.sql,**/migrations/**,**/*.prisma}
alwaysApply: false
---
# SQL Query Reviewer
...
```

Kiro steering — `inclusion: fileMatch` replaces `always`/`globs`:

```markdown
---
inclusion: fileMatch
fileMatchPattern: ["**/*.sql", "**/migrations/**", "**/*.prisma"]
---
# SQL Query Reviewer
...
```

Gemini CLI — the strictest dialect, only `name` + `description`:

```markdown
---
name: sql-query-reviewer
description: Review SQL queries, migrations and ORM query code for ...
---
# SQL Query Reviewer
...
```

And `sync --report` makes each agent's trade-offs explicit instead of
silent:

```text
  claude-code     sql-query-reviewer  carries [name, description, license, allowed-tools]; drops [version, tags, globs, always, when-to-use]
  cursor          sql-query-reviewer  carries [name, description, globs]; drops [license, version, tags, always, allowed-tools, when-to-use]
  gemini          sql-query-reviewer  carries [name, description]; drops [license, version, tags, globs, always, allowed-tools, when-to-use]
  kiro-steering   sql-query-reviewer  carries [description, globs, always]; drops [name, license, version, tags, allowed-tools, when-to-use]
  aider-rules     sql-query-reviewer  carries [description]; drops [name, license, version, tags, globs, always, allowed-tools, when-to-use]
```

## The canonical format

Your skills live in `skills/<name>/SKILL.md` — a superset of the Claude
Code SKILL.md format, so the canonical file already works in Claude
Code (and OpenClaw, GitLab Duo and others read `skills/` directly).

| Field | Required | Meaning |
|---|---|---|
| `name` | ✅ | kebab-case id; must match the folder name |
| `description` | ✅ | what the agent matches on — include "Use when..." triggers |
| `license` / `version` / `tags` | – | carried through where the target supports them |
| `globs` | – | file patterns that activate the skill/rule |
| `always` | – | also render as an always-on rule where supported |
| `allowed-tools` | – | tool allow-list hint for agents that support it |

## How it works

![architecture](docs/architecture.svg)

1. **Parse** — a tiny, zero-dependency YAML-subset parser reads the
   frontmatter (scalars, inline/block lists, block scalars).
2. **Render** — each target is one small class that maps the canonical
   skill to that agent's *documented* native shape:
   - *skill-dir* targets: re-emit `SKILL.md` with a filtered frontmatter
     (Claude Code gets only the portable subset because claude.ai
     rejects unknown keys; Gemini gets name+description only;
     Cursor gets `paths` instead of `globs`; WorkBuddy gets a
     comma-separated `allowed-tools`...);
   - *rules* targets: emit that agent's rules schema (`trigger:` for
     Windsurf, `inclusion:` for Kiro steering, `type:` for Augment and
     Qoder, `paths:` for Cline, `applyTo` for Copilot path
     instructions...);
   - *instructions* targets: append a section to the agent's merged
     context file (`AGENTS.md`, `GEMINI.md`, `JULES.md`, `.goosehints`...);
   - *no-skill agents*: Aider gets conventions files, Cline gets
     workflows, Copilot/Factory/Amazon Q get agents/prompts/commands.
3. **Merge idempotently** — merged files use
   `<!-- skillbridge: <name> -->` markers. Re-running `sync` replaces
   exactly its own blocks; your hand-written instructions are never
   touched. `clean` removes blocks of deleted skills.
4. **Report loss honestly** — `sync --report` prints which canonical
   fields survive in each target and which are intentionally dropped
   (most converters silently lose `globs`→Kiro `fileMatch` or
   `always`→Augment `type`; skillbridge says so).

## Supported agents (45 targets)

`skillbridge list` prints the live matrix. Summary:

| Family | Targets |
|---|---|
| skill-dir (18) | `claude-code`, `cursor`, `codex`, `gemini`, `opencode`, `roo`, `kilocode`, `crush`, `hermes`, `factory`, `copilot`, `agents-standard`, `kiro-skills`, `kimi`, `workbuddy`, `codebuddy`, `junie`, `antigravity` |
| rules (13) | `cursor-rules`, `windsurf`, `cline-rules`, `cline-workflows`, `roo-rules`, `kilo-rules`, `trae`, `qwen-rules`, `kiro-steering`, `augment-rules`, `qoder-rules`, `amazonq-rules`, `aider-rules` |
| instructions (14) | `copilot-instructions`, `copilot-agents`, `copilot-prompts`, `copilot-path-instructions`, `agents-md`, `gemini-md`, `jules-md`, `qwen-md`, `crush-md`, `qoder-md`, `goosehints`, `factory-commands`, `amazonq-prompts`, `junie-md` |

Every target's path and frontmatter schema is verified against the
agent's official docs; sources and confidence levels are kept in
[`research/`](research/) and regenerated when formats drift.

## Why skillbridge over the alternatives

| | skillbridge | agnostic-ai | transskill | skillforge | Vercel Skills |
|---|---|---|---|---|---|
| Canonical format | **SKILL.md-first** | own spec | own IR | own format | install-only |
| Targets | **45** | ~33 | 4–5 | 3 | 18+ (install) |
| Non-skill agents (Aider, Cline rules/workflows, Copilot instructions, Q prompts) | ✅ | partial | ❌ | ❌ | ❌ |
| Loss-aware field report per target | ✅ `--report` | capability matrix only | `diff` across 4 formats | ❌ | ❌ |
| Idempotent marker merge | ✅ | ✅ | ❌ | ❌ | n/a |
| Runtime dependencies | **zero** | Go binary | npm | npm | npm |
| Fresh 2025–26 targets (Kiro, Kimi, Junie, CodeBuddy, WorkBuddy, Zencoder, GitLab Duo...) | ✅ | partial | ❌ | ❌ | partial |

Agent formats evolve fast. If a target's convention changed, [open an
issue](https://github.com/leeli0324/skillbridge/issues) — adding or
fixing a target is ~20 lines (see CONTRIBUTING).

## Examples

Real skills you can copy as templates (also used by the test suite):

- [`skills/sql-query-reviewer`](skills/sql-query-reviewer/SKILL.md) — SQL review with `globs`
- [`skills/security-audit`](skills/security-audit/SKILL.md) — security review with `allowed-tools`
- [`skills/release-notes-writer`](skills/release-notes-writer/SKILL.md) — block-scalar description

## FAQ

**Why not just use Claude Code's SKILL.md everywhere?**
Claude Code ignores files in `.cursor/`, `.codex/`, `AGENTS.md`, etc.
And not every agent has a skills system at all — Cline, Aider, and the
Amazon Q CLI need rules/conventions/prompts. skillbridge speaks every
dialect, including the ones without a dialect.

**Does it overwrite my files?**
Only files it created, and only its own marked blocks inside merged
files. `--dry-run` shows every planned change first.

**Which fields survive where?**
Run `skillbridge sync --report`. Each agent's native format genuinely
lacks some fields (Gemini takes name+description only; Cline rules take
only `paths:` globs). The report makes that loss explicit instead of
silent.

**Can I use it in CI / a monorepo?**
Yes — `skillbridge sync --root <path>` is deterministic and safe to run
on every push; pair with `git diff` to review what changed.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Adding a target usually means:
a `SkillDirTarget`, `RulesTarget` or `InstructionsTarget` instance in
`src/skillbridge/targets/`, plus one line of tests — ~20 lines total.

## License

MIT — see [LICENSE](LICENSE).
