# Agent RULES / INSTRUCTIONS / CONTEXT file conventions — Group B (12 agents)

Researched 2026-11-29 for the universal skills transpiler. Scope: rules / instructions / context files **only** (SKILL.md directory mechanism is covered by a separate researcher; it is only noted here when an agent's docs mention it, one line each).

Method notes:
- `github.com`, `raw.githubusercontent.com`, `huggingface.co`, `r.jina.ai`, `developers.google.com`, and DuckDuckGo/Bing HTML endpoints were **unreachable from this sandbox** (non-public-IP / DNS failures). Where content comes from search snippets or third-party aggregators instead of official pages, it is marked accordingly.
- Docs that are SPA/Mintlify/Nextra pages often render only their nav in this sandbox; where the vendor exposes a `.md` twin or `llms.txt`, that was fetched instead and is marked.

---

## 1. GitHub Copilot — GitHub / Microsoft

**Mechanisms (5 distinct file families in 2026):**
1. Repository custom instructions — `.github/copilot-instructions.md` (always-on, all Copilot Chat surfaces incl. GitHub.com chat).
2. Path-specific instruction files — `.github/instructions/*.instructions.md` (VS Code coding agent).
3. Reusable prompt files — `.github/prompts/*.prompt.md` (slash commands).
4. Custom agents — `.github/agents/*.md` (GitHub) / `*.agent.md` (VS Code).
5. Compatible always-on files — `AGENTS.md`, `CLAUDE.md`, `GEMINI.md` (coding agent), incl. nested `AGENTS.md`.

**Paths**
| Scope | Path |
|---|---|
| Project (always-on) | `.github/copilot-instructions.md` |
| Project (path-specific) | `.github/instructions/<name>.instructions.md` |
| Project (prompts) | `.github/prompts/<name>.prompt.md` |
| Project (agents) | `.github/agents/<name>.md` (GitHub docs); VS Code detects `*.agent.md` in `.github/agents/` |
| Personal | VS Code **user profile** (prompts folder / agents); classic personal instructions `~/.github/copilot-instructions.md` (still recognized by VS Code; JetBrains uses `global-copilot-instructions` setting) |
| Org-level | configured at GitHub organization level (applies to all repos) |

**Formats**

- `.github/copilot-instructions.md`: plain Markdown, **no frontmatter**. Example:
```markdown
# Project coding guidelines
- Use PascalCase for class names and public members.
- Prefix private fields with an underscore (e.g., _logger).
- Follow the repository pattern for all data access operations.
```

- `.github/instructions/<name>.instructions.md`: YAML frontmatter **optional**; fields `applyTo` (glob pattern(s) that trigger the file), `description` (semantic matching), `name` (display name). Example:
```markdown
---
name: 'C# Backend Standards'
description: 'Coding conventions for C# backend files'
applyTo: 'src/Backend/**/*.cs'
---
# C# backend coding standards
- Use PascalCase for public members and camelCase for private fields.
- Use async/await for all I/O-bound operations.
```

- `.github/prompts/<name>.prompt.md`: frontmatter optional; `description` (shown in picker), `name` (optional), `agent`, `model`, `tools`. Variables `${file}`, `${selection}`, custom `${var}`. Invoked as `/generate-tests`. Example:
```markdown
---
description: 'Generate unit tests for the current file'
agent: 'copilot'
tools: ['search', 'read']
---
# Generate Unit Tests
Analyze the code in the active file (${file}) and generate unit tests.
```

- `.github/agents/<name>.md` / `*.agent.md`: **frontmatter required**: `description` (required), `name` (optional, defaults to filename), `tools` (optional; omit = all tools; values like `read`, `edit`, `search`, `fetch`, `terminal`, `agent`), `model` (optional, string or fallback array), `agents` (subagent names), `handoffs` (array: label/agent/prompt/send), `argument-hint`, `user-invokable` (default true), `disable-model-invocation`, `target` (`client`|`cloud`), `mcp-servers`. Body = always-on instructions for that agent. Example:
```markdown
---
description: Reviews code for security vulnerabilities and suggests improvements
tools: ['search', 'read']
---
# Security Reviewer
You are a senior security engineer. Analyze code for common security vulnerabilities
(SQL injection, XSS, auth/authz flaws, hardcoded secrets) and report findings with
severity levels. Do not modify any files. Your role is advisory only.
```

**Coexistence / precedence (highest→lowest):** manual/pinned chat instructions → `.instructions.md` files → `.github/copilot-instructions.md` → `AGENTS.md`/`CLAUDE.md` → org-level instructions. Multiple `.instructions.md`/`.prompt.md`/agent files coexist as separate files per concern.

**Activation:** instructions always-on (or by `applyTo` glob / description match); prompt files on-demand via `/`; agents selected from the agents dropdown (`/agents`).

**Sources:**
- https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/add-custom-instructions/add-repository-instructions (fetched; nav only — details below from MS Learn)
- https://docs.github.com/en/copilot/reference/custom-agents-configuration (exists; content truncated in sandbox)
- https://learn.microsoft.com/en-us/training/modules/configure-customize-github-copilot-visual-studio-code/3-customize-copilot-responses-instruction-files (fetched, full)
- https://learn.microsoft.com/en-us/training/modules/configure-customize-github-copilot-visual-studio-code/4-create-custom-github-copilot-agents (fetched, full)
- https://github.blog/changelog/2025-08-28-copilot-coding-agent-now-supports-agents-md-custom-instructions/ (fetched, full — coding agent also reads `AGENTS.md`, `.github/copilot-instructions.md`, `.github/instructions/**.instructions.md`, `CLAUDE.md`, `GEMINI.md`)
- https://code.visualstudio.com/docs/agent-customization/… (custom-instructions / custom-agents / prompt-files; exist, content truncated in sandbox)

**Confidence: HIGH** for all five families. Minor conflict: VS Code now documents `*.agent.md` extension while GitHub docs historically used `*.md` in `.github/agents/` — both coexist.
**SKILL.md:** yes — VS Code "agent skills" use `SKILL.md` (separate researcher).

---

## 2. Windsurf (Cascade) — Cognition (docs moved from Codeium; docs.windsurf.com now redirects to docs.devin.ai)

**Mechanism:** Cascade **Memories & Rules** (rules are user-defined; memories are auto-generated). Related: Skills and Workflows (out of scope here, but see SKILL.md note).

**Paths**
| Scope | Path |
|---|---|
| Project rules | `.windsurf/rules/*.md` — also discovered in any subdirectory of the workspace and in parent directories up to the git root |
| Global rules | `~/.codeium/windsurf/rules/<rule-name>.md` |
| Global always-on rules | `~/.codeium/windsurf/memories/global_rules.md` (plain text, no frontmatter, always active) |
| Enterprise system rules | macOS `/Library/Application Support/Windsurf/rules/*.md`; Linux/WSL `/etc/windsurf/rules/*.md`; Windows `C:\ProgramData\Windsurf\rules\*.md` |

**Format:** plain Markdown. Optional YAML frontmatter: `description` (required for auto/glob modes), `trigger` (`manual` | `always` | `model_decision` | `glob`), `globs` (array). Limit **12,000 characters per rule file**. Example:
```markdown
---
description: Python coding standards and style guidelines. Use when writing or reviewing Python code.
trigger: glob
globs: ["*.py", "**/*.py"]
---
# Python Coding Guidelines
- Use type hints for all function parameters and return values
- Follow PEP 8
- Use early returns when possible
```
`global_rules.md` needs no frontmatter (plain bullets/markdown; XML tags like `<coding_guidelines>…</coding_guidelines>` suggested for grouping).

**Coexistence:** one file per rule; multiple files in `.windsurf/rules/` (and global `rules/`); deduplicated when multiple workspaces open; system rules merge with (do not override) user rules.

**Activation:** per-file via trigger: always-on / glob-matched / model decision (description) / manual `@rule-name` mention.

**Sources:**
- https://docs.devin.ai/windsurf/plugins/cascade/memories (+ `.md` twin; fetched — confirms `.windsurf/rules`, `global_rules.md`, discovery, 12k limit, system rules)
- Frontmatter keys (`trigger`/`globs`) from third-party aggregator [compound-plugin Windsurf spec](https://cdn.jsdelivr.net/npm/@every-env/compound-plugin@2.66.1/docs/specs/windsurf.md) (fetched; cites official docs + local file analysis, Feb 2026)

**Confidence: HIGH** for paths; **MEDIUM** for exact frontmatter keys (aggregator, not confirmed on the official page I could read).
**SKILL.md:** yes — `.windsurf/skills/<name>/SKILL.md`, `~/.codeium/windsurf/skills/<name>/SKILL.md` (name + description frontmatter).

---

## 3. Jules — Google

**Mechanism:** project instructions file **`JULES.md`** at the repository root (plus AGENTS.md compatibility observed in the wild).

**Paths**
| Scope | Path |
|---|---|
| Project | `JULES.md` (repo root) |
| Personal | no official doc confirmed (sandbox could not reach developers.google.com/jules) |

**Format:** plain Markdown, project-specific instructions/architecture/coding standards. No frontmatter documented. Example (representative, third-party standard):
```markdown
# Project Instructions

## Architecture
- This is a monorepo: services in services/, shared libs in libs/.
- All services are Go; use the internal/grpc layout.

## Coding standards
- Always add tests next to the code.
- Commit messages follow Conventional Commits.
```

**Coexistence:** single merged file; community repos sometimes add `AGENTS.jules.md`; a `.jules/` directory (e.g. `.jules/env.md`) appears in community projects — unverified against official docs.

**Activation:** always-loaded project context (per third-party description of JULES.md).

**Sources / caveat:** Official docs live at `https://developers.google.com/jules/...` — **unreachable from this sandbox** (4 attempts: DNS/network errors). Facts above rest on:
- https://github.com/api-evangelist/jules-md (third-party standard doc for JULES.md; github.com blocked, description via search snippet)
- community repos using `JULES.md` / `AGENTS.jules.md` (snippets only)

**Confidence: LOW.** Conflicts: unknown whether Jules prefers `JULES.md` or `AGENTS.md` first; whether `JULES.md` supports frontmatter/sections is unconfirmed; personal-level file unknown.
**SKILL.md:** unconfirmed.

---

## 4. Qwen Code — Alibaba (QwenLM)

**Mechanism:** **Rules** (规则), plus the always-on memory/instruction file **`QWEN.md`**.

**Paths**
| Scope | Path |
|---|---|
| Project rules | `.qwen/rules/*.md` (confirmed by QwenLM/qwen-code PR #3339 "path-based context rule injection from `.qwen/rules/`") |
| Project always-on | `QWEN.md` at project root (canonical sample ships in repo: `hello/QWEN.md`) |
| User rules | `~/.qwen/rules/` (community-reported; docs "storage locations" section could not be extracted from the rendered page in this sandbox) |

**Format:** plain Markdown; Claude Code-style optional YAML frontmatter (`description`, `globs`, `alwaysApply` expected — exact keys on the official Rules page could not be read). Example (representative; verify against docs):
```markdown
---
description: React component conventions
alwaysApply: true
---
# React rules
- Use functional components and hooks only.
- PropTypes/TS interfaces for all props.
```
`QWEN.md` = plain markdown, always loaded (like CLAUDE.md).

**Coexistence:** per-rule files in `.qwen/rules/` + single `QWEN.md`.

**Activation:** docs page exists (`/users/features/rules/`) describing storage + (per ja/ko page anchors) extension rules; activation modes (always/globs/description/manual) not verified in sandbox.

**Sources:**
- https://qwenlm.github.io/qwen-code-docs/en/users/features/rules/ (fetched; nav only — content truncated by Nextra page weight)
- https://github.com/QwenLM/qwen-code/pull/3339 (snippet: `.qwen/rules/` injection)
- https://github.com/QwenLM/qwen-code/tree/main/hello/QWEN.md (snippet: canonical QWEN.md sample)

**Confidence: MEDIUM** (paths high; frontmatter/activation medium; user-level path medium). Page body should be re-fetched with a full browser to confirm.
**SKILL.md:** yes — Qwen Code has a Skills feature page (separate researcher).

---

## 5. Trae — ByteDance

**Mechanism:** **Rules** (规则). Also compatible with `AGENTS.md`, `CLAUDE.md`, `CLAUDE.local.md` (opt-in via Settings > Rules toggles).

**Paths**
| Scope | Path |
|---|---|
| Project rules | `.trae/rules/*.md` (nested subfolders supported, max **3 levels**; also any subdirectory's `.trae/rules/` loads when files under it are touched) |
| Global rules | macOS/Linux: `~/.trae-cn/user_rules` (CN build); Windows: `%userprofile%\.trae-cn\user_rules` (international build presumably `~/.trae/user_rules` — EN docs page is the same content) |
| Commit-message rules | `.trae/rules/git-commit-message.md` (auto-generated) |

**Format:** Markdown with YAML frontmatter: `alwaysApply` (bool), `description` (for 智能生效/model-decision), `globs` (comma-separated patterns, for 指定文件生效/file-match), `scene: git_message` (commit rules). Content below the `---`. Example:
```markdown
---
alwaysApply: true
---
- 所有回答都使用中文表述。
- 超过 20 行的代码优先考虑抽象或聚合。
```
File-match example: `alwaysApply: false` + `globs: *.js,src/**/*.ts`; model-decision: `alwaysApply: false` + `description: 编写 React 组件的测试代码时，使用该规则`; manual: `alwaysApply: false`, invoked with **@Rule** in chat.

**Coexistence:** per-rule files, flat or nested ≤3 levels; subdirectory `.trae/rules/` dirs for module-scoped rules.

**Activation:** 始终生效 (always) / 指定文件生效 (globs) / 智能生效 (description, AI decides) / 手动触发 (@Rule). @Rule mention has highest priority.

**Limits:** all rules incl. AGENTS.md/CLAUDE.md/CLAUDE.local.md ≤ **32 KB** total.

**Sources:** https://docs.trae.cn/ide_rules?lang=zh (fetched, full) · https://docs.trae.ai/ide/rules (EN; redirects to migration page in sandbox)

**Confidence: HIGH** (paths, frontmatter keys, limits all from official docs). Minor: global-rules dir name (`user_rules`) confirmed for CN build only.
**SKILL.md:** yes — Trae has Skills (技能) feature page (separate researcher).

---

## 6. Kiro — AWS

**Mechanism:** **Steering** — persistent markdown context files. (No `KIRO.md` file convention in current docs — see conflicts.)

**Paths**
| Scope | Path |
|---|---|
| Workspace steering | `.kiro/steering/*.md` (foundation files `product.md`, `tech.md`, `structure.md` auto-included; custom files e.g. `api-standards.md`) |
| Global steering | `~/.kiro/steering/*.md` (workspace wins on conflict; team deployment via MDM/GPO) |
| AGENTS.md | root, subdirectories, and `~/.kiro/steering/` — always included, no inclusion modes |

**Format:** plain Markdown; optional YAML frontmatter (`inclusion`, plus mode-specific fields). Frontmatter must be the very first content (no blank line before `---`). Examples:
```markdown
---
inclusion: always
---
# API standards
- REST, JSON:API style responses; 404 for missing resources.
```
```markdown
---
inclusion: fileMatch
fileMatchPattern: ["**/*.ts", "**/*.tsx"]
---
```
```markdown
---
inclusion: auto
name: api-design
description: REST API design patterns and conventions. Use when creating or modifying API endpoints.
---
```
`inclusion: manual` files are pulled in via `#steering-file-name` in chat or as slash commands. File references `#[[file:path/to.md]]` embed workspace files.

**Coexistence:** one file per topic (docs recommend one domain per file); all discovered files merge; `AGENTS.md` discovered hierarchically.

**Activation:** `always` (default) / `fileMatch` (glob) / `manual` (#-mention + `/` command) / `auto` (description match + `/` command). CLI V3 supports all four; V1/V2 partial. Custom agents must opt in via `"resources": ["file://.kiro/steering/**/*.md"]`.

**Sources:** https://kiro.dev/docs/steering/ and https://kiro.dev/docs/steering.md (fetched, full) · https://kiro.dev/llms.txt (fetched; complete page list — no KIRO.md page exists)

**Confidence: HIGH.** Conflict/negative finding: **`KIRO.md` is NOT documented** in kiro.dev docs (2026-11); earlier community references to `KIRO.md` appear obsolete — a transpiler targeting Kiro should emit steering files (`product.md`/`tech.md`/`structure.md`/custom `.md`) or `AGENTS.md`, not `KIRO.md`.
**SKILL.md:** yes — Kiro "Agent Skills" uses the open Agent Skills standard (separate researcher).

---

## 7. Augment Code

**Mechanism:** **Rules & Guidelines** (Agent and Chat), plus workspace guidelines and system-prompt files.

**Paths**
| Scope | Path |
|---|---|
| Workspace rules | `.augment/rules/*.md` (and `.mdc`), workspace root only |
| User rules | `~/.augment/rules/` (always `always_apply`, frontmatter ignored) |
| Workspace guidelines | `.augment-guidelines` (single file, repo root, auto-imported as rules) |
| Hierarchical | `AGENTS.md` / `CLAUDE.md` in any subdirectory (AGENTS.md wins if both) |
| User guidelines (VS Code) | `~/.augment/user-guidelines.md` |
| System prompt | `.augment/SYSTEM.md` (replace) / `.augment/APPEND_SYSTEM.md` (append); user variants in `~/.augment/` |

**Format:** Markdown with YAML frontmatter — `type: always_apply | agent_requested | manual` (default `always_apply`; CLI snake_case; IDE UI labels Always/Auto/Manual), `description` (required for `agent_requested`). Example:
```markdown
---
type: always_apply
---
# TypeScript Guidelines
- Use strict mode in all TypeScript files
- Define explicit return types for all functions
```
```markdown
---
type: agent_requested
description: React component development patterns and best practices
---
# React Component Guidelines
- Use functional components with hooks
```

**Coexistence:** per-rule files; `$rule-name` manual rules; `--rule <file|dir>` CLI flag adds extra always-applied rules.

**Activation:** always / auto (description-based agent decision) / manual (`$rule-name` in CLI, `@`-mention in IDE).

**Limits:** user guidelines 24,576 chars; workspace guidelines+rules 49,512 chars (order: manual, always+auto, `.augment-guidelines`).

**Sources:** https://docs.augmentcode.com/setup-augment/guidelines.md (fetched, full) · https://docs.augmentcode.com/cli/rules.md (fetched, full; Auggie 1.x) · https://docs.augmentcode.com/cli/v0/rules (0.x)

**Confidence: HIGH.**
**SKILL.md:** yes — Auggie Skills follow agentskills.io spec (separate researcher).

---

## 8. Zed

**Mechanism:** **Agent Instructions** (always-on context). Zed's old "Rules" were replaced: on-demand Rules → Skills; always-on Rules → instructions.

**Paths**
| Scope | Path |
|---|---|
| Personal | `~/.config/zed/AGENTS.md` (Windows: `%APPDATA%\Zed\AGENTS.md`) |
| Project | first match in: `.rules`, `.cursorrules`, `.windsurfrules`, `.clinerules`, `.github/copilot-instructions.md`, `AGENT.md`, `AGENTS.md`, `CLAUDE.md`, `GEMINI.md` |

**Format:** plain Markdown, no frontmatter. Example:
```markdown
# Repository conventions
- Use snake_case for Python files and functions.
- Prefer the project's existing error-handling pattern.
- Keep commits small and focused.
```

**Coexistence:** one project file (first match only); project overrides personal on conflict. Compatibility loading table documented (AGENTS.md, CLAUDE.md, .github/copilot-instructions.md).

**Activation:** always-on for the relevant project.

**Sources:** https://zed.dev/docs/ai/instructions (fetched, full) · https://github.com/zed-industries/zed/blob/main/docs/src/ai/rules.md (blocked; snippet only)

**Confidence: HIGH.**
**SKILL.md:** yes — Zed Skills (separate researcher).

---

## 9. Goose — Block (now under AAIF; docs at goose-docs.ai, formerly block.github.io/goose)

**Mechanism:** context files **`.goosehints`** + **`AGENTS.md`** (default context files) + per-turn **Persistent Instructions** (env vars). A `.goose/rules/` directory is **not** documented in current (2026) docs.

**Paths**
| Scope | Path |
|---|---|
| Global hints | `~/.config/goose/.goosehints` |
| Local hints | `.goosehints` in working directory and nested directories (loaded lazily when files there are accessed) |
| Default context files | `AGENTS.md` then `.goosehints`, at each directory level (global dir: `~/.config/goose/`) |
| Custom filenames | `CONTEXT_FILE_NAMES='["CLAUDE.md",".cursorrules","project_rules.txt"]'` env var (JSON array; replaces default list) |
| Persistent instructions | `GOOSE_MOIM_MESSAGE_TEXT` / `GOOSE_MOIM_MESSAGE_FILE` (e.g. `~/.goose/guardrails.md`), re-read every turn, 64 KB cap |

**Format:** plain text/markdown, no frontmatter. `@filename.md` lines inline-include a file; bare paths are optional references. Example `.goosehints`:
```
This is a React + TypeScript project using Vite.
@README.md
@docs/development-setup.md
Always run tests before committing: `npm test`
Use conventional commits for all changes.
```

**Coexistence:** root + nested `.goosehints`/`AGENTS.md` files; all found files are combined (nested load in directory order); local overrides global.

**Activation:** loaded at session start (nested files during session); persistent instructions injected every turn.

**Sources:** https://goose-docs.ai/docs/guides/context-engineering/using-goosehints/ (fetched, full) · https://goose-docs.ai/docs/guides/context-engineering/using-persistent-instructions/ (fetched, full) · sitemap confirms page set. block.github.io/goose now 404s/redirects to goose-docs.ai.

**Confidence: HIGH for current state.** Negative finding: the `.goose/rules/` path in the research brief could not be confirmed against current docs — likely from an older/community source; do not target it.
**SKILL.md:** yes — Goose Agent Skills/recipes (separate researcher).

---

## 10. Factory (factory.ai) — "Droid" CLI harness

**Mechanism:** **Custom slash commands** (`.factory/commands`). Docs state: *"For new reusable workflows, prefer Skills; existing `.factory/commands` files keep working."* No documented rules/instructions file convention beyond commands (AGENTS.md support not documented in fetched pages).

**Paths**
| Scope | Path |
|---|---|
| Workspace commands | `<repo>/.factory/commands/**` (recursive; overrides personal same-slug) |
| Personal commands | `~/.factory/commands/**` |

**Format:** a file is registered if it ends `.md` or its first line is a `#!` shebang. Filenames slugify to `/command-name` (`Code Review.md` → `/code-review`). Optional YAML frontmatter: `description` (picker summary), `argument-hint` (usage hint). `$ARGUMENTS` expands to everything after the command; **no** `$1`/`$2` placeholders. Example:
```markdown
---
description: Send a structured code review checklist
argument-hint: <branch-or-PR>
---
Review `$ARGUMENTS` and respond with:
1. Summary of what changed and why it matters.
2. Correctness checks: tests, edge cases, and regressions.
3. Risks: security, performance, or migration concerns.
4. Follow-up TODOs with file paths and owners.
```
Executable commands (shebang scripts) receive positional `$1…` and their stdout (≤64 KB) is posted back to the chat.

**Coexistence:** one file per command; recursion supported; `/commands` manager; import from `.agents/commands` and `.claude/commands` (repo root and `~`).

**Activation:** on-demand `/command-name optional-args`.

**Sources:** https://docs.factory.com/harness/custom-slash-commands.md (fetched, full; docs.factory.ai redirects to docs.factory.com)

**Confidence:** HIGH for commands; **LOW/UNCONFIRMED** for a dedicated rules file (none found in docs).
**SKILL.md:** yes — Factory Droid Skills are the recommended mechanism (separate researcher).

---

## 11. Qoder — Alibaba

**Mechanism:** **Rules** (project + user). AGENTS.md compatible (auto-recognized; rules take precedence on conflict).

**Paths**
| Scope | Path |
|---|---|
| Project rules | `.qoder/rules/` (per-rule `.md` files; shared via git; `.gitignore` the dir for local-only) |
| User rules | created in IDE Settings; storage path not documented |

**Format:** Markdown; rules carry per-type metadata (frontmatter generated by the IDE: expected keys `type`/`description`/`globs` — exact keys not shown in fetched docs page). Rule types:
| Type | Activation |
|---|---|
| Apply Manually | `@rule` in Chat/inline chat |
| Model Decision | AI matches rule `description` in Agent Mode |
| Always Apply | all Chat/Inline Chat |
| Specific Files | wildcards, e.g. `*.md`, `src/*.java` (comma-separated) |

Limits: **100,000 characters total across all active rule files**; natural language only. Representative file:
```markdown
---
type: always
---
- 遵循阿里巴巴 Java 开发手册。
- 所有新代码必须附带单元测试。
```

**Coexistence:** per-rule files in `.qoder/rules/`; AGENTS.md merged alongside.

**Sources:** https://docs.qoder.com/user-guide/rules.md (fetched, full) · https://docs.qoder.com/llms.txt (fetched)

**Confidence:** HIGH for directory + types + limits; **MEDIUM** for exact frontmatter keys (IDE-generated, not printed in docs).
**SKILL.md:** yes — Qoder Skills (separate researcher).

---

## 12. Warp (agent mode)

**Mechanism:** **Rules** — Global Rules and Project Rules.

**Paths**
| Scope | Path |
|---|---|
| Project rules | `AGENTS.md` at repo root (default) — or `WARP.md` (legacy, still supported; `WARP.md` wins if both present); subdirectory `AGENTS.md` supported. `/init` generates it; `/init` can also *link* an existing external rules file: `CLAUDE.md`, `.cursorrules`, `AGENT.md`, `GEMINI.md`, `.clinerules`, `.windsurfrules`, `.github/copilot-instructions.md` |
| Global rules | stored in **Warp Drive** (server-side), managed via UI (Warp Drive > Personal > Rules > Global, `/add-rule`); **not a local file convention** |

**Format:** plain Markdown, no frontmatter. Filename must be ALL-CAPS (`AGENTS.md`, not `agents.md`). Content is prepended to prompts — keep lean (500+ lines → run prompt optimizer). Example:
```markdown
# Project rules
- Use pnpm, not npm, for all package management.
- Follow the Dockerfile apt-get pattern from the Python/GCC example.
- Branch naming: feature/<ticket-id>-<slug>.
```

**Coexistence:** single project file (+ optional per-directory files); precedence: current subdir file > root file > Global Rules.

**Activation:** always applied for the project/directory; Global Rules across all projects. Rules shown as References in agent responses.

**Sources:** https://docs.warp.dev/agents/capabilities/rules.md (fetched, full) · https://docs.warp.dev/_llms-txt/agents.txt (fetched) · https://docs.warp.dev/guides/configuration/creating-rules-for-agents.md (video transcript)

**Confidence: HIGH.**
**SKILL.md:** yes — Warp Skills (separate researcher).

---

## Cross-agent cheat sheet (for the transpiler)

| Agent | Per-rule files (directory) | Single merged file | Frontmatter | Activation selector |
|---|---|---|---|---|
| Copilot | `.github/instructions/*.instructions.md` | `.github/copilot-instructions.md`, `AGENTS.md` | yes (instructions/prompts/agents) | always · `applyTo` glob · description |
| Windsurf | `.windsurf/rules/*.md`, `~/.codeium/windsurf/rules/` | `memories/global_rules.md` | yes (optional) | `trigger` + `globs` |
| Jules | — | `JULES.md` | none documented | always (unconfirmed) |
| Qwen Code | `.qwen/rules/*.md` | `QWEN.md` | yes (expected) | unverified |
| Trae | `.trae/rules/*.md` (≤3 levels) | — | yes (`alwaysApply`/`globs`/`description`/`scene`) | always · globs · description · @Rule |
| Kiro | `.kiro/steering/*.md`, `~/.kiro/steering/` | — | yes (`inclusion`) | always · fileMatch · #manual · auto |
| Augment | `.augment/rules/*.md`, `~/.augment/rules/` | `.augment-guidelines`, `AGENTS.md` | yes (`type`) | always · auto · $manual |
| Zed | — | `AGENTS.md` (`~/.config/zed/`), `.rules` etc. | none | always |
| Goose | — | `.goosehints`, `AGENTS.md` (nested) | none | always (+ env-var per-turn text) |
| Factory | `.factory/commands/*.md` (commands) | — | yes (optional) | on-demand `/slug` |
| Qoder | `.qoder/rules/` | — | yes (expected) | @rule · model · always · globs |
| Warp | — | `AGENTS.md`/`WARP.md` (+subdir) | none | always (global rules via UI) |

Negative / unconfirmed findings: `KIRO.md` (not in Kiro docs — use `.kiro/steering/` + `AGENTS.md`); `.goose/rules/` (not in current Goose docs); Factory rules file (none); Jules everything beyond `JULES.md` (official docs unreachable); Qwen Code + Qoder exact frontmatter keys (need a full browser pass).
