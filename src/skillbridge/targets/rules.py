"""rules family: agents that keep one small file per rule.

Different agents use different frontmatter schemas; each target here
matches its agent's documented schema (see research/agents-group-*.md).
Agents whose rules are plain Markdown (Roo, Kilo, Amazon Q, Qwen) get a
plain renderer with NO frontmatter — emitting an unverified schema is
worse than emitting none.
"""

from __future__ import annotations

from typing import List, Optional

from ..frontmatter import yaml_scalar
from ..model import Skill
from .base import OutputFile, Target
from .renderers import auto_header, render_plain_rule, render_rules_file, yaml_list


class RulesTarget(Target):
    """Emits one ``<path>/<skill.name><extension>`` file per skill with
    the common rules shape (description / globs / version / alwaysApply)."""

    kind = "rules"

    def __init__(
        self,
        id: str,
        label: str,
        project_dir: str,
        user_dir: Optional[str] = None,
        extension: str = ".md",
        extra_frontmatter: Optional[dict] = None,
        include_version: Optional[bool] = None,
        description: str = "",
        carries: Optional[tuple] = None,
    ):
        self.id = id
        self.label = label
        self.project_dir = project_dir
        self.user_dir = user_dir
        self.extension = extension
        self.extra_frontmatter = extra_frontmatter or {}
        self.description = description
        if carries is None:
            carries = ("description", "globs", "always", "version")
        self.carries = carries
        # Version is only emitted when the target's schema carries it.
        self.include_version = (
            include_version if include_version is not None else ("version" in self.carries)
        )
        self.scopes = ("project", "user") if user_dir else ("project",)

    def emit(self, skill: Skill, scope: str) -> List[OutputFile]:
        base = self.user_dir if scope == "user" else self.project_dir
        rel = "{}/{}{}".format(base.rstrip("/"), skill.name, self.extension)
        return [
            OutputFile(
                rel_path=rel,
                content=render_rules_file(
                    skill,
                    extra_frontmatter=self.extra_frontmatter,
                    include_version=self.include_version,
                ),
            )
        ]


class PlainRulesTarget(Target):
    """Plain-Markdown rules (Roo Code, Kilo Code, Amazon Q, Qwen)."""

    kind = "rules"

    def __init__(
        self,
        id: str,
        label: str,
        project_dir: str,
        user_dir: Optional[str] = None,
        description: str = "",
    ):
        self.id = id
        self.label = label
        self.project_dir = project_dir
        self.user_dir = user_dir
        self.description = description
        self.carries = ("description",)
        self.scopes = ("project", "user") if user_dir else ("project",)

    def emit(self, skill: Skill, scope: str) -> List[OutputFile]:
        base = self.user_dir if scope == "user" else self.project_dir
        rel = "{}/{}.md".format(base.rstrip("/"), skill.name)
        return [OutputFile(rel_path=rel, content=render_plain_rule(skill))]


class WindsurfRulesTarget(RulesTarget):
    """Windsurf frontmatter: description, trigger, globs (array)."""

    def emit(self, skill: Skill, scope: str) -> List[OutputFile]:
        if skill.always:
            trigger = "always"
        elif skill.globs:
            trigger = "glob"
        else:
            trigger = "model_decision"
        base = self.user_dir if scope == "user" else self.project_dir
        rel = "{}/{}{}".format(base.rstrip("/"), skill.name, self.extension)
        lines = ["---", "description: {}".format(yaml_scalar(skill.description))]
        lines.append("trigger: {}".format(trigger))
        if trigger == "glob":
            lines.append("globs: " + yaml_list(skill.globs))
        lines.append("---")
        lines.append("")
        header = auto_header(skill)
        if header:
            lines.append(header)
            lines.append("")
        lines.append(skill.body.strip())
        lines.append("")
        return [OutputFile(rel_path=rel, content="\n".join(lines))]


class ClineRulesTarget(Target):
    """Cline rules: optional ``paths:`` glob frontmatter; none = always-on."""

    kind = "rules"

    def __init__(self, id: str, label: str, project_dir: str, user_dir: Optional[str] = None, description: str = ""):
        self.id = id
        self.label = label
        self.project_dir = project_dir
        self.user_dir = user_dir
        self.description = description
        self.carries = ("globs",)
        self.scopes = ("project", "user") if user_dir else ("project",)

    def emit(self, skill: Skill, scope: str) -> List[OutputFile]:
        base = self.user_dir if scope == "user" else self.project_dir
        rel = "{}/{}.md".format(base.rstrip("/"), skill.name)
        lines = []
        if skill.globs and not skill.always:
            lines.append("---")
            lines.append("paths:")
            for g in skill.globs:
                lines.append("  - {}".format(yaml_scalar(g)))
            lines.append("---")
            lines.append("")
        header = auto_header(skill)
        if header:
            lines.append(header)
            lines.append("")
        lines.append(skill.body.strip())
        lines.append("")
        return [OutputFile(rel_path=rel, content="\n".join(lines))]


