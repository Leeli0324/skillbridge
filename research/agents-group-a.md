# AI Coding Agent SKILLS File-Format Conventions — Group A (12 agents)

Research date: 2026-11-29. Purpose: feed a universal skills transpiler (one SKILL.md → many agents' native formats).

**Cross-cutting finding:** nearly all agents now converge on the open **[Agent Skills](https://agentskills.io) standard** (folder with `SKILL.md`, YAML frontmatter, optional `scripts/`, `references/`, `assets/`; progressive disclosure: only `name`+`description` load at startup, body loads on match). The standard's 6 fields: `name` (required), `description` (required), `license`, `compatibility`, `metadata`, `allowed-tools` (experimental). Each agent adds its own paths, extra frontmatter keys, and activation semantics on top.

**Sandbox note:** direct fetch of `github.com`, `raw.githubusercontent.com`, `developers.openai.com`, `learn.chatgpt.com`, `geminicli.com`, `web.archive.org`, `codelabs.developers.google.com` all failed in this sandbox. Those agents (Codex, Gemini CLI) were verified via official artifacts served from CDNs plus multiple independent secondary sources that quote the vendor docs; confidence noted per agent.

---

## 1. Claude Code (Anthropic)

- **Mechanism name:** "Skills" (custom slash *commands* have been merged into skills). Follows the agentskills.io open standard with Claude Code extensions.
- **Project-level:** `.claude/skills/<skill-name>/SKILL.md` (also nested: `<subdir>/.claude/skills/…`, monorepo-aware; parent dirs up to repo root; `--add-dir` dirs). Also `.claude/commands/*.md` (legacy, still works).
- **User/home-level:** `~/.claude/skills/<skill-name>/SKILL.md`. Enterprise: managed-settings dir `.claude/skills/`; plugins: `<plugin>/skills/`; claude.ai synced: `~/.claude/skills/synced/` (reserved name — do not use).
- **Frontmatter:** all fields optional; `name` defaults to directory name. Full field list: `name`, `description` (recommended; falls back to first non-empty body line; combined with `when_to_use`, truncated at 1536 chars in the skill listing), `when_to_use`, `disable-model-invocation`, `user-invocable`, `allowed-tools`, `disallowed-tools`, `model`, `effort`, `context`, `agent`, `background`, `hooks`, `paths`, `metadata` (must be a YAML map), `license`, `compatibility`. **Portable spec subset** (claude.ai upload / API / other agents): `name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools` — claude.ai/API **reject unknown keys**; Claude Code itself ignores them. YAML quirk: field names are lowercase-with-hyphens *except* `when_to_use` (snake_case); `metadata` must be a map, not a scalar.
- **Minimal example** (works in Claude Code and is the safe portable subset):

```yaml
---
name: summarize-changes
description: Summarizes uncommitted changes and flags anything risky. Use when the user asks what changed, wants a commit message, or asks to review their diff.
---

# Instructions
Summarize the git diff in 2–3 bullets, then list risks: missing error handling,
hardcoded values, or tests that need updating.
```

- **Activation:** description-triggered (model auto-invokes when the task matches `description`) AND manual `/skill-name`; both listed in the `/` menu. Controls: `disable-model-invocation: true` (manual only), `user-invocable: false` (model only), `skillOverrides` in settings (`"on" | "name-only" | "user-invocable-only" | "off"`). Extra: `$ARGUMENTS`/`$N` argument placeholders, `context: fork` (run in subagent), `` !`cmd` `` dynamic context injection, `${CLAUDE_SKILL_DIR}` substitution.
- **Extra resource files:** yes — anything beside SKILL.md (scripts, references, templates); loaded on demand; `allowed-tools: Bash(${CLAUDE_SKILL_DIR}/scripts/x.sh *)` pattern documented.
- **Source:** https://code.claude.com/docs/en/skills (fetched directly). **Confidence: high.**

## 2. Cursor (Anysphere)

- **Mechanism name:** "Agent Skills" (SKILL.md) **plus** the older "Rules" (`.mdc`) system — two distinct formats.
- **Skill dirs — project:** `.agents/skills/`, `.cursor/skills/` (walked recursively; category subfolders allowed; nested project dirs auto-scoped to files under them). **User:** `~/.agents/skills/`, `~/.cursor/skills/` (only `~/.cursor/skills/` syncs to Cloud Agents). **Compat (also read):** `.claude/skills/`, `.codex/skills/`, `~/.claude/skills/`, `~/.codex/skills/`.
- **Skill frontmatter:** `name` **required** (lowercase letters/numbers/hyphens; must equal the containing folder name), `description` **required** (drives auto-selection), optional: `paths` (glob list or comma string; legacy `globs` still accepted), `disable-model-invocation`, `icon`, `color`, `metadata`. YAML quirk: `paths` accepts list or comma-separated string.
- **Minimal skill example:**

```yaml
---
name: deploy-app
description: Deploy the application to staging or production. Use when deploying code or when the user mentions deployment, releases, or environments.
---

# Deploy App
1. Run `scripts/deploy.sh <environment>` (staging|production)
2. Run `python scripts/validate.py` first
3. Verify the deployment health check
```

- **Rules (second format):** project rules are `.cursor/rules/*.mdc` (plain `.md` is **ignored**); user rules are set in the UI (not filesystem); team rules via dashboard; `AGENTS.md` is the plain-markdown alternative. `.mdc` frontmatter: `alwaysApply` (bool), `description` (string), `globs` (patterns). Behavior matrix: `alwaysApply: true` → always included; `globs` present → auto-attached on file match; only `description` → agent pulls in when relevant; neither → `@`-mention only.
- **Activation:** skills auto-applied when agent deems relevant (description match), `/skill-name` invokes for one message, `@skill-name` attaches as context, Option/Alt+Enter uses it as a Custom Mode for the whole session.
- **Extra resource files:** yes — `scripts/`, `references/`, `assets/` (documented optional dirs).
- **Sources:** https://cursor.com/docs/skills , https://cursor.com/help/customization/skills , https://cursor.com/docs/rules (all fetched directly). **Confidence: high.**

## 3. Codex (OpenAI)

- **Mechanism name:** "Skills" (Agent Skills open standard; progressive disclosure, ~2% of context budget for the initial name+description list).
- **Paths (current official docs):** project `.agents/skills/<name>/SKILL.md` (scanned from `$CWD` through parent dirs to `$REPO_ROOT`; nested subdir skills supported); user `~/.agents/skills/`; admin `/etc/codex/skills/`; built-in system skills. Symlinked skill folders are followed. **Conflict:** the original 2025 experimental docs (`openai/codex/docs/skills.md`) and widespread community practice used `.codex/skills/` — treat `.codex/skills/` as legacy/community; `.agents/skills/` is what current vendor docs describe. Note: Cursor, OpenCode, Amp etc. read `.codex/skills/` for compatibility.
- **Frontmatter:** `name` required (1–64 chars, `a-z0-9-`, no leading/trailing/consecutive hyphens, **must match directory name**), `description` required (1–1024 chars; must include when-to-use *and* when-not-to-use), optional: `license`, `compatibility` (≤500 chars), `allowed-tools` (experimental, space-delimited), `metadata` (arbitrary map).
- **Minimal example:**

```yaml
---
name: release-checklist
description: Validate release readiness. Use before tagging a release, publishing a package, or deploying to production. Do NOT use for unrelated code questions.
license: MIT
compatibility: Requires git; gh CLI optional.
metadata:
  version: "1.0.0"
---

# Release Checklist
1. Check the working tree and branch.
2. Run checks from AGENTS.md.
3. Confirm version bumps, migrations, feature flags.
4. Report blockers before suggesting release commands.
```

- **Codex-specific sidecar:** `agents/openai.yaml` (not part of the standard) — `interface:` (`display_name`, `short_description`, `icon_small`, `brand_color`, `default_prompt`) and `policy: allow_implicit_invocation: false` (default true) plus optional `dependencies.tools` (MCP). Codex strips frontmatter and feeds the body as instructions; the model sees only name/description/paths up front.
- **Activation:** implicit (description match, unless `allow_implicit_invocation: false`) + explicit (`$skill-name` in prompt, `/skills`, `$` picker). Disable per skill: `[[skills.config]] path = "..." enabled = false` in `~/.codex/config.toml`. Installers: `$skill-creator`, `$skill-installer <name>`.
- **Extra resource files:** yes — `scripts/`, `references/`, `assets/` (documented, loaded on demand).
- **Sources:** https://developers.openai.com/codex/skills and https://learn.chatgpt.com (both 403/unreachable from sandbox); verified via: Qiniu 2026-07 tutorial transcribed from learn.chatgpt.com official docs, Daniel Vaughan 2026-03/11 articles citing developers.openai.com/codex/skills + agentskills.io, claudeskills.page vendor-doc table (checked 2026-10-20), thepromptindex.com (2026-04). **Confidence: medium** (official pages blocked; 2+ independent secondary sources agree; `.codex/skills` vs `.agents/skills` conflict flagged).

## 4. Gemini CLI (Google)

- **Mechanism name:** "Agent Skills" / "Skills".
- **Paths:** project `.gemini/skills/<name>/SKILL.md` **or** `.agents/skills/<name>/SKILL.md`; user `~/.gemini/skills/` **or** `~/.agents/skills/`. Precedence: workspace skills override user skills; within a tier `.agents/skills/` wins over `.gemini/skills/`. Install: `gemini skills install <file.skill|git-url> --scope workspace|user`, `/skills link <path>`, `/skills list`, `/skills reload`.
- **Frontmatter:** `name` required (lowercase/hyphens, <64 chars, folder named exactly after the skill), `description` required — **single-line string** (quotes optional), must contain the trigger/when-to-use information *in the description, not the body* (body loads only after triggering). The official bundled `skill-creator` skill says: *"Do not include any other fields in YAML frontmatter."* (Older/community material shows optional extras such as `title`, `version`, `metadata`, `allowed-tools` — not confirmed in current docs; treat extra keys as risky for Gemini.)
- **Minimal example:**

```yaml
---
name: pdf-processing
description: Extract text and tables from PDF files, fill forms, and merge documents. Use when the user asks to read, edit, split, merge, or fill a PDF, or mentions PDF processing.
---

# PDF Processing
- Extract text with `pdfplumber` (better table detection).
- See `references/forms.md` before filling forms.
- Run `scripts/rotate_pdf.cjs <file> <degrees>` for rotation.
```

- **Activation:** description-triggered (progressive disclosure: metadata → body <5k words → bundled resources); **Gemini CLI asks permission before activating a skill**; explicit `/skills list`; no documented "always-on" toggle.
- **Extra resource files:** yes — `scripts/` (LLM-friendly stdout; may run without loading into context), `references/` (load-on-demand docs), `assets/` (output files). Keep body ≤500 lines; do not add README/CHANGELOG files. Packaging: `.skill` (zip) via `package_skill.cjs`.
- **Sources:** https://geminicli.com/docs/cli/creating-skills and /docs/cli/using-agent-skills (host unreachable from sandbox — `TypeError: fetch failed`); verified via the official `@google/gemini-cli` npm package's bundled `skill-creator/SKILL.md` (v0.44.0, fetched via jsdelivr), claudeskills.page vendor-doc table, shark-ai gemini-tools reference (paths + `~/.agents/skills` precedence), Google Codelab listings. **Confidence: medium** (official artifacts + consistent secondaries; primary docs page blocked).

## 5. OpenCode (SST / opencode.ai)

- **Mechanism name:** "Skills" (loaded by the model through a `skill` tool).
- **Paths:** global `~/.config/opencode/skills`; global compat `~/.claude/skills`, `~/.agents/skills`; project `.opencode/skills`; project compat `.claude/skills`, `.agents/skills`; project search walks up to the filesystem root. Extra roots via `skills` array in `opencode.json(c)` (local dirs, `~/` paths, HTTP catalogs with `index.json` + `version`).
- **Format:** two file forms — flat `skills/<name>.md` (root level only) or `skills/<name>/SKILL.md` (nested/grouped). **All frontmatter optional at runtime**: `name` (display only; the path-derived ID is the real identity, case-sensitive), `description` (required for the model to discover the skill — skills without one are not advertised), `metadata.opencode/autoinvoke: false`, `disable-model-invocation: true` (same effect; `opencode/autoinvoke` wins if both). V2 accepts portability fields `license`, `compatibility` but ignores them. Recommended ID regex: `^[a-z0-9]+(-[a-z0-9]+)*$`, 1–64 chars.
- **Minimal example** (`.opencode/skills/git-release/SKILL.md`):

```yaml
---
name: Git Release
description: Prepare release notes, version bumps, and GitHub releases
metadata:
  opencode/autoinvoke: false   # manual only; omit for auto-discovery
---

## Workflow
1. Read `references/release-policy.md`.
2. Summarize merged changes since the previous tag.
3. Propose the version bump before changing files.
4. Run `scripts/changelog.ts` only after the user approves the version.
```

- **Activation:** model-side only — at each step OpenCode lists skills (ID+name+description) that have a description and aren't `autoinvoke: false`; the model loads one via the `skill` tool with its exact ID; users can mention `@skill-id`. Gate with `permissions: [{ action: "skill", resource: "*", effect: "allow"|"ask"|"deny" }]`.
- **Extra resource files:** yes — keep scripts/references/templates beside SKILL.md; paths inside are relative to the SKILL.md directory; the tool result includes the skill's base directory and up to 10 supporting file paths.
- **Source:** https://opencode.ai/docs/skills (fetched directly). **Confidence: high.**

## 6. Amp (Sourcegraph)

- **Mechanism name:** "Skills" (directories with SKILL.md; also reads Claude-format skills).
- **Paths (precedence, first `name` match wins):** `~/.config/agents/skills/` → `~/.agents/skills/` → `~/.config/amp/skills/` → project `.agents/skills/` (+searched parents) → `.claude/skills/` (project) → `~/.claude/skills/` → `~/.claude/plugins/cache/` → `amp.skills.path` entries → personal skills repo → workspace skills repo → official Amp skills. Recursive discovery up to 5 dirs below each root; dir containing SKILL.md is the skill dir. Disable Claude-compat dirs: `amp.skills.disableClaudeCodeSkills`. Install: `amp skill add <source> [--global]`; project skills saved under `.agents/skills/`.
- **Frontmatter:** `name` + `description` (in personal/workspace repos the directory name must equal `name`); no required extras; skills may declare MCP servers via sibling `mcp.json` or frontmatter `mcpServers` (frontmatter wins; `${AMP_SKILL_DIR}` env for local servers).
- **Minimal example:**

```yaml
---
name: my-skill
description: A description of what this skill does
---

# My Skill Instructions
Detailed instructions for the agent...
```

- **Activation:** Amp lists every discovered skill (name+description) to the model each turn; model decides when to load; `reload_skills` tool / `amp skills list` / `amp skills list --json`; no always-on or manual-only frontmatter toggle documented.
- **Extra resource files:** yes — scripts, templates, reference files, `mcp.json`, accessed by paths relative to the skill dir (hosted repos: ≤200 skills, 200 files/skill, 10 MiB/file, 25 MiB total).
- **Source:** https://ampcode.com/docs/customize/skills (fetched directly; page dated 2026-10-21). **Confidence: high.**

## 7. Cline

- **Mechanism name:** no SKILL.md system. Two mechanisms: **Rules** (persistent instructions, always-on or conditional) and **Workflows** (on-demand slash-command markdown).
- **Rules — paths:** workspace `.clinerules/` or `.cline/rules/` (both searched; multiple `.md` files; numeric prefixes allowed; per-rule UI toggle). Global: macOS `~/Documents/Cline/Rules`, Windows `Documents\Cline\Rules`, Linux `~/Documents/Cline/Rules`; also searches `~/.cline/rules`, `~/Cline/Rules`. Compat reads: `.cursorrules`, `.windsurfrules`, `AGENTS.md` (+ `~/.agents/AGENTS.md`).
- **Rules frontmatter:** only `paths` (array of glob patterns) is supported as a conditional. No frontmatter → always active. `paths: []` → never activates. Invalid YAML → fails open (rule activates raw). Globs support `*`, `**`, `?`, `[abc]`, `{a,b}`; rule activates when any pattern matches files in context (mentioned paths, open tabs, edited files).
- **Minimal rule example** (`.clinerules/frontend.md`):

```yaml
---
paths:
  - "src/components/**"
  - "src/hooks/**"
---

# React Component Guidelines
- Use functional components with React hooks
- Keep components focused on a single responsibility
```

- **Workflows — paths:** project `.clinerules/workflows/<name>.md`; global macOS/Linux `~/Documents/Cline/Workflows/`, Windows `Documents\Cline\Workflows`. Plain markdown (no frontmatter); invoked by typing `/filename.md`; may reference Cline tools (`read_file`, `execute_command`, …), CLI tools, and MCP tools in prose.
- **Minimal workflow example** (`.clinerules/workflows/release.md`):

```markdown
# Release

1. Bump the version in `package.json`.
2. Run the test suite.
3. Update `CHANGELOG.md` from the latest commits.
4. Commit, tag, and push.
```

- **Activation:** rules = always in context or conditional on `paths` (plus manual toggle in the Rules panel); workflows = manual slash-command only.
- **Sources:** https://docs.cline.bot/customization/cline-rules (fetched directly); workflows via official Chinese mirror https://docs.cline.net.cn/features/slash-commands/workflows/index (same content as docs.cline.bot). **Confidence: high.**

## 8. Roo Code

- **Mechanism name:** "Skills" (implements the agentskills.io format + mode-specific dirs) alongside Custom Instructions/Rules.
- **Paths:** project `.roo/skills/{name}/SKILL.md` (higher priority) and cross-agent `.agents/skills/`; user `~/.roo/skills/` and `~/.agents/skills/`; **mode-specific dirs** in both scopes: `skills-{mode}/` e.g. `skills-code/`, `skills-architect/`. Override order (highest→lowest): project `.roo` mode-specific → project `.roo` → project `.agents` mode → project `.agents` → global `.roo` mode → global `.roo` → global `.agents` mode → global `.agents`. Symlinks supported (name = symlink name).
- **Frontmatter:** `name` **required** and must **exactly match** the directory/symlink name; 1–64 chars, lowercase alphanumeric + hyphens, no leading/trailing/consecutive hyphens. `description` **required**, 1–1024 chars (trimmed), must be specific (drives matching).
- **Minimal example:**

```yaml
---
name: pdf-processing
description: Extract text and tables from PDF files using Python libraries
---

# PDF Processing Instructions
When the user requests PDF processing:
1. Check if PyPDF2 or pdfplumber is installed
2. Use pdfplumber for table-heavy PDFs
3. Handle encoding errors gracefully
```

- **Activation:** progressive disclosure — Roo indexes `name`+`description` at startup (and via file watchers); when a request matches a skill's description, Roo `read_file`s the full SKILL.md; a `skill` tool exists for the model. No always-on toggle documented; mode dirs scope availability per mode.
- **Extra resource files:** yes — bundled scripts/templates/reference files beside SKILL.md; no resource manifest; Roo discovers them on demand when the instructions reference them.
- **Source:** https://roocodeinc.github.io/Roo-Code/features/skills/ (fetched directly; page updated 2026-05-15). **Confidence: high.**

## 9. Kilo Code

- **Mechanism name:** "Skills" (implements the agentskills.io specification).
- **Paths:** user `~/.kilocode/skills/` (Windows `\Users\<user>\.kilocode\skills\`); project `.kilocode/skills/`; mode-specific `skills-{mode}/` variants in both scopes (`code`, `architect`, `ask`, `debug`). Priority: project over global; mode-specific over generic. Symlinks allowed (`name` must match the symlink name). **Requires VSCode reload** to pick up new skills.
- **Frontmatter:** `name` **required** (≤64 chars, lowercase letters/numbers/hyphens, no leading/trailing hyphen; **must match the parent directory name**), `description` **required** (≤1024 chars), optional per spec: `license`, `compatibility`, `metadata` (arbitrary key-value map).
- **Minimal example:**

```yaml
---
name: api-design
description: REST API design best practices and conventions
---

# API Design Guidelines
- Use plural nouns for resources: `/users`, `/orders`
- Use kebab-case for multi-word resources: `/order-items`
```

- **Activation:** skills are discovered at initialization and the relevant ones (by mode) are **included in the system prompt** — closer to always-on per-mode than per-description matching (the agent is told what skills exist and follows their instructions for applicable tasks). Not slash-command-invoked.
- **Extra resource files:** yes — `scripts/`, `references/`, `assets/` beside SKILL.md.
- **Source:** https://kilo.org.cn/docs/agent-behavior/skills (official Kilo docs, English locale; last updated 2026-01-22). **Confidence: high.**

## 10. Crush (Charm)

- **Mechanism name:** "Agent Skills" (supports the agentskills.io open standard; folder with SKILL.md).
- **Global paths:** `$CRUSH_SKILLS_DIR`; `$XDG_CONFIG_HOME/agents/skills` or `~/.config/agents/skills/`; `$XDG_CONFIG_HOME/crush/skills` or `~/.config/crush/skills/`; `~/.agents/skills/`; `~/.claude/skills/`; Windows adds `%LOCALAPPDATA%\agents\skills\` and `%LOCALAPPDATA%\crush\skills\`; plus `options.skills_paths`. **Project relative paths:** `.agents/skills`, `.crush/skills`, `.claude/skills`, `.cursor/skills`. Extra dirs via `option skill-path <dir>` in `crushrc`.
- **Frontmatter:** base standard `name` + `description`, plus Crush keys `user-invocable: true` (appears in commands palette as `user:<name>` or `project:<name>`) and `disable-model-invocation: true` (model can't auto-trigger; user can still invoke).
- **Minimal example:**

```yaml
---
name: my-hot-skill
description: A skill that can be invoked as a command.
user-invocable: true
---
```

- **Activation:** description-triggered by the model (skills hidden from the model's list when `disable-model-invocation: true`); user invocation via command palette (`ctrl+p`, `user:`/`project:` prefixes) which loads the instructions into the conversation. Disable entirely: `option disable-skill <name>`.
- **Extra resource files:** yes (standard scripts/references/assets layout; install example clones anthropics/skills wholesale into the skills dir).
- **Sources:** https://charm.sh/crush (redirects to GitHub — blocked); official README fetched via npm CDN `@charmland/crush@0.104.0/README.md`; npm package page. **Confidence: high** (official README; note `paths`/globs scoping is NOT documented in Crush).

## 11. OpenClaw

- **Mechanism name:** "Skills" (`SKILL.md` + YAML frontmatter; ClawHub registry; Skill Workshop for agent-written skills).
- **Paths (precedence, highest first):** `<workspace>/skills/` → `<workspace>/.agents/skills/` → `~/.agents/skills/` → managed `<state-dir>/skills` (`~/.openclaw/skills/` via `--global` installs) → workshop skills (`<state-dir>/agents/<agentId>/agent/workshop-skills`) → bundled → extraDirs + plugin skills. Grouped layouts OK (SKILL.md discovered up to 6 levels deep); name/slash-command come from the `name` frontmatter (fallback: directory name).
- **Frontmatter:** `name` **required** (lowercase letters/digits/hyphens; keep aligned with dir name), `description` **required** (one line, <160 chars). Optional: `user-invocable` (default `true`), `disable-model-invocation` (default `false`), `command-dispatch: tool`, `command-tool`, `command-arg-mode`, `homepage`, `emoji`, `os` (`darwin|macos|linux|win32` array), and gating via `metadata.openclaw`: `requires.bins`, `requires.anyBins`, `requires.env`, `requires.config`, `primaryEnv`, `install` (brew/node/go/uv/download specs), `skillKey`. `{baseDir}` placeholder for skill-relative paths. (Legacy `metadata.clawdbot` ignored since pre-July 2026.)
- **Minimal example:**

```yaml
---
name: hello-world
description: A simple skill that prints a greeting.
---

# Hello World
When the user asks for a greeting, use the `exec` tool to run:
echo "Hello from your custom skill!"
```

- **Activation:** eligible skills are injected into the system prompt as a compact XML `<available_skills>` block (name/description/location, ~24 tokens/skill); model reads full content via `skills_read({name})` / `skills_search({query})`; users invoke `/skill-name` or `$skill-name` (up to 8 per message). Per-agent allowlists (`agents.defaults.skills` / `agents.entries.*.skills`) gate visibility.
- **Extra resource files:** yes — scripts/references/assets beside SKILL.md (readable via `skills_read({name, relativePath})`, capped 256 KiB).
- **Sources:** https://docs.openclaw.ai/tools/creating-skills and https://docs.openclaw.ai/tools/skills (both fetched directly). **Confidence: high.**

## 12. Hermes Agent (Nous Research)

- **Mechanism name:** "Skills" (agentskills.io-compatible; progressive disclosure via `skills_list()` → `skill_view(name)` → `skill_view(name, path)`).
- **Paths:** user `~/.hermes/skills/` — the primary source of truth (category subfolders like `devops/deploy-k8s/SKILL.md`; hub-installed + agent-created skills land here). Project: `<project-root>/.hermes/skills/` and `<project-root>/.agents/skills/` (requires one-time `hermes skills trust`; highest precedence: project → local → skills.create_dir → external_dirs). Extra dirs: `skills.external_dirs` in `~/.hermes/config.yaml`; creation redirect: `skills.create_dir`.
- **Frontmatter:** `name`, `description` (house rule ≤60 chars), optional: `version`, `author`, `license`, `platforms: [macos, linux, windows]`, `required_environment_variables` (secret prompts), `required_credential_files`, and `metadata.hermes`: `tags`, `category`, `related_skills`, `requires_toolsets`, `requires_tools`, `fallback_for_toolsets`, `fallback_for_tools`, `config` (config.yaml settings), `blueprint` (schedule/deliver/prompt → runnable automation). Body convention: `## When to Use`, `## Quick Reference`, `## Procedure`, `## Pitfalls`, `## Verification`. Tokens `${HERMES_SKILL_DIR}`, `${HERMES_SESSION_ID}`; opt-in `` !`cmd` `` inline shell (config `skills.inline_shell: true`).
- **Minimal example:**

```yaml
---
name: my-skill
description: Brief description of what this skill does
version: 1.0.0
platforms: [macos, linux]
metadata:
  hermes:
    tags: [python, automation]
---

# Skill Title
## When to Use
Trigger conditions for this skill.
## Procedure
1. Step one
2. Step two
## Verification
How to confirm it worked.
```

- **Activation:** every installed skill auto-registers as slash command `/skill-name` (stacking up to 5 leading `/skill`s); agent also selects skills by description via `skills_list`/`skill_view`; conditional show/hide by toolsets/tools/platform.
- **Extra resource files:** yes — `references/`, `templates/`, `scripts/`, `examples/`, `assets/` beside SKILL.md.
- **Sources:** https://hermes-agent.nousresearch.com/docs/user-guide/features/skills and …/docs/developer-guide/creating-skills (both fetched directly). **Confidence: high.**

---

## Cross-agent comparison notes for the transpiler

1. **Biggest difference #1 — mechanism split.** Cursor (Rules `.mdc`), Cline (Rules `.md` + Workflows), and Amp/OpenClaw/Codex/Roo/Kilo/Crush/Gemini/OpenCode/Hermes/Claude all maintain two or more parallel systems: always-on/glob-scoped "rules" vs description-triggered "skills" vs manual "workflows/commands". A transpiler must map one source SKILL.md onto different *mechanism* families (e.g., Cline has no SKILL.md at all → emit `.clinerules/workflows/<name>.md` or a conditional rule with `paths`; Cursor rules need `alwaysApply`/`globs`, not `name`/`description`).
2. **Biggest difference #2 — frontmatter strictness and native keys.** Required-vs-optional and *name-must-match-directory* vary hard: strict (name required + must equal dir name): Codex, Cursor, Roo, Kilo; lenient (name optional/display-only, ID from path): Claude Code, OpenCode, OpenClaw (frontmatter name wins). Manual-only switches have different spellings per agent: `disable-model-invocation: true` (Claude, Cursor, Roo?, Crush, OpenClaw, OpenCode-alias) vs `metadata.opencode/autoinvoke: false` (OpenCode) vs `agents/openai.yaml → policy.allow_implicit_invocation: false` (Codex, a separate file!) vs no documented toggle (Gemini, Amp, Kilo, Cline workflows are inherently manual). Quirks: Gemini requires single-line description with triggers inline; Claude caps description+`when_to_use` at 1536 chars; spec caps description at 1024; OpenClaw caps at 160; unknown keys rejected by claude.ai/API but ignored by Claude Code.
3. **Biggest difference #3 — activation & safety semantics.** Three distinct models: (a) description-triggered progressive disclosure with a `skill` tool call (Claude, Cursor, OpenCode, Amp, Roo, OpenClaw, Hermes, Codex); (b) injected into system prompt at startup per mode (Kilo; Cline rules; Cursor `alwaysApply` rules); (c) manual-only invocation (slash commands, workflows, `$skill`). Safety gates differ: Gemini asks permission before activating; Hermes requires `hermes skills trust` for project skills; Codex can disable implicit invocation per skill; Cline/Cursor have per-rule toggles; OpenCode has allow/ask/deny permission rules; OpenClaw has agent allowlists + binary/env gating.
4. **Portability envelope** (safe for every agent in this group except Cline, which has no SKILL.md): folder `<name>/SKILL.md`; frontmatter only `name` + `description` (+ `license`, `compatibility`, `metadata`, `allowed-tools` from the spec); body under ~500 lines; optional `scripts/`, `references/`, `assets/`; no Claude-only keys; reference scripts by relative path.
5. **Path compatibility matrix highlights:** `.agents/skills/` is read by Codex, Cursor, Gemini CLI (cross-alias), OpenCode, Amp, Roo, Kilo?, Crush, OpenClaw, Hermes (project, trusted) — but NOT by Claude Code (which only reads `.claude/skills/`; symlink trick works). `.claude/skills/` is read by Claude, Cursor, OpenCode, Amp, Crush (and others) but not by Codex or Gemini CLI. `~/.agents/skills/` is the closest thing to a universal home-level dir (not read by Claude Code).
6. **Unconfirmed (confidence < high):** none at *low*; **Codex (OpenAI)** and **Gemini CLI (Google)** are **medium** — both vendors' docs sites were unreachable from this sandbox, and Codex has a live `.codex/skills` vs `.agents/skills` conflict, while Gemini's frontmatter beyond `name`/`description` is explicitly discouraged by its official skill-creator but documented differently in older sources. Everything else is high confidence from vendor docs fetched directly (or, for Crush, the official README).
