"""skill-dir family: agents with a native ``skills/<name>/SKILL.md`` layout.

Nearly all agents now converge on the open `agentskills.io` standard
(SKILL.md + YAML frontmatter, name+description required). Differences
that matter: which directory each agent scans, which extra frontmatter
keys each accepts (some reject unknown keys), and a few quirks
(Gemini: single-line description only; Codex: space-delimited
allowed-tools; Cursor: ``paths`` instead of ``globs``; WorkBuddy:
comma-separated allowed-tools, extra keys rejected).

Source: research/agents-group-*.md (vendor docs, fetched 2026-11).
"""

from __future__ import annotations

from typing import List, Optional

from ..model import Skill
from .base import OutputFile, Target
from .renderers import render_skill_markdown

# Safe portable subset (agentskills.io): accepted by claude.ai/API which
# REJECTS unknown keys.
PORTABLE = ["name", "description", "license", "allowed-tools"]


class SkillDirTarget(Target):
    """Emits ``<dir>/<skill.name>/SKILL.md`` for one or both scopes."""

    kind = "skill-dir"

    def __init__(
        self,
        id: str,
        label: str,
        project_dir: str,
        user_dir: Optional[str] = None,
        fields: Optional[List[str]] = None,
        description: str = "",
        carries: Optional[tuple] = None,
    ):
        self.id = id
        self.label = label
        self.project_dir = project_dir
        self.user_dir = user_dir
        self.fields = fields or PORTABLE
        self.description = description
        self.carries = carries if carries is not None else tuple(self.fields)
        self.scopes = ("project", "user") if user_dir else ("project",)

    def emit(self, skill: Skill, scope: str) -> List[OutputFile]:
        base = self.user_dir if scope == "user" else self.project_dir
        rel = "{}/{}/SKILL.md".format(base.rstrip("/"), skill.name)
        return [OutputFile(rel_path=rel, content=render_skill_markdown(skill, self.fields))]


class CursorSkillTarget(SkillDirTarget):
    """Cursor uses ``paths`` (not ``globs``) for file scoping."""

    def emit(self, skill: Skill, scope: str) -> List[OutputFile]:
        base = self.user_dir if scope == "user" else self.project_dir
        rel = "{}/{}/SKILL.md".format(base.rstrip("/"), skill.name)
        lines = ["---", "name: {}".format(skill.name), "description: {}".format(skill.description)]
        if skill.globs:
            lines.append("paths: [{}]".format(", ".join(skill.globs)))
        lines.append("---")
        lines.append("")
        lines.append(skill.body.strip())
        lines.append("")
        return [OutputFile(rel_path=rel, content="\n".join(lines))]


class GeminiSkillTarget(SkillDirTarget):
    """Gemini CLI: ONLY name + description; description must be single-line."""

    def emit(self, skill: Skill, scope: str) -> List[OutputFile]:
        base = self.user_dir if scope == "user" else self.project_dir
        rel = "{}/{}/SKILL.md".format(base.rstrip("/"), skill.name)
        desc = " ".join(skill.description.split())
        content = "---\nname: {}\ndescription: {}\n---\n\n{}\n".format(
            skill.name, desc, skill.body.strip()
        )
        return [OutputFile(rel_path=rel, content=content)]


class CodexSkillTarget(SkillDirTarget):
    """Codex: legacy alias ``.codex/skills`` (current docs: ``.agents/skills``);
    allowed-tools is space-delimited."""

    def emit(self, skill: Skill, scope: str) -> List[OutputFile]:
        base = self.user_dir if scope == "user" else self.project_dir
        rel = "{}/{}/SKILL.md".format(base.rstrip("/"), skill.name)
        lines = ["---", "name: {}".format(skill.name), "description: {}".format(skill.description)]
        if skill.license:
            lines.append("license: {}".format(skill.license))
        if skill.allowed_tools:
            lines.append("allowed-tools: \"{}\"".format(" ".join(skill.allowed_tools)))
        lines.append("---")
        lines.append("")
        lines.append(skill.body.strip())
        lines.append("")
        return [OutputFile(rel_path=rel, content="\n".join(lines))]


class WorkBuddySkillTarget(SkillDirTarget):
    """WorkBuddy: only 5 fields allowed; allowed-tools is a comma string."""

    def emit(self, skill: Skill, scope: str) -> List[OutputFile]:
        base = self.user_dir if scope == "user" else self.project_dir
        rel = "{}/{}/SKILL.md".format(base.rstrip("/"), skill.name)
        lines = ["---", "name: {}".format(skill.name), "description: {}".format(skill.description)]
        if skill.allowed_tools:
            lines.append("allowed-tools: {}".format(",".join(skill.allowed_tools)))
        lines.append("---")
        lines.append("")
        lines.append(skill.body.strip())
        lines.append("")
        return [OutputFile(rel_path=rel, content="\n".join(lines))]


