"""instructions family: agents that read one merged context file, plus
per-skill agent/prompt/command files.

Merged-file skills are appended as marker-delimited sections (see
``skillbridge.merge``), so hand-written content is preserved and re-sync
is idempotent.
"""

from __future__ import annotations

from typing import List, Optional

from ..frontmatter import yaml_scalar
from ..model import Skill
from .base import OutputFile, Target
from .renderers import render_instructions_block


class InstructionsTarget(Target):
    """Merges every skill into a single context file."""

    kind = "instructions"

    def __init__(
        self,
        id: str,
        label: str,
        project_file: str,
        user_file: Optional[str] = None,
        heading: str = "Skill: {name}",
        description: str = "",
    ):
        self.id = id
        self.label = label
        self.project_file = project_file
        self.user_file = user_file
        self.heading = heading
        self.description = description
        self.carries = ("description",)
        self.scopes = ("project", "user") if user_file else ("project",)

    def emit(self, skill: Skill, scope: str) -> List[OutputFile]:
        rel = self.user_file if scope == "user" else self.project_file
        return [
            OutputFile(
                rel_path=rel,
                content=render_instructions_block(skill, heading=self.heading),
                merge=True,
            )
        ]

    def merged_path(self, scope: str) -> Optional[str]:
        return self.user_file if scope == "user" else self.project_file


class AgentFileTarget(Target):
    """Copilot-style per-agent files with name/description frontmatter."""

    kind = "instructions"

    def __init__(self, id: str, label: str, project_dir: str, description: str = ""):
        self.id = id
        self.label = label
        self.project_dir = project_dir
        self.description = description
        self.carries = ("name", "description")
        self.scopes = ("project",)

    def emit(self, skill: Skill, scope: str) -> List[OutputFile]:
        rel = "{}/{}.md".format(self.project_dir.rstrip("/"), skill.name)
        content = (
            "---\n"
            "name: {name}\n"
            "description: {description}\n"
            "---\n\n{body}\n"
        ).format(
            name=skill.name,
            description=yaml_scalar(skill.description),
            body=skill.body.strip(),
        )
        return [OutputFile(rel_path=rel, content=content)]


class PromptFileTarget(Target):
    """Slash-command prompt files with a ``description`` frontmatter."""

    kind = "instructions"

    def __init__(self, id: str, label: str, project_dir: str, filename: str = "{name}.prompt.md", description: str = ""):
        self.id = id
        self.label = label
        self.project_dir = project_dir
        self.filename = filename
        self.description = description
        self.carries = ("description",)
        self.scopes = ("project",)

    def emit(self, skill: Skill, scope: str) -> List[OutputFile]:
        rel = "{}/{}".format(self.project_dir.rstrip("/"), self.filename.format(name=skill.name))
        content = (
            "---\n"
            "description: {description}\n"
            "---\n\n{body}\n"
        ).format(
            description=yaml_scalar(skill.description),
            body=skill.body.strip(),
        )
        return [OutputFile(rel_path=rel, content=content)]


class CopilotPathInstructionsTarget(Target):
    """Path-specific Copilot instruction files: ``applyTo`` globs."""

    kind = "instructions"

    def __init__(self, id: str, label: str, project_dir: str, description: str = ""):
        self.id = id
        self.label = label
        self.project_dir = project_dir
        self.description = description
        self.carries = ("description", "globs")
        self.scopes = ("project",)

    def emit(self, skill: Skill, scope: str) -> List[OutputFile]:
        rel = "{}/{}.instructions.md".format(self.project_dir.rstrip("/"), skill.name)
        lines = [
            "---",
            "name: {}".format(skill.name.replace("-", " ").title()),
            "description: {}".format(yaml_scalar(skill.description)),
        ]
        if skill.globs:
            lines.append("applyTo: {}".format(yaml_scalar(",".join(skill.globs))))
        lines.append("---")
        lines.append("")
        lines.append(skill.body.strip())
        lines.append("")
        return [OutputFile(rel_path=rel, content="\n".join(lines))]


class FactoryCommandTarget(Target):
    """Factory (Droid) custom slash commands."""

    kind = "instructions"

    def __init__(self, id: str, label: str, project_dir: str, description: str = ""):
        self.id = id
        self.label = label
        self.project_dir = project_dir
        self.description = description
        self.carries = ("description",)
        self.scopes = ("project",)

    def emit(self, skill: Skill, scope: str) -> List[OutputFile]:
        rel = "{}/{}.md".format(self.project_dir.rstrip("/"), skill.name)
        content = (
            "---\n"
            "description: {description}\n"
            "---\n\n"
            "Use the {name} skill for this request.\n\n{body}\n"
        ).format(
            description=yaml_scalar(skill.description),
            name=skill.name,
            body=skill.body.strip(),
        )
        return [OutputFile(rel_path=rel, content=content)]


def build_instructions_targets() -> List[Target]:
    return [
        InstructionsTarget(
            "copilot-instructions",
            "GitHub Copilot (instructions)",
            ".github/copilot-instructions.md",
            description="Merged custom instructions, always loaded",
        ),
        InstructionsTarget(
            "agents-md",
            "AGENTS.md (Codex, OpenCode, Zed, Amp, Warp, Factory, Copilot, Goose, …)",
            "AGENTS.md",
            description="Merged into the project AGENTS.md standard",
        ),
        InstructionsTarget(
            "gemini-md",
            "Gemini CLI (GEMINI.md)",
            "GEMINI.md",
            ".gemini/GEMINI.md",
            description="Merged context file",
        ),
        InstructionsTarget(
            "jules-md",
            "Jules (Google)",
            "JULES.md",
            description="Merged context file (unverified: official docs unreachable)",
        ),
        InstructionsTarget(
            "qwen-md",
            "Qwen Code (QWEN.md)",
            "QWEN.md",
            description="Merged context file",
        ),
        InstructionsTarget(
            "crush-md",
            "Crush (CRUSH.md)",
            "CRUSH.md",
            description="Merged context file",
        ),
        InstructionsTarget(
            "qoder-md",
            "Qoder (QODER.md)",
            "QODER.md",
            description="Merged context file",
        ),
        InstructionsTarget(
            "goosehints",
            "Goose (Block)",
            ".goosehints",
            ".config/goose/.goosehints",
            description="Merged hints file; AGENTS.md also read (see agents-md)",
        ),
        AgentFileTarget(
            "copilot-agents",
            "GitHub Copilot (agents)",
            ".github/agents",
            description="Per-skill agent files, invoked with @<name>",
        ),
        PromptFileTarget(
            "copilot-prompts",
            "GitHub Copilot (prompts)",
            ".github/prompts",
            description="Per-skill slash-command prompt files",
        ),
        CopilotPathInstructionsTarget(
            "copilot-path-instructions",
            "GitHub Copilot (path instructions)",
            ".github/instructions",
            description="Path-specific instructions with applyTo globs",
        ),
        FactoryCommandTarget(
            "factory-commands",
            "Factory (Droid) commands",
            ".factory/commands",
            description="Per-skill slash commands (/<name>)",
        ),
        PromptFileTarget(
            "amazonq-prompts",
            "Amazon Q Developer prompts",
            ".amazonq/prompts",
            filename="{name}.md",
            description="Per-skill slash-command prompt files",
        ),
        InstructionsTarget(
            "junie-md",
            "JetBrains Junie (AGENTS.md)",
            ".junie/AGENTS.md",
            description="Merged into .junie/AGENTS.md guidelines",
        ),
    ]
