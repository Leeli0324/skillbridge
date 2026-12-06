"""skill-dir family: agents with a native ``skills/<name>/SKILL.md`` layout.

Nearly all agents now converge on the open `agentskills.io` standard
(SKILL.md + YAML frontmatter, name+description required). Differences
that matter: which directory each agent scans, which extra frontmatter
keys each accepts (some reject unknown keys), and a few quirks
(Gemini: single-line description only; Codex: space-delimited
allowed-tools; Cursor: ``paths`` instead of ``globs``; WorkBuddy:
comma-separated allowed-tools, extra keys rejected).

Sidecar files (``scripts/``, ``references/``, ``assets/``...) are
copied verbatim into each skill-dir target so skills that ship helper
scripts keep working everywhere.

Source: research/agents-group-*.md (vendor docs, fetched 2026-11).
"""

from __future__ import annotations

from typing import List, Optional

from ..frontmatter import yaml_scalar
from ..model import Skill
from .base import OutputFile, Target
from .renderers import render_skill_markdown, yaml_list

# Safe portable subset (agentskills.io): accepted by claude.ai/API which
# REJECTS unknown keys.
PORTABLE = ["name", "description", "license", "allowed-tools"]


class SkillDirTarget(Target):
    """Emits ``<dir>/<skill.name>/SKILL.md`` plus sidecar files.

    ``field_map`` renames canonical keys to the agent's native spelling;
    ``fields`` selects which canonical keys are emitted. ``carries``
    defaults to ``fields`` (canonical names) so the loss report always
    matches what was actually written.
    """

    kind = "skill-dir"

    def __init__(
        self,
        id: str,
        label: str,
        project_dir: Optional[str],
        user_dir: Optional[str] = None,
        fields: Optional[List[str]] = None,
        field_map: Optional[dict] = None,
        description: str = "",
        carries: Optional[tuple] = None,
    ):
        self.id = id
        self.label = label
        self.project_dir = project_dir
        self.user_dir = user_dir
        self.fields = fields or PORTABLE
        self.field_map = field_map or {}
        self.description = description
        self.carries = carries if carries is not None else tuple(self.fields)
        if project_dir is None:
            self.scopes = ("user",)
        elif user_dir is not None:
            self.scopes = ("project", "user")
        else:
            self.scopes = ("project",)

    def _base(self, scope: str) -> str:
        if scope == "user":
            return self.user_dir.rstrip("/")
        return self.project_dir.rstrip("/")

    def emit(self, skill: Skill, scope: str) -> List[OutputFile]:
        base = self._base(scope)
        outs = [
            OutputFile(
                rel_path="{}/{}/SKILL.md".format(base, skill.name),
                content=render_skill_markdown(skill, self.fields, self.field_map),
            )
        ]
        outs.extend(self._sidecars(skill, base))
        return outs

    def _sidecars(self, skill: Skill, base: str) -> List[OutputFile]:
        """Copy scripts/references/assets/... verbatim next to SKILL.md."""
        outs: List[OutputFile] = []
        if skill.source is None or not skill.source.is_file():
            return outs
        folder = skill.source.parent
        if not folder.is_dir():
            return outs
        for path in sorted(folder.rglob("*")):
            if not path.is_file() or path.name == "SKILL.md":
                continue
            rel_part = path.relative_to(folder).as_posix()
            outs.append(
                OutputFile(
                    rel_path="{}/{}/{}".format(base, skill.name, rel_part),
                    source=path,
                )
            )
        return outs


class CursorSkillTarget(SkillDirTarget):
    """Cursor uses ``paths`` (not ``globs``) for file scoping."""

    def emit(self, skill: Skill, scope: str) -> List[OutputFile]:
        base = self._base(scope)
        lines = ["---", "name: {}".format(skill.name), "description: {}".format(yaml_scalar(skill.description))]
        if skill.globs:
            lines.append("paths: " + yaml_list(skill.globs))
        lines.append("---")
        lines.append("")
        lines.append(skill.body.strip())
        lines.append("")
        outs = [OutputFile(rel_path="{}/{}/SKILL.md".format(base, skill.name), content="\n".join(lines))]
        outs.extend(self._sidecars(skill, base))
        return outs


class GeminiSkillTarget(SkillDirTarget):
    """Gemini CLI: ONLY name + description; description must be single-line."""

    def emit(self, skill: Skill, scope: str) -> List[OutputFile]:
        base = self._base(scope)
        desc = yaml_scalar(" ".join(skill.description.split()))
        content = "---\nname: {}\ndescription: {}\n---\n\n{}\n".format(
            skill.name, desc, skill.body.strip()
        )
        outs = [OutputFile(rel_path="{}/{}/SKILL.md".format(base, skill.name), content=content)]
        outs.extend(self._sidecars(skill, base))
        return outs


class CodexSkillTarget(SkillDirTarget):
    """Codex: legacy alias ``.codex/skills`` (current docs: ``.agents/skills``);
    allowed-tools is space-delimited."""

    def emit(self, skill: Skill, scope: str) -> List[OutputFile]:
        base = self._base(scope)
        lines = ["---", "name: {}".format(skill.name), "description: {}".format(yaml_scalar(skill.description))]
        if skill.license:
            lines.append("license: {}".format(yaml_scalar(skill.license)))
        if skill.allowed_tools:
            lines.append("allowed-tools: {}".format(yaml_scalar(" ".join(skill.allowed_tools))))
        lines.append("---")
        lines.append("")
        lines.append(skill.body.strip())
        lines.append("")
        outs = [OutputFile(rel_path="{}/{}/SKILL.md".format(base, skill.name), content="\n".join(lines))]
        outs.extend(self._sidecars(skill, base))
        return outs


class WorkBuddySkillTarget(SkillDirTarget):
    """WorkBuddy: only 5 fields allowed; allowed-tools is a comma string."""

    def emit(self, skill: Skill, scope: str) -> List[OutputFile]:
        base = self._base(scope)
        lines = ["---", "name: {}".format(skill.name), "description: {}".format(yaml_scalar(skill.description))]
        if skill.allowed_tools:
            lines.append("allowed-tools: {}".format(yaml_scalar(",".join(skill.allowed_tools))))
        lines.append("---")
        lines.append("")
        lines.append(skill.body.strip())
        lines.append("")
        outs = [OutputFile(rel_path="{}/{}/SKILL.md".format(base, skill.name), content="\n".join(lines))]
        outs.extend(self._sidecars(skill, base))
        return outs


def build_skill_dir_targets() -> List[Target]:
    return [
        SkillDirTarget(
            "claude-code",
            "Claude Code (Anthropic)",
            ".claude/skills",
            ".claude/skills",
            fields=["name", "description", "license", "allowed-tools", "when-to-use", "globs"],
            field_map={"when-to-use": "when_to_use", "globs": "paths"},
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
            None,  # project level reads .agents/skills (agents-standard target)
            ".gemini/config/skills",
            fields=["name", "description"],
            description="User-level skills dir (project level via agents-standard)",
        ),
    ]
