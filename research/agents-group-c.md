# SkillBridge Research — Agents Group C (Job 1 + Job 2)

Date: 2026-11-29. Researcher: delegated subagent (agents-group-c).
Method note: direct fetch of github.com / raw.githubusercontent.com / api.github.com is blocked in this sandbox ("non-public IP"), so GitHub-hosted facts rely on search snippets, npm/PyPI registry metadata, mirror sites, and third-party indexes — each such item is flagged. Official doc sites (aider.chat, docs.zencoder.ai, kimi-cli.com, antigravity.google, docs.aws.amazon.com, kiro.dev, docs.openhands.dev, docs.replit.com, docs.gitlab.com, junie.jetbrains.com, agnostic-ai.org, vercel.com) were fetched directly.

---

# JOB 1 agents

## 1. Aider
- **Agent & vendor**: Aider — open-source terminal pair-programming tool (Paul Gauthier / Aider-AI, MIT-adjacent Apache-2.0 OSS).
- **Mechanism**: **No skills directory.** Rules/conventions are plain Markdown files that get *loaded into the chat context* ("conventions"). No YAML frontmatter, no description-triggered activation. Aider also auto-reads the project README at launch.
- **Exact path conventions**:
  - Conventions file: any path; convention is `CONVENTIONS.md` at repo root (not auto-loaded by default).
  - Auto-load config (project): `.aider.conf.yml` (searched from cwd upward); global/user: `~/.aider.conf.yml`. Set `read: CONVENTIONS.md` (string or list) to always load.
  - Other config: `.aider.conf`, `.env`, `--read <file>` flag, `/read <file>` in chat.
- **Minimal format example** (no frontmatter):
  ```markdown
  - Prefer httpx over requests for making http requests.
  - Use types everywhere possible.
  ```
  plus in `.aider.conf.yml`:
  ```yaml
  read: CONVENTIONS.md
  ```
- **Activation**: manual (`aider --read CONVENTIONS.md`, `/read`) or always-on via `read:` config key. Loaded files are marked read-only.
- **Docs**: https://aider.chat/docs/usage/conventions.html · https://aider.chat/docs/config/aider_conf.html · conventions collection: github.com/Aider-AI/conventions (not fetched; link from official docs).
- **Confidence**: HIGH (official docs fetched). Note: a `.aider.conventions.yml` convention file was rumored in community posts but is NOT in the official conventions page — treat as unverified.

## 2. AntiGravity (Google)
- **Agent & vendor**: AntiGravity — Google's agentic coding environment (App, CLI `agy`, IDE extensions, standalone IDE).
- **Mechanism**: **Full skills system** + rules + custom agents + plugins + hooks + MCP, all discovered from standard folders. In **May 2026 AntiGravity adopted the open Agent Skills standard (agentskills.io)**, replacing legacy "workflows" (migration via `/migrate-workflows`, App 2.12.0+).
- **Exact path conventions**:
  - Project/workspace: `.agents/skills/<name>/SKILL.md` (also reads `.agents/` in each parent folder up to repo root); legacy `.agent/skills/` still recognized. Rules: `.agents/rules/*.md`, `AGENTS.md`, `GEMINI.md`.
  - User/personal: `~/.gemini/config/skills/<name>/SKILL.md`, `~/.gemini/config/rules/`, `~/.gemini/AGENTS.md`, `~/.gemini/GEMINI.md`. CLI additionally: `~/.gemini/antigravity-cli/skills/`, `~/.gemini/skills/` (not read by the App).
  - Plugins can bundle skills: `plugins/<plugin>/skills/`. Discovery manifests: `.agents/skills.json`, `rules.json`, `agents.json`, `plugins.json` (`entries` / `inherits` / `exclude` / `include_only`; relative paths resolve from the folder containing `.agents/`; no `~` expansion; no wildcards). Scan depth = 1 level.
- **Minimal format example**:
  ```markdown
  ---
  name: code-review
  description: Reviews code changes for bugs, style issues, and best practices. Use when reviewing pull requests or checking code quality.
  ---

  # Code Review Skill
  ## Review checklist
  1. Correctness: verify the code satisfies specifications.
  ...
  ```
  Frontmatter: `name` (optional — defaults to folder name; lowercase, hyphens), `description` (REQUIRED — the trigger). Bundled dirs: `scripts/`, `examples/`, `resources/`.