class WorkflowTarget(Target):
    """Manual slash-command markdown (Cline workflows)."""

    kind = "rules"

    def __init__(self, id: str, label: str, project_dir: str, user_dir: Optional[str] = None, description: str = ""):
        self.id = id
        self.label = label
        self.project_dir = project_dir
        self.user_dir = user_dir
        self.description = description
        self.carries = ("description",)
        self.scopes = ("project", "user") if user_dir else ("project",)

    def emit(self, skill: Skill, scope: str) -> List[OutputFile]:
        base = self.user_dir if scope == "user" else self.project_dir
        rel = "{}/{}.md".format(base.rstrip("/"), skill.name)
        header = auto_header(skill)
        if header:
            content = "{}\n\n{}\n\n{}".format(
                header, " ".join(skill.description.split()), skill.body.strip()
            )
        else:
            content = "{}\n\n{}".format(
                " ".join(skill.description.split()), skill.body.strip()
            )
        return [OutputFile(rel_path=rel, content=content + "\n")]


class TraeRulesTarget(RulesTarget):
    """Trae frontmatter: alwaysApply bool, description, comma-separated globs."""

    def emit(self, skill: Skill, scope: str) -> List[OutputFile]:
        base = self.user_dir if scope == "user" else self.project_dir
        rel = "{}/{}{}".format(base.rstrip("/"), skill.name, self.extension)
        lines = ["---"]
        lines.append("alwaysApply: {}".format("true" if skill.always else "false"))
        if not skill.always:
            lines.append("description: {}".format(yaml_scalar(skill.description)))
            if skill.globs:
                lines.append("globs: {}".format(yaml_scalar(",".join(skill.globs))))
        lines.append("---")
        lines.append("")
        header = auto_header(skill)
        if header:
            lines.append(header)
            lines.append("")
        lines.append(skill.body.strip())
        lines.append("")
        return [OutputFile(rel_path=rel, content="\n".join(lines))]


class KiroSteeringTarget(RulesTarget):
    """Kiro steering files: ``inclusion:`` frontmatter (always/fileMatch/auto/manual).

    Docs: kiro.dev/docs/steering. KIRO.md is NOT a current convention.
    """

    def emit(self, skill: Skill, scope: str) -> List[OutputFile]:
        base = self.user_dir if scope == "user" else self.project_dir
        rel = "{}/{}{}".format(base.rstrip("/"), skill.name, self.extension)
        lines = ["---"]
        if skill.always:
            lines.append("inclusion: always")
        elif skill.globs:
            lines.append("inclusion: fileMatch")
            lines.append("fileMatchPattern: " + yaml_list(skill.globs))
        else:
            lines.append("inclusion: auto")
            lines.append("name: {}".format(skill.name))
            lines.append("description: {}".format(yaml_scalar(skill.description)))
        lines.append("---")
        lines.append("")
        header = auto_header(skill)
        if header:
            lines.append(header)
            lines.append("")
        lines.append(skill.body.strip())
        lines.append("")
        return [OutputFile(rel_path=rel, content="\n".join(lines))]


class AugmentRulesTarget(RulesTarget):
    """Augment rules: ``type: always_apply | agent_requested | manual``.

    Docs: docs.augmentcode.com/setup-augment/guidelines. No globs field.
    """

    def emit(self, skill: Skill, scope: str) -> List[OutputFile]:
        base = self.user_dir if scope == "user" else self.project_dir
        rel = "{}/{}{}".format(base.rstrip("/"), skill.name, self.extension)
        type_ = "always_apply" if skill.always else "agent_requested"
        lines = ["---", "type: {}".format(type_)]
        if type_ == "agent_requested":
            lines.append("description: {}".format(yaml_scalar(skill.description)))
        lines.append("---")
        lines.append("")
        header = auto_header(skill)
        if header:
            lines.append(header)
            lines.append("")
        lines.append(skill.body.strip())
        lines.append("")
        return [OutputFile(rel_path=rel, content="\n".join(lines))]


