# Launch copy / 发布文案

Ready-to-paste copy for publishing the repo. Pick per platform.

## GitHub About (repo description, max 350 chars)

**English (recommended, ~240 chars):**

> Write one skill. Ship it to every agent. Zero-dependency CLI that
> compiles one canonical SKILL.md into the native formats of 45+ AI
> coding agents — Claude Code, Cursor, Codex, Gemini, Copilot, Cline,
> Aider — with a loss-aware mapping report.

**Shorter variant (~130 chars):**

> Write one skill. Ship it to every agent. One SKILL.md → 45+ agents,
> zero dependencies, with loss-aware mapping reports.

**中文 (~140 字):**

> 写一个 skill，发布到所有 agent。零依赖 CLI，把一份规范 SKILL.md
> 一键编译成 45+ 个 AI 编程 Agent 的原生格式（Claude Code、Cursor、
> Codex、Gemini、Copilot、Cline、Aider……），并附"有损映射报告"，
> 每个字段的取舍透明可见。

## GitHub Topics (repo tags)

```
ai-agents, skills, skill-md, claude-code, cursor, codex, gemini-cli,
copilot, developer-tools, coding-agents, cli, python, agentskills
```

## Hacker News — Show HN

**Title (≤80 chars):**

> Show HN: SkillBridge — one SKILL.md, compiled to 45+ coding agents

**Body:**

> Every coding agent grew its own skill format in 2025–26. I got tired
> of maintaining N copies that drift apart, so I built a zero-dependency
> Python CLI around one canonical SKILL.md.
>
> - 45 targets: skill dirs, rules files, merged instructions, and
>   agents with NO skill system (Cline rules/workflows, Aider
>   conventions, Copilot instructions/agents/prompts, Kiro steering)
> - every path/frontmatter schema verified against vendor docs
> - `sync --report` shows exactly which fields survive in each agent
>   (most converters drop them silently)
> - idempotent: re-sync replaces only its own marked blocks
>
> Feedback welcome — especially "your agent is missing" or "this path
> changed again".

## 中文社区帖（V2EX / 掘金 / 知乎）

**标题：**

> 写一个 Skill，发到 45 个 AI 编程 Agent —— 开源了

**正文骨架：**

> 2025–2026 年每个编程 Agent 都长出了自己的 skill 格式，但细节
> 各不相同：Gemini 只认 name+description 且必须单行，Cursor 用
> paths 不用 globs，Cline 和 Aider 干脆没有 SKILL.md 系统，Codex
> 官方路径还从 .codex/skills 漂移到了 .agents/skills。
>
> 于是做了 skillbridge：一份规范 SKILL.md，`skillbridge sync` 一键
> 编译成 45 个目标的原生格式，零依赖、幂等、带"有损映射报告"
> （哪些字段在哪个 agent 活不下来，明明白白告诉你）。
>
> 所有路径和 frontmatter 字段都对照官方文档核实过，调研笔记
> （含置信度和冲突标注）开源在 research/ 目录里。
>
> 求 star，更求拍砖：哪个 agent 缺了、哪个路径又变了，issue 见。

## 演示 GIF 脚本（30 秒）

1. `skillbridge list` — 展示 45 个 target 列表（截取首尾）
2. `skillbridge init sql-query-reviewer` — 创建规范 skill
3. `skillbridge sync --root demo` — 滚动展示写入的目录树
4. `skillbridge sync --report` — 展示有损映射报告
5. 打开 `.windsurf/rules/*.md` + `AGENTS.md` 展示合并效果

录制建议：用 `ttyd` / `asciinema`（`asciinema rec` 一条命令，
上传后有播放器），或直接录屏截 GIF（首屏 ≤2MB）。