- **Activation**: progressive disclosure — name+description listed every turn; agent auto-invokes on match; manual slash command `/<skill-name>` (auto-generated); `/skills` panel + `/skills reload` in CLI; plugin-installed skills (`agy plugin install <name|github-url>`); skills re-read before each turn (no restart needed).
- **Docs**: https://antigravity.google/docs/skills · https://antigravity.google/docs/customization-discovery · https://antigravity.google/docs/migration/workflows-to-skills · codelab: https://codelabs.developers.google.com/autonomous-ai-developer-pipelines-antigravity
- **Confidence**: HIGH (official docs fetched).

## 3. WorkBuddy (Tencent)
- **Agent & vendor**: WorkBuddy — Tencent's desktop AI agent for office/dev work (workbuddy.ai; enterprise product "WorkBuddy Enterprise" on Tencent Cloud; SkillHub marketplace at skillhub.tencent.com / clawhub.ai — reported 70k+ skills, 30M+ downloads). Same vendor family as CodeBuddy (docs shared on download.codebuddy.ai).
- **Mechanism**: **Skills** (Agent-Skills-standard folders with SKILL.md) + built-in skills + marketplace + upload/create-by-prompt. Skill packages go through a security review (risk tiers; `allowed-tools` is a core review item).
- **Exact path conventions**:
  - User-level: `~/.workbuddy/skills/<name>/` (confirmed by official docs + Tencent community article).
  - Project-level: official docs say skills may live in "the project skills directory under the working directory" (exact folder name NOT stated in the fetched docs page; community articles show `.workbuddy/skills/` — medium confidence).
  - Marketplace/open-platform variant adds marketplace display fields (see below).
- **Minimal format example** (local skill — only 5 frontmatter fields allowed, extras rejected/ignored):
  ```markdown
  ---
  name: weekly-report-generator
  description: Generates weekly work reports from task logs. Use when asked to write, create, or summarize weekly/work reports.
  allowed-tools: Read,Write,Bash
  ---

  ## 执行步骤
  1. Read task log file from ./logs/week-{YYYYWW}.md
  2. Extract completed tasks, blockers, and planned next steps
  3. Format output using template in assets/report-template.md
  ```
  Rules: `name` required (lowercase+digits+hyphens, ≤64 chars, must equal directory name); `description` required (the trigger); `license`, `allowed-tools` (comma-separated tool whitelist: Read/Write/Bash/WebFetch), `metadata` optional. Skill package dirs: `scripts/`, `references/`, `assets/`. Marketplace publishing (open.workbuddy.cn) requires additional fields: `display_name`, `display_name_en`, `description_zh/_en`, `version`, `author`, `examples_zh/en`, `allowed-tools`.
- **Activation**: L1 frontmatter (name+description) always in context; body loads on description match (<5k tokens guidance); `/reload-skills` or client restart after changes; enable/disable toggle without uninstall; explicit invocation in conversation; user-level skills apply to all projects.
- **Docs**: https://www.workbuddy.ai/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills · https://open.workbuddy.cn/docs/skill (marketplace format) · mechanism deep-dive: https://cloud.tencent.cn/developer/article/2755078 · https://news.qiniu.com/archives/1785981167161
- **Confidence**: HIGH for user path/format/activation; MEDIUM for exact project-level folder name.

## 4. Zencoder
- **Agent & vendor**: Zencoder (zencoder.ai, Forgood AI) — agentic coding platform: IDE agents, Zenflow task engine, universal CLI platform (Claude Code/Codex/Gemini drivers).
- **Mechanism**: **Skills** (instruction packages) + AI Agents (UI-defined, shareable) + SubAgents + Saved Prompts + Context Management. Follows the open Agent Skills standard (agentskills.io).
- **Exact path conventions**:
  - Project: `<workspace>/.agents/skills/<name>/SKILL.md`
  - User: `<user-home>/.agents/skills/<name>/SKILL.md`
  - Compat: `<workspace>/.claude/skills/<name>/` (Claude-compatible skills)
  - Legacy `.zencoder/skills/` deprecated but still supported.