def build_skill_dir_targets() -> List[Target]:
    return [
        SkillDirTarget(
            "claude-code",
            "Claude Code (Anthropic)",
            ".claude/skills",
            ".claude/skills",
            fields=PORTABLE,
            description="Skills directory; description-triggered + /name",
        ),
        CursorSkillTarget(
            "cursor",
            "Cursor",
            ".cursor/skills",
            ".cursor/skills",
            carries=("name", "description", "globs"),
            description="Skills directory; name must match folder",
        ),
        CodexSkillTarget(
            "codex",
            "Codex (OpenAI)",
            ".codex/skills",
            carries=("name", "description", "license", "allowed-tools"),
            description="Legacy alias dir; current docs use .agents/skills (see agents-standard)",
        ),
        GeminiSkillTarget(
            "gemini",
            "Gemini CLI (Google)",
            ".gemini/skills",
            ".gemini/skills",
            carries=("name", "description"),
            description="Skills directory; name + description only, single-line",
        ),
        SkillDirTarget(
            "opencode",
            "OpenCode",
            ".opencode/skills",
            ".config/opencode/skills",
            fields=["name", "description"],
            description="Skills directory; description required for discovery",
        ),
        SkillDirTarget(
            "roo",
            "Roo Code",
            ".roo/skills",
            ".roo/skills",
            fields=["name", "description", "license"],
            description="Skills directory; name must match folder",
        ),
        SkillDirTarget(
            "kilocode",
            "Kilo Code",
            ".kilocode/skills",
            ".kilocode/skills",
            fields=["name", "description", "license"],
            description="Skills directory; name must match folder",
        ),
        SkillDirTarget(
            "crush",
            "Crush (Charm)",
            ".crush/skills",
            ".config/crush/skills",
            fields=["name", "description", "license"],
            description="Skills directory; description-triggered + palette",
        ),
        SkillDirTarget(
            "hermes",
            "Hermes Agent (Nous)",
            ".hermes/skills",
            ".hermes/skills",
            fields=["name", "description", "version", "license"],
            description="Skills directory; project skills need `hermes skills trust`",
        ),
        SkillDirTarget(
            "factory",
            "Factory (Droid)",
            ".factory/skills",
            fields=["name", "description", "version"],
            description="Skills directory (preferred mechanism)",
        ),
        SkillDirTarget(
            "copilot",
            "GitHub Copilot (agent skills)",
            ".github/skills",
            ".copilot/skills",
            fields=PORTABLE,
            description="Agent skills directory (VS Code / cloud agent)",
        ),
        SkillDirTarget(
            "agents-standard",
            "Agent Skills standard (.agents/skills): Codex, Amp, Cursor, Gemini, OpenCode, OpenHands, Replit, Roo, Crush, OpenClaw, Hermes, AntiGravity, Zencoder, …",
            ".agents/skills",
            ".agents/skills",
            fields=PORTABLE,
            description="The cross-agent open standard directory",
        ),
        SkillDirTarget(
            "kiro-skills",
            "Kiro (AWS) agent skills",
            ".kiro/skills",
            ".kiro/skills",
            fields=PORTABLE,
            description="Agent skills directory (agentskills.io)",
        ),
        SkillDirTarget(
            "kimi",
            "Kimi CLI (Moonshot)",
            ".kimi/skills",
            fields=["name", "description", "license"],
            description="Skills directory; /skill:<name> invocation; also reads .claude/.codex/.agents",
        ),
        WorkBuddySkillTarget(
            "workbuddy",
            "WorkBuddy (Tencent)",
            ".workbuddy/skills",
            ".workbuddy/skills",
            carries=("name", "description", "allowed-tools"),
            description="User-level skills directory; only 5 frontmatter fields allowed",
        ),
        SkillDirTarget(
            "codebuddy",
            "CodeBuddy Code (Tencent)",
            ".codebuddy/skills",
            ".codebuddy/skills",
            fields=PORTABLE,
            description="Skills directory; /skill-name manual + auto-invoke",
        ),
        SkillDirTarget(
            "junie",
            "JetBrains Junie",
            ".junie/skills",
            fields=["name", "description", "license"],
            description="Skills directory; also reads .junie/AGENTS.md (see junie-md)",
        ),
        SkillDirTarget(
            "antigravity",
            "AntiGravity (Google)",
            ".agents/skills",
            ".gemini/config/skills",
            fields=["name", "description"],
            description="User-level skills dir (project level via agents-standard)",
        ),
    ]
