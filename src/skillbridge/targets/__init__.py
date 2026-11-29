"""Target registry: every supported agent, by id."""

from __future__ import annotations

from typing import List

from .base import Target, TargetRegistry
from .instructions import build_instructions_targets
from .rules import build_rules_targets
from .skill_dir import build_skill_dir_targets


def build_registry() -> TargetRegistry:
    registry = TargetRegistry()
    for target in build_skill_dir_targets():
        registry.register(target)
    for target in build_rules_targets():
        registry.register(target)
    for target in build_instructions_targets():
        registry.register(target)
    return registry


def all_targets() -> List[Target]:
    return build_registry().all()