- **Minimal format example**:
  ```markdown
  ---
  name: API Endpoint Builder
  description: Use when creating new API routes, endpoints, or controllers
  paths:
    - src/api/**
    - src/routes/**
  ---

  # API Endpoint Builder
  ## Instructions
  1. Follow the existing route structure in src/api/
  2. Include input validation using the project's validation library
  ...
  ```
  Frontmatter: `name` REQUIRED, `description` REQUIRED (write as trigger condition), `paths` (glob scoping, optional), `license`, `disable-model-invocation` (true = no auto-selection). Optional dirs: `scripts/`, `resources/`.
- **Activation**: **auto-only, description-triggered** — "Manual skill selection is not currently supported" for skills (Saved Prompts are the manual `/` mechanism). Available in Zenflow and IDE Agents. Built-in orchestration skills: `zenflow-planner`, `zenflow-implementer`, `zenflow-review-orchestrator`, `zenflow-review-worker`, `comprehensive-review`.
- **Docs**: https://docs.zencoder.ai/features/skills · https://docs.zencoder.ai/features/ai-agents · https://docs.zencoder.ai/features/context-management
- **Confidence**: HIGH (official docs fetched).

## 5. Kimi CLI / Kimi Code CLI (Moonshot AI)
- **Agent & vendor**: Kimi Code CLI (Moonshot AI, open source, github.com/MoonshotAI/kimi-cli) — successor naming of kimi-cli.
- **Mechanism**: **Agent Skills** (agentskills.io open format) + Plugins (plugin.json, Beta) + Hooks (Beta) + Agents/Subagents. Explicitly positioned as cross-tool skill sharing (compatible with Claude/Codex dirs).
- **Exact path conventions** (layered discovery, Project > User > Extra > Built-in; more specific scope wins):
  - Project: `.kimi/skills/` → `.claude/skills/` → `.codex/skills/` (brand group, first existing wins when `merge_all_available_skills=false`; default `true` merges all) plus `.agents/skills/` (generic group). Resolved against project root = nearest `.git` ancestor.
  - User: `~/.kimi/skills/` → `~/.claude/skills/` → `~/.codex/skills/` (brand), plus `~/.config/agents/skills/` (recommended) → `~/.agents/skills/` (generic).
  - Extra: `--skills-dir <dir>` (repeatable, overrides auto-discovery) or `extra_skill_dirs` config (additive; `~` expanded). Flat `<name>.md` files directly in a skills dir are also recognized.
- **Minimal format example**:
  ```markdown
  ---
  name: code-style
  description: My project's code style guidelines
  ---

  ## Code Style
  In this project, please follow these conventions:
  - Use 4-space indentation
  - Variable names use camelCase
  ```
  Frontmatter — ALL optional: `name` (1–64 chars, [a-z0-9-]; defaults to dir name), `description` (1–1024; fallback = first non-empty body line truncated at 240 chars, then "No description provided."), `license`, `compatibility` (≤500), `metadata`. Optional dirs: `scripts/`, `references/`, `assets/`. Keep SKILL.md <500 lines.
- **Activation**: skills injected into system prompt grouped by scope (Project/User/Extra/Built-in); agent decides when to read SKILL.md (description-triggered) OR `/skill:<name> [extra text]` loads content as prompt. **Flow skills**: `type: flow` frontmatter + Mermaid/D2 diagram with BEGIN/END nodes → executed via `/flow:<name>` (multi-turn automated workflow; decision nodes emit `<choice>branch</choice>`). Built-ins: `kimi-cli-help`, `skill-creator`.
- **Docs**: https://www.kimi-cli.com/en/customization/skills.html (mirror: moonshotai.github.io/kimi-cli)
- **Confidence**: HIGH (official docs fetched).

