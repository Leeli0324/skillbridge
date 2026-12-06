# skillbridge

**写一个 Skill，发布到所有 Agent。**

零依赖的命令行工具，把一份规范 `SKILL.md` 一键编译成 **45 个目标
的原生 skill/rule/instruction 格式**，覆盖主流 AI 编程 Agent ——
Claude Code、Cursor、Codex、Gemini CLI、OpenCode、Amp、Cline、
Roo Code、Kilo Code、Crush、OpenClaw、Hermes Agent、GitHub Copilot、
Windsurf、Jules、Qwen Code、Trae、Kiro、Augment、Zed、Goose、
Factory、Qoder、Warp、Aider、Kimi CLI、CodeBuddy、Junie、WorkBuddy、
Amazon Q、AntiGravity，以及跨 Agent 的
[agentskills.io](https://agentskills.io) 标准目录。

[English](README.md) | [中文](README.zh-CN.md)

[![ci](https://github.com/leeli0324/skillbridge/actions/workflows/ci.yml/badge.svg)](https://github.com/leeli0324/skillbridge/actions)
[![license: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![python: 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/)

> ⚠️ PyPI 包名是 **`skillbridge-cli`** —— PyPI 上的 `skillbridge` 是
> 一个无关的 EDA 软件包。

---

## 为什么需要它

2025–2026 年，每个编程 Agent 都长出了自己的 skill 体系：

| Agent | Skill 存放位置 |
|---|---|
| Claude Code | `.claude/skills/<name>/SKILL.md` |
| Cursor | `.cursor/skills/<name>/SKILL.md` + `.cursor/rules/*.mdc` |
| Codex | `.agents/skills/<name>/SKILL.md`（旧目录 `.codex/skills/`） |
| Gemini CLI | `.gemini/skills/<name>/SKILL.md`（**只认** name+description） |
| Copilot | `.github/skills/`、`copilot-instructions.md`、`.github/agents/`、`.github/prompts/` |
| Cline | **根本没有 SKILL.md** —— 只有带 `paths:` 的 rules 和 workflows |
| Aider | **根本没有 SKILL.md** —— 只有 conventions + `read:` 配置 |
| Kiro | `.kiro/skills/` + 带 `inclusion:` 的 steering 文件 |
| ... | ... |

手工为 20+ 个 Agent 维护同一份 skill，意味着 20 份会逐渐漂移的副本。
**skillbridge 只保留一份源，其余全部自动生成** —— 包括那些根本没有
skill 系统的 Agent。

```bash
# 一份规范 skill，一条命令：
skillbridge sync
# -> .claude/skills/...、.cursor/rules/...、AGENTS.md、JULES.md、...
```

## 快速开始

```bash
# 安装（零运行时依赖）
pip install skillbridge-cli
# 或直接从仓库安装（不依赖 PyPI）：
pipx install git+https://github.com/leeli0324/skillbridge
# 或完全不安装：
git clone https://github.com/leeli0324/skillbridge && cd skillbridge
export PYTHONPATH=src   # python -m skillbridge ...

# 新建一个 skill
skillbridge init sql-query-reviewer

# 编辑 skills/sql-query-reviewer/SKILL.md，然后一键发布到所有 Agent：
skillbridge sync               # 项目级，全部 Agent
skillbridge sync --scope user  # 同时安装到你的 ~/ 用户级目录
skillbridge sync --agents claude-code,cursor,copilot-instructions

# 安全：绝不覆盖非它管理的文件
skillbridge sync --dry-run     # 先预览所有改动
skillbridge sync --force       # 显式覆盖外来/被手工修改的文件

# CI 模式：目录与 skills/ 漂移时 exit 1
skillbridge sync --check

# 查看每个字段在各个 Agent 中的存活情况（有损映射报告）：
skillbridge sync --report

# 校验 skill 是否合规：
skillbridge check

# 清理已删除 skill 的文件（受管文件 + 合并块）：
skillbridge clean
```

执行 `skillbridge list` 查看完整支持矩阵。

## 示例：一个 SQL 审查 skill → 所有 Agent

以仓库自带的
[`skills/sql-query-reviewer/SKILL.md`](skills/sql-query-reviewer/SKILL.md) 为例：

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

执行 `skillbridge sync` 后，它落进每个 Agent 的原生"方言"：

```text
demo/
├── .claude/skills/sql-query-reviewer/SKILL.md       # Claude Code（paths: + when_to_use:）
├── .cursor/skills/sql-query-reviewer/SKILL.md       # Cursor（用 paths: 而非 globs:）
├── .cursor/rules/sql-query-reviewer.mdc             # Cursor rules
├── .codex/skills/sql-query-reviewer/SKILL.md        # Codex（allowed-tools 用空格分隔）
├── .gemini/skills/sql-query-reviewer/SKILL.md       # Gemini（只允许 name+description）
├── .agents/skills/sql-query-reviewer/SKILL.md       # agentskills.io 标准目录（12+ Agent 共读）
├── .kiro/skills/ + .kiro/steering/sql-query-reviewer.md  # Kiro（inclusion: fileMatch）
├── .windsurf/rules/sql-query-reviewer.md            # Windsurf（trigger: glob）
├── .augment/rules/sql-query-reviewer.md             # Augment（type: agent_requested）
├── .clinerules/sql-query-reviewer.md                # Cline rule（paths: frontmatter）
├── .clinerules/workflows/sql-query-reviewer.md      # Cline workflow（/name.md 手动触发）
├── .aider/rules/sql-query-reviewer.md               # Aider convention
├── .github/copilot-instructions.md                  # Copilot（合并写入，始终加载）
├── .github/agents/ · .github/prompts/ · .github/instructions/
├── AGENTS.md · GEMINI.md · JULES.md · QWEN.md · QODER.md · CRUSH.md · .goosehints
└── ...（共 45 个目标）
```

**同一份 skill**，三种不同方言的真实输出：

Cursor rules（`.mdc`）—— globs 是带引号的 YAML 列表：

```markdown
---
description: Review SQL queries, migrations and ORM query code for ...
globs: ['**/*.sql', '**/migrations/**', '**/*.prisma']
alwaysApply: false
---
# SQL Query Reviewer
...
```

Kiro steering —— `always`/`globs` 被映射为 `inclusion: fileMatch`：

```markdown
---
inclusion: fileMatch
fileMatchPattern: ['**/*.sql', '**/migrations/**', '**/*.prisma']
---
# SQL Query Reviewer
...
```

Gemini CLI —— 最严格的方言，只保留 `name` + `description`：

```markdown
---
name: sql-query-reviewer
description: Review SQL queries, migrations and ORM query code for ...
---
# SQL Query Reviewer
...
```

`sync --report` 把每个 Agent 的字段取舍明明白白列出来（报告与实际
写入的字段始终一致）：

```text
  claude-code     sql-query-reviewer  carries [name, description, license, allowed-tools, when-to-use, globs]; drops [version, tags, always]
  cursor          sql-query-reviewer  carries [name, description, globs]; drops [license, version, tags, always, allowed-tools, when-to-use]
  gemini          sql-query-reviewer  carries [name, description]; drops [license, version, tags, globs, always, allowed-tools, when-to-use]
  kiro-steering   sql-query-reviewer  carries [description, globs, always]; drops [name, license, version, tags, allowed-tools, when-to-use]
  aider-rules     sql-query-reviewer  carries [description]; drops [name, license, version, tags, globs, always, allowed-tools, when-to-use]
```

## 规范格式

你的 skill 存放在 `skills/<name>/SKILL.md` —— 它是 Claude Code
SKILL.md 格式的超集，所以这份规范文件本身就能被 Claude Code 直接使用
（OpenClaw、GitLab Duo 等也会直接读 `skills/` 目录）。

| 字段 | 必填 | 含义 |
|---|---|---|
| `name` | ✅ | kebab-case 标识符；必须与文件夹名一致 |
| `description` | ✅ | Agent 匹配的依据 —— 要包含 "Use when..." 触发语 |
| `license` / `version` / `tags` | – | 目标格式支持时原样传递 |
| `globs` | – | 触发该 skill/rule 的文件模式 |
| `always` | – | 在支持"常驻规则"的 Agent 中同时输出为 always-on rule |
| `allowed-tools` | – | 工具白名单提示（支持该字段的 Agent 才生效） |

## 工作原理

![architecture](docs/architecture.svg)

1. **解析** —— 一个零依赖的 YAML 子集解析器读取 frontmatter
   （标量、行内/块级列表、块标量）。
2. **渲染** —— 每个目标是一个小类，把规范 skill 映射为该 Agent
   **官方文档描述**的原生形态：
   - *skill-dir* 族：重新输出 `SKILL.md` 并过滤 frontmatter（Claude
     Code 得到可移植子集 + `paths`/`when_to_use`；Gemini 只给
     name+description；Cursor 把 `globs` 换成 `paths`；WorkBuddy 用
     逗号分隔的 `allowed-tools`……）。**侧车文件**
     （`scripts/`、`references/`、`assets/`）原样复制到 skill 旁边；
   - *rules* 族：输出该 Agent 的 rules schema（Windsurf 的 `trigger:`、
     Kiro steering 的 `inclusion:`、Augment 和 Qoder 的 `type:`、
     Cline 的 `paths:`、Copilot 路径指令的 `applyTo`……）。纯
     Markdown rules 的 Agent（Roo、Kilo、Amazon Q、Qwen）**完全不写
     frontmatter**；
   - *instructions* 族：把内容追加到该 Agent 的合并上下文文件
     （`AGENTS.md`、`GEMINI.md`、`JULES.md`、`.goosehints`……）；
   - *无 skill 系统的 Agent*：Aider 得到 conventions 文件、Cline 得到
     workflows、Copilot/Factory/Amazon Q 得到 agents/prompts/commands。
   所有产出的 frontmatter 保证是合法 YAML（标量除非可证明安全否则
   一律加引号，glob 一律是带引号的列表）。
3. **幂等合并** —— 合并文件使用
   `<!-- skillbridge: <name> -->` 标记。重复执行 `sync` 只会替换
   自己的块，且**字节级稳定**（第二次运行零 diff）；手写内容永不被
   碰；标记损坏时直接报错退出，而不是截断文件。
4. **所有权清单** —— 每个写出的文件都记录在
   `.skillbridge/manifest.json`（含内容哈希）。已存在但不在清单里
   （外来文件）或写入后被手工修改的文件会被**拒绝覆盖**，除非显式
   加 `--force`。`clean` 依据清单删除已移除 skill 的文件。
5. **诚实报告损耗** —— `sync --report` 的字段取舍与渲染器共用同一张
   字段表，报告永远与实际产物一致。

## 支持的 Agent（45 个目标）

`skillbridge list` 输出实时矩阵。概览：

| 族 | 目标 |
|---|---|
| skill-dir (18) | `claude-code`, `cursor`, `codex`, `gemini`, `opencode`, `roo`, `kilocode`, `crush`, `hermes`, `factory`, `copilot`, `agents-standard`, `kiro-skills`, `kimi`, `workbuddy`, `codebuddy`, `junie`, `antigravity` |
| rules (13) | `cursor-rules`, `windsurf`, `cline-rules`, `cline-workflows`, `roo-rules`, `kilo-rules`, `trae`, `qwen-rules`, `kiro-steering`, `augment-rules`, `qoder-rules`, `amazonq-rules`, `aider-rules` |
| instructions (14) | `copilot-instructions`, `copilot-agents`, `copilot-prompts`, `copilot-path-instructions`, `agents-md`, `gemini-md`, `jules-md`, `qwen-md`, `crush-md`, `qoder-md`, `goosehints`, `factory-commands`, `amazonq-prompts`, `junie-md` |

路径与 schema 均对照各 Agent 官方文档**在可访问范围内**核实；每个
agent 的置信度（high/medium/low）与来源链接保存在
[`research/`](research/) 目录。无法第一手验证的目标会在
`skillbridge list` 中标注。

## 为什么选 skillbridge（对比同类工具）

对比快照（2026-11-29；完整带链接表格见
[research/agents-group-c.md](research/agents-group-c.md)）：

| | skillbridge | agnostic-ai | transskill | skillforge | Vercel Skills |
|---|---|---|---|---|---|
| 规范格式 | **SKILL.md 优先** | 自有规范 | 自有 IR | 自有格式 | 仅安装 |
| 目标数 | **45** | ~33 | 4–5 | 3 | 18+（仅安装） |
| 无 skill 系统的 Agent（Aider、Cline rules/workflows、Copilot instructions、Q prompts） | ✅ | 部分 | ❌ | ❌ | ❌ |
| 逐目标有损字段报告 | ✅ `--report` | 仅能力矩阵 | 4 种格式间的 `diff` | ❌ | ❌ |
| 所有权清单（拒绝覆盖外来文件） | ✅ | ❌ | ❌ | ❌ | 不适用 |
| 幂等标记合并（字节级稳定重跑） | ✅ | ✅ | ❌ | ❌ | 不适用 |
| 运行时依赖 | **零** | Go 二进制 | npm | npm | npm |
| 2025–26 新目标（Kiro、Kimi、Junie、CodeBuddy、WorkBuddy、Zencoder、GitLab Duo…） | ✅ | 部分 | ❌ | ❌ | 部分 |

Agent 格式演化很快。如果某个目标的约定变了，欢迎
[提 issue](https://github.com/leeli0324/skillbridge/issues) —— 新增或
修复一个目标大约只需 20 行代码（见 CONTRIBUTING）。

## 示例 Skills

可直接当模板抄的实战 skill（测试套件也在用）：

- [`skills/sql-query-reviewer`](skills/sql-query-reviewer/SKILL.md) —— 带 `globs` 的 SQL 审查
- [`skills/security-audit`](skills/security-audit/SKILL.md) —— 带 `allowed-tools` 的安全审查
- [`skills/release-notes-writer`](skills/release-notes-writer/SKILL.md) —— 块标量 description 写法

## 已知限制

- **侧车文件**（`scripts/`、`references/`、`assets/`）只会复制到
  skill-dir 族目标；rules/instructions 族无法携带，`--report` 会
  明确标注。
- **非 skill 机制**（Aider conventions、纯 Markdown rules、workflows、
  prompts）只携带 skill 正文和描述，不带激活元数据。
- 少数目标**未经第一方文档验证**（尤其是 `jules-md` —— 调研期间
  Google 文档不可达），已在列表中标注；保留它们是因为其文件约定
  无害。
- **Windows 路径**：用户级目录部分按 POSIX 假设，CI 在 Windows 上
  跑通，但个别 agent 的用户目录可能需要调整。
- 规范格式是**扁平** YAML 子集（frontmatter 不支持嵌套 map）；
  `metadata.opencode/autoinvoke` 这类富元数据在 roadmap 中。

## FAQ

**为什么不直接把 Claude Code 的 SKILL.md 到处复制？**
Claude Code 不会去读 `.cursor/`、`.codex/`、`AGENTS.md` 等位置；而且
有些 Agent 根本没有 skill 系统 —— Cline、Aider、Amazon Q CLI 需要
rules/conventions/prompts。skillbridge 会说每一种方言，包括"没有
方言"的。

**会覆盖我的文件吗？**
只会写它自己创建的文件（记录在 `.skillbridge/manifest.json`）。
外来文件和被手工修改过的文件会被拒绝并提示 `[conflict]`，除非你
显式加 `--force`。合并文件只会新增或替换自己的标记块。所有改动
可先用 `--dry-run` 预览。

**哪些字段在哪个 Agent 能存活？**
运行 `skillbridge sync --report`。每个 Agent 的原生格式确实缺一些
字段（Gemini 只要 name+description；Cline rules 只有 `paths:`
globs）。报告与渲染共用同一张字段表，永远与实际产物一致。

**能在 CI / monorepo 里用吗？**
可以 —— `skillbridge sync --check --root <path>` 在目录漂移时
exit 1；重跑字节级稳定，所以 check 结果可信（没有空白 churn）。

**为什么 PyPI 包名是 `skillbridge-cli`？**
PyPI 上的 `skillbridge` 已被一个无关的 EDA 项目占用，因此安装名
改为 `skillbridge-cli`；命令行仍是 `skillbridge`。

## 参与贡献

见 [CONTRIBUTING.md](CONTRIBUTING.md)。新增一个目标通常只需：在
`src/skillbridge/targets/` 里加一个 `SkillDirTarget`、`RulesTarget`
或 `InstructionsTarget` 实例，再加一行测试 —— 总共约 20 行。
运行测试：

```bash
pip install pyyaml           # 仅测试用的开发依赖
python -m unittest discover -s tests -v
```

## 许可证

MIT —— 见 [LICENSE](LICENSE)。