class QoderRulesTarget(RulesTarget):
    """Qoder rules: ``type:`` field (always / model / files / manual)."""

    def emit(self, skill: Skill, scope: str) -> List[OutputFile]:
        base = self.user_dir if scope == "user" else self.project_dir
        rel = "{}/{}{}".format(base.rstrip("/"), skill.name, self.extension)
        if skill.always:
            type_ = "always"
        elif skill.globs:
            type_ = "files"
        else:
            type_ = "model"
        lines = ["---", "type: {}".format(type_)]
        if type_ == "model":
            lines.append("description: {}".format(yaml_scalar(skill.description)))
        if type_ == "files":
            lines.append("globs: {}".format(yaml_scalar(",".join(skill.globs))))
        lines.append("---")
        lines.append("")
        header = auto_header(skill)
        if header:
            lines.append(header)
            lines.append("")
        lines.append(skill.body.strip())
        lines.append("")
        return [OutputFile(rel_path=rel, content="\n".join(lines))]


class AiderConventionsTarget(Target):
    """Aider has no skills system: emit plain conventions files.

    Load them with ``aider --read .aider/rules/<name>.md`` or add the
    path to the ``read:`` key of ``.aider.conf.yml``.
    """

    kind = "rules"

    def __init__(self, id: str, label: str, project_dir: str, description: str = ""):
        self.id = id
        self.label = label
        self.project_dir = project_dir
        self.description = description
        self.carries = ("description",)
        self.scopes = ("project",)

    def emit(self, skill: Skill, scope: str) -> List[OutputFile]:
        rel = "{}/{}.md".format(self.project_dir.rstrip("/"), skill.name)
        content = "> {}\n\n{}".format(
            " ".join(skill.description.split()), skill.body.strip()
        )
        return [OutputFile(rel_path=rel, content=content + "\n")]


def build_rules_targets() -> List[Target]:
    return [
        RulesTarget(
            "cursor-rules",
            "Cursor Rules",
            ".cursor/rules",
            ".cursor/rules",
            extension=".mdc",
            include_version=False,
            carries=("description", "globs", "always"),
            description="alwaysApply + description + globs; prefer the cursor skills target",
        ),
        WindsurfRulesTarget(
            "windsurf",
            "Windsurf (Cascade)",
            ".windsurf/rules",
            ".codeium/windsurf/rules",
            extension=".md",
            carries=("description", "globs", "always"),
            description="Per-rule files; trigger: always|glob|model_decision",
        ),
        ClineRulesTarget(
            "cline-rules",
            "Cline Rules",
            ".clinerules",
            "Documents/Cline/Rules",
            description="Optional paths: glob frontmatter; none = always-on",
        ),
        WorkflowTarget(
            "cline-workflows",
            "Cline Workflows",
            ".clinerules/workflows",
            "Documents/Cline/Workflows",
            description="Manual slash-command markdown (/name.md)",
        ),
        PlainRulesTarget(
            "roo-rules",
            "Roo Code Rules",
            ".roo/rules",
            description="Plain-markdown rules (no frontmatter)",
        ),
        PlainRulesTarget(
            "kilo-rules",
            "Kilo Code Rules",
            ".kilocode/rules",
            description="Plain-markdown rules (no frontmatter)",
        ),
        TraeRulesTarget(
            "trae",
            "Trae (ByteDance)",
            ".trae/rules",
            ".trae/user_rules",
            extension=".md",
            carries=("description", "globs", "always"),
            description="alwaysApply bool + comma-separated globs",
        ),
        PlainRulesTarget(
            "qwen-rules",
            "Qwen Code (Alibaba)",
            ".qwen/rules",
            ".qwen/rules",
            description="Plain-markdown rules; also reads QWEN.md (see qwen-md target)",
        ),
        KiroSteeringTarget(
            "kiro-steering",
            "Kiro (AWS) steering",
            ".kiro/steering",
            ".kiro/steering",
            extension=".md",
            carries=("description", "globs", "always"),
            description="inclusion: always|fileMatch|auto|manual",
        ),
        AugmentRulesTarget(
            "augment-rules",
            "Augment Code rules",
            ".augment/rules",
            ".augment/rules",
            extension=".md",
            carries=("description", "always"),
            description="type: always_apply|agent_requested|manual (no globs)",
        ),
        QoderRulesTarget(
            "qoder-rules",
            "Qoder (Alibaba)",
            ".qoder/rules",
            extension=".md",
            carries=("description", "globs", "always"),
            description="type: always|model|files|manual",
        ),
        PlainRulesTarget(
            "amazonq-rules",
            "Amazon Q Developer rules",
            ".amazonq/rules",
            description="Plain-markdown rules (Q CLI frozen; Kiro is the successor)",
        ),
        AiderConventionsTarget(
            "aider-rules",
            "Aider conventions",
            ".aider/rules",
            description="Plain conventions; load via `read:` in .aider.conf.yml",
        ),
    ]