## 6. Bolt.diy
- **Agent & vendor**: bolt.diy — open-source community fork of Bolt.new (stackblitz-labs, MIT), self-hosted browser/Electron full-stack app builder.
- **Mechanism**: **Skills** added in v1.6.0 (2025): "prompt skills" (markdown instruction folders) + "API skills" (skills backed by API endpoints), plus an in-app skill marketplace with one-click install. 2026 third-party review rates its SKILL.md support as "Partial" (agents.dancingteeth.net).
- **Exact path conventions**: project `skills/<skill-name>/SKILL.md` folder in the app workspace; skills installed via marketplace UI (format: markdown with YAML frontmatter `name` + `description`). ⚠️ The official docs site docs.bolt.diy does not resolve (DNS dead at research time) and the GitHub repo is blocked from this sandbox — format details above rest on snippets/secondary sources, so treat as provisional. The commercial sibling Bolt.new documents an identical concept (SKILL.md with required `name` ≤64 chars [a-z0-9-] and `description` ≤1024 chars; GitHub import, 256 KB file / 2 MB zip caps; `/$skill-name` slash commands; project vs workspace scopes): https://support.bolt.new/building/skills
- **Activation**: model auto-applies skills matching the task description; manual via skill picker/slash command; on/off toggles per project.
- **Docs**: docs.bolt.diy (offline) · repo: github.com/stackblitz-labs/bolt.diy (blocked) · review: https://agents.dancingteeth.net/tools/bolt-diy
- **Confidence**: LOW–MEDIUM (docs offline + GitHub blocked; format inferred from snippets and Bolt.new parity).

## 7. Amazon Q Developer CLI (AWS) ⚠ product transition
- **Agent & vendor**: Amazon Q Developer CLI (`q` / `q chat`) — AWS, Apache-2.0. **On 2025-11-17 AWS replaced it with Kiro CLI** (`kiro-cli`), auto-updating Q CLI users by 2025-11-24; Q CLI frozen at v1.19.7, Kiro CLI is licensed under the AWS IP License and keeps `q`/`q chat` entry points + backward compatibility.
- **Mechanism**: **No SKILL.md skills.** Mechanisms = **rules + custom agents ("agent definitions", announced 2025-07) + custom prompts + MCP + /dev spec-driven development**.
- **Exact path conventions** (confirmed by Kiro's official migration guide):
  - Project: `.amazonq/rules/`, `.amazonq/cli-agents/`, `.amazonq/prompts/`, `.amazonq/mcp.json`
  - User: `~/.aws/amazonq/rules/`, `~/.aws/amazonq/cli-agents/`, `~/.aws/amazonq/prompts/`, `~/.aws/amazonq/mcp.json`
- **Minimal format example** (agent definition, Markdown with YAML frontmatter per repo docs/agent-format.md — snippet only, GitHub blocked):
  ```markdown
  ---
  name: api-reviewer
  description: Reviews REST API changes for security and consistency
  model: claude-sonnet-4
  tools: [Read, Bash]
  ---
  You are a code reviewer specialized in REST APIs...
  ```
  (field list from search snippets: name/description/model/tools/prompt — verify against aws/amazon-q-developer-cli docs/agent-format.md.)
- **Activation**: agents invoked as `/agent-name` in CLI; rules loaded per session (always-on context); prompts invoked via `/`. No description-triggered progressive disclosure.
- **Successor Kiro (relevant to gap analysis; "Kiro" already in your master list)**: adds Agent Skills per agentskills.io — project `.kiro/skills/<name>/SKILL.md`, user `~/.kiro/skills/<name>/SKILL.md`; frontmatter `name` + `description` REQUIRED (`license`/`compatibility`/`metadata` optional); auto-activation + slash commands + `$ARGUMENTS` substitution (CLI); custom agents `.kiro/agents/*.md|json` with `resources: ["skill://…"]`; steering files; hooks. https://kiro.dev/docs/skills
- **Docs**: https://aws.amazon.com/about-aws/whats-new/2025/07/amazon-q-developer-cli-custom-agents/ · https://aws.amazon.com/blogs/devops/overcome-development-disarray-with-amazon-q-developer-cli-custom-agents/ · migration: https://kiro.dev/docs/upgrade-guides/migrating-from-q
- **Confidence**: HIGH for paths/mechanism (official migration guide); MEDIUM for exact agent-definition field list (snippet-based).

## 8. Firecrawl — SKIPPED (not a coding agent)
Firecrawl is a web-scraping/data API company. It has no coding-agent product with its own skill runtime. It *publishes skills for other agents* (github.com/firecrawl/skills — "Firecrawl agent skills for Claude Code, Codex and Cursor"; firecrawl-cli = "CLI and Agent Skill"). Its "Firecrawl Agent" is a web-data agent API, not a file-based-skill coding agent. → exclude from transpiler targets (its skills are inputs, not targets).
- Docs: https://github.com/firecrawl/skills · https://github.com/firecrawl/cli (snippets only).

## 9. OpenManus — SKIPPED (no native file-based skill convention)
OpenManus (open-source general agent) extends via **Python tool classes** in code (app/tool, ToolCollection), not via skill files; no official SKILL.md/skills directory convention exists in the upstream repo. Third-party forks bolt on skills (e.g., sandraschi/openmanus-mcp ships "Skills (OpenClaw-style)" via MCP) — a fork-level convention, not upstream. → skip as transpiler target unless the parent project wants fork coverage.
- Evidence: github.com/sandraschi/openmanus-mcp docs/SKILLS_OPENCLAW.md (search snippet only; upstream repo blocked).

---

# JOB 2a discovery — new SKILL.md / rules-file support not in the existing list

## Confirmed additions (official docs fetched)

1. **OpenHands** (All Hands AI; formerly OpenDevin) — renamed microagents→skills (software-agent-sdk PR #820, 2025). Skills per agentskills.io **plus extensions**: `triggers` (keyword/command activation) and `paths` (path-triggered rules, injected when matching files are touched). Paths: `<repo>/AGENTS.md` (always-on), `<project>/.agents/skills/<name>/SKILL.md`, `~/.agents/skills/`, official registry github.com/OpenHands/extensions; legacy `.openhands/skills/`, `.openhands/microagents/`; also reads CLAUDE.md/GEMINI.md. Frontmatter: `name`+`description` required for portable packages; name must match dir. Activation: progressive disclosure + triggers + paths + explicit allow-list of recommended skills in Agent Canvas. Docs: https://docs.openhands.dev/overview/skills — **CONFIDENCE HIGH**.

2. **Replit Agent (Replit Agent 3)** — official "Agent Skills" since 2025. Paths: project `/.agents/skills/<name>/SKILL.md` (versioned in repo); workspace-level skills managed in Workspace Settings (Required/Available/No access policies); conforms to agentskills.io. Skills created via UI form (Name/Description/Instructions) or imported from GitHub (≤50 skills, 3,500 files, 200 MiB). Activation: name+description read every chat; full body on relevance; manual via "Use a skill" picker. Docs: https://docs.replit.com/features/agent/skills · blog: https://replit.com/blog/custom-skills — **CONFIDENCE HIGH**.

3. **GitLab Duo (agent platform / Duo CLI)** — Agent Skills per agentskills.io (Premium/Ultimate). Paths: project `skills/<name>/SKILL.md` **or** `.agents/skills/<name>/` (`.agents/` wins on conflict); user `~/.gitlab/duo/skills/` or `~/.agents/skills/` (user skills = CLI-only, enabled via `glab duo cli --enable-global-skills true` / `GITLAB_ENABLE_GLOBAL_SKILLS=true` — a config toggle). Frontmatter `name` + `description` required; `metadata: {slash-command: enabled}` exposes `/<skill_name>`; `/skills` lists loaded skills; plugins can distribute skills. Docs: https://docs.gitlab.com/user/duo_agent_platform/customize/agent_skills/ — **CONFIDENCE HIGH**.

4. **JetBrains Junie** — `.junie/AGENTS.md` is the primary guidelines entry point (first-found-wins, no merging), plus `.junie/skills/<name>/SKILL.md`, `.junie/agents/<name>.md`, `.junie/commands/<name>.md`, `.junie/mcp/mcp.json`, `.aiignore`. (Paths from agnostic-ai's Junie target reference; jetbrains docs pages returned 403 from this sandbox: https://junie.jetbrains.com/docs/agent-skills.html, /docs/guidelines-and-memory.html.) — **CONFIDENCE MEDIUM-HIGH** (cross-confirmed by converter project + JetBrains doc existence).

5. **CodeBuddy Code (Tencent)** — `.codebuddy/skills/<name>/SKILL.md` (project), `~/.codebuddy/skills/` (user). Frontmatter all optional: `name`, `description`, `allowed-tools`, `disable-model-invocation`, `user-invocable`, `context: fork` (+ `agent`, `model` for subagent fork), hooks in skills, `skillOverrides` settings. Activation: AI auto-invokes (vs slash commands which are user-triggered); `/skill-name` manual. Docs: https://cloud.tencent.cn/document/product/1831/137020 (WorkBuddy Enterprise > CodeBuddy Code, updated 2026-08-26) — **CONFIDENCE HIGH**.

6. **Vibe Kanban** (hibra, OSS multi-agent kanban orchestrator) — supports SKILL.md skills; plugin-based skill folders (e.g., `plugins/orchestrator/skills/<name>/SKILL.md` in vibe-kanban-orchestrator). Official repo docs blocked from sandbox. — **CONFIDENCE MEDIUM** (evidence: community repos + skill indexes, e.g. skills.rest/skill/vibe-kanban).

7. **GitHub Copilot** — already on the master list, but 2025–26 updates matter: Copilot now reads **AGENTS.md** anywhere in the tree (nearest-file precedence) and supports **Agent Skills (SKILL.md)** — project `.github/skills/`, personal `~/.copilot/skills/`, plus path-scoped `.github/instructions/*.instructions.md`. Source: morphllm.com AGENTS.md guide + github/copilot-plugins docs (DeepWiki) — **CONFIDENCE MEDIUM-HIGH** (secondary sources).

8. **Vercel Skills** (vercel-labs/skills, npm `skills` v1.4.8, open source) — not an agent runtime, but a cross-agent skill installer + registry (skills.sh): `npx skills add <owner/repo>` installs to **18+ agents** (Claude Code, Copilot, Cursor, Cline, and others). Next.js ≥16.3 ships AGENTS.md/skills guidance via `next dev`. Docs: https://vercel.com/docs/agent-resources/skills — **CONFIDENCE HIGH** for the installer; target list "18+" is vendor-stated.

## Leads / lower-confidence (verify before committing)

- **GitHub Spark** (public preview 2025-09-30 for Copilot Enterprise; github.blog changelog) — reports of custom "skills" exist but the skill-file format couldn't be verified from this sandbox (docs.github.com redirects to github.blog). LOW confidence.
- **Melty Conductor** — name-collides with Netflix Conductor (conductor-oss/conductor-skills = "SKILLS.md for Conductor", a different product). No verifiable Melty Conductor skills docs found. Skip unless parent confirms.
- **Devin** — reads AGENTS.md (morphllm matrix) but no skills system verified. LOW.
- **Others showing Native skills/rules targets in agnostic-ai's capability matrix** (https://agnostic-ai.org/docs/targets/): **Grok Build**, **Mistral Vibe**, **Pi**, **Continue**, **Ellipsis** (MCP-only), **Trae** (already in list), **Kimi** (in list). Worth a follow-up pass.

---

# JOB 2b competitors — skill-converter / portable-skill projects

| Project | What it does | Targets | License | Maturity | GAPS |
|---|---|---|---|---|---|
| **skillforge** (rogerchappel/skillforge) | Portable skill format; linting, activation tests, **render adapters**, local-first packaging; installable as a skill (`npx skills add rogerchappel/skillforge`) | Claude Code, Codex CLI, Cursor | unverified (repo blocked; likely MIT) | early, single-maintainer, community-cataloged | Only 3 targets; no marketplace/registry; no loss reporting; no rules-file targets (Aider/Amazon Q/Copilot); docs on GitHub only |
| **transskill** (npm) | CLI converter + search/install/audit market: `convert`, `diff` (loss preview), 3-layer security audit (L1 instructions, L2 permissions, L3 MCP), publish | Formats: SKILL.md, .cursorrules, .mdc, MCP JSON, SOUL.md (OpenClaw) → agents: Claude Code, Codex CLI, OpenClaw, Cursor | MIT | v0.4.4 (2026-05); active bursts, tests "in progress", Chinese-first README | Only 4–5 formats/agents; no Gemini CLI/OpenCode/CodeBuddy/Antigravity/Kimi/Aider/Q; no frontmatter-field loss matrix per agent; audit is regex-heuristic |
| **claude-skills** (alirezarezvani) | Large skills catalog (345+ skills, 17 domains) + **universal installer** CLI; per-agent install scripts | integrations doc: Cursor, Aider, Windsurf, Hermes, Mistral Vibe + 8 more (≈13 tools) | unverified per-skill licensing (repo blocked) | active; large catalog; docs site via GitHub Pages | Content-first (skills library), converter is secondary; no canonical IR, no round-trip/diff, no validation; GitHub-only distribution |
| **skillkit** (@skillkit/core + @skillkit/agents) | TS library: "Agent adapters for SkillKit — supports 46 AI coding agents" | 46 agents (list not enumerable from sandbox) | Apache-2.0 | v1.24.0; modest release cadence | Library, not a CLI/product; per-agent mappings undocumented outside GitHub; no marketplace/audit; "46 agents" breadth likely shallow per-agent coverage |
| **skillcast** (PyPI) | "Write skills once, deliver everywhere": Parser→IR (SkillIR)→Generator | Claude Code, Hermes, Cursor (.cursorrules), Codex (JSON), generic YAML/JSON | MIT | v0.1.0 (2026-07-25), classifier "Alpha" | Alpha; 4 platforms; Codex output is JSON config not SKILL.md; no scripts/references asset handling; no activation-mode mapping |
| **agentport** (npm) | "Portable AI agent & skills framework — write once, run on any IDE" | Claude Code, Cursor, Windsurf, Copilot, Aider | MIT | v0.1.1; very early | Tiny; 5 targets; no docs site; no marketplace/audit; effectively a stub |
| **hermes-skillforge** (npm) | Converts any skill/repo/tool **into** Hermes Agent skills; validate/convert CLI | Agent Skills, Claude, Codex, Cursor, MCP, plugins, prompt packs, "20+ formats" (input) → Hermes (output) | MIT | v1.0.0 | One-directional (Hermes-only output); no other output targets; no marketplace |
| **agnostic-ai** (Chemaclass) | **Most mature competitor**: Go CLI "write the rule once, keep the differences visible" — own spec (agents/skills/rules/hooks/MCP/commands/settings/ignore) synced to ~33 targets with a per-target capability matrix; import/export, CI, git hooks, autosync, packs, memory, handoffs | 33 targets incl. Claude Code, Codex, Gemini CLI, Cursor, Copilot, Aider, Cline, Windsurf, Amp, Zed, Warp, OpenCode, **Antigravity, Junie, Kiro, CodeBuddy, OpenHands, Kimi, Qwen, Grok Build, Mistral Vibe, Trae, Qoder, Factory, Kilo, Goose, Augment…** | MIT | v0.100.0; very active, dated tool-news updates | Skills authored in agnostic's own spec, not SKILL.md-first; Aider skills = "source only" (no native target); no Amazon Q CLI, WorkBuddy, Zencoder, Bolt.diy, GitLab Duo targets; no marketplace/security audit; no per-skill loss reporting beyond capability matrix |
| **rulesync** (dyoshikawa) | Unified rules+skills sync across tools: `rulesync init/import/generate` (`--features skills`); Replit-endorsed | Claude Code, Codex, Cursor, Cline, Copilot, Replit, others (supported-tools matrix) | MIT | v43.x (2026-11); very active, SLSA-provenanced npm builds | Sync-oriented (generates each tool's native config from its own config format), not a canonical-SKILL.md transpiler; no marketplace; no audit; GitHub-hosted docs |
| **Vercel Skills CLI** (vercel-labs/skills, npm `skills`) | Installer + registry (skills.sh): `npx skills add`, `npx skills find` | 18+ agents (Claude Code, Copilot, Cursor, Cline, eve, …) | open source (OSS release v1.1.1) | v1.4.8; vendor-backed (Vercel) | Install-only (no transpile, no round-trip, no loss reporting); registry Vercel-centric; no rules-file (Aider/Q/Copilot instructions) coverage |
| Others seen (not deep-verified) | **rule-porter** (dev.to: .cursorrules → CLAUDE.md/AGENTS.md/copilot-instructions); **obra/superpowers** (skills library w/ per-agent installers; GitHub only); **HaddenHunter/SkillForge** ("skill npm" for Claude Code/Cursor/Codex/Gemini CLI); **VoltAgent/awesome-agent-skills** (1,115+ skill index used by transskill); **agentport** above | — | — | — | — |

**Cross-cutting gap analysis (what every competitor misses):**
1. **Loss-aware transpilation** — nobody reports per-target field/semantic loss (e.g., Kimi `type: flow`, WorkBuddy `allowed-tools`, Zencoder `paths`, AntiGravity manifests/plugins, Kiro `$ARGUMENTS`). transskill has a `diff` but only across its 4 formats.
2. **No-skill targets** — none maps canonical skills → agents without SKILL.md (Aider conventions/`.aider.conf.yml` read:, Amazon Q CLI rules/agents/prompts, Copilot instructions, legacy `.cursorrules`), which Job 1 proves is a real need.
3. **Activation-mode parity** — no tool verifies the skill stays description-triggered vs always-on vs slash-only per target (Zencoder is auto-only; WorkBuddy/CodeBuddy have `disable-model-invocation`; AntiGravity auto-generates slash commands).
4. **New 2025–26 targets** — none covers the freshly confirmed set: OpenHands (triggers/paths extensions), Replit Agent, GitLab Duo (skills + slash-command metadata), Junie (`.junie/`), WorkBuddy/Zencoder/Bolt.diy, Kiro.
5. **Validation/audit at scale** — only transskill audits; none validates SKILL.md against agentskills.io spec + per-agent constraints (name regex, description length caps, reserved words).
6. **Round-trip & drift** — only rulesync/agnostic-ai offer sync-style workflows, and only for their own spec; nobody does canonical→N→canonical with idempotence tests.

---

# Sources (primary, fetched this session)
- Aider: https://aider.chat/docs/usage/conventions.html · https://aider.chat/docs/config/aider_conf.html
- AntiGravity: https://antigravity.google/docs/skills · https://antigravity.google/docs/customization-discovery · https://antigravity.google/docs/migration/workflows-to-skills · https://codelabs.developers.google.com/autonomous-ai-developer-pipelines-antigravity
- WorkBuddy: https://www.workbuddy.ai/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills · https://open.workbuddy.cn/docs/skill · https://news.qiniu.com/archives/1785981167161
- Zencoder: https://docs.zencoder.ai/features/skills · https://docs.zencoder.ai/features/ai-agents
- Kimi: https://www.kimi-cli.com/en/customization/skills.html
- Bolt: https://support.bolt.new/building/skills (Bolt.new) · https://agents.dancingteeth.net/tools/bolt-diy (bolt.diy review)
- Amazon Q/Kiro: https://aws.amazon.com/about-aws/whats-new/2025/07/amazon-q-developer-cli-custom-agents/ · https://aws.amazon.com/blogs/devops/overcome-development-disarray-with-amazon-q-developer-cli-custom-agents/ · https://kiro.dev/docs/upgrade-guides/migrating-from-q · https://kiro.dev/docs/skills · https://kiro.dev/docs/custom-agents
- Firecrawl: https://github.com/firecrawl/skills (snippet) · https://github.com/firecrawl/cli (snippet)
- OpenManus: https://github.com/sandraschi/openmanus-mcp (snippet)
- 2a: https://docs.openhands.dev/overview/skills · https://docs.replit.com/features/agent/skills · https://docs.gitlab.com/user/duo_agent_platform/customize/agent_skills/ · https://junie.jetbrains.com/docs/agent-skills.html (403; paths via agnostic-ai) · https://cloud.tencent.cn/document/product/1831/137020 · https://www.morphllm.com/agents-md-guide · https://vercel.com/docs/agent-resources/skills · https://agnostic-ai.org/docs/targets/ · https://agnostic-ai.org/docs/targets/junie/
- 2b registries: registry.npmjs.org/{transskill, agentport, hermes-skillforge, rulesync, @skillkit/agents} · pypi.org/pypi/skillcast/json · https://agnostic-ai.org · https://www.awesomeskills.dev/en/skill/rogerchappel-skillforge
