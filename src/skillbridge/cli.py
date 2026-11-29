"""skillbridge CLI: write one skill, ship it to every agent.

Usage:
    skillbridge init <name>              scaffold skills/<name>/SKILL.md
    skillbridge list                     list supported agents/targets
    skillbridge check                    validate all skills in ./skills
    skillbridge sync [options]           compile skills/ to agent formats
    skillbridge clean [options]          remove blocks for deleted skills

sync options:
    --agents a,b,c   only these target ids (default: all)
    --scope s        project and/or user (default: project)
    --root PATH      project root (default: current directory)
    --dry-run        print planned writes, write nothing
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path
from typing import List

from . import __version__
from .model import Skill, discover_skills, load_skill, new_skill
from .sync import apply_writes, plan_sync, remove_stale_blocks
from .targets import build_registry
from .targets.base import Target


def _parse_scope(raw: str) -> List[str]:
    scopes = [s.strip() for s in raw.split(",") if s.strip()]
    for scope in scopes:
        if scope not in ("project", "user"):
            raise SystemExit("invalid --scope {!r}; use 'project' and/or 'user'".format(scope))
    return scopes or ["project"]


def _select_targets(registry, agents_raw: str) -> List[Target]:
    if not agents_raw:
        return registry.all()
    ids = [a.strip() for a in agents_raw.split(",") if a.strip()]
    return [registry.get(target_id) for target_id in ids]


def cmd_list(_args) -> int:
    registry = build_registry()
    print("skillbridge {} — supported agents/targets".format(__version__))
    print()
    print("{:<22} {:<42} {:<14} {}".format("TARGET", "AGENT", "KIND", "SCOPES"))
    for target in registry.all():
        print(
            "{:<22} {:<42} {:<14} {}".format(
                target.id,
                target.label,
                target.kind,
                ",".join(target.scopes),
            )
        )
    print()
    print("{} targets across {} families. Run `skillbridge sync --help` for usage.".format(
        len(registry.all()), len({t.kind for t in registry.all()})))
    return 0


def cmd_init(args) -> int:
    root = Path(args.root or os.getcwd())
    try:
        target = new_skill(args.name, root)
    except (FileExistsError, ValueError) as exc:
        print("error: {}".format(exc))
        return 1
    print("created {}".format(target))
    print("edit it, then run: skillbridge sync --root {}".format(root))
    return 0


def cmd_check(args) -> int:
    root = Path(args.root or os.getcwd())
    skills = discover_skills(root)
    if not skills:
        print("no skills found in {}/skills".format(root))
        return 1
    failures = 0
    for path in sorted((root / "skills").glob("*/SKILL.md")):
        try:
            load_skill(path)
            print("ok  {}".format(path.relative_to(root)))
        except ValueError as exc:
            failures += 1
            print("ERR {}: {}".format(path.relative_to(root), exc))
    print()
    if failures:
        print("{} skill(s) failed validation".format(failures))
        return 1
    print("{} skill(s) valid".format(len(skills)))
    return 0


def cmd_sync(args) -> int:
    root = Path(args.root or os.getcwd())
    skills = discover_skills(root)
    if not skills:
        print("no skills found in {}/skills".format(root))
        print("create one with: skillbridge init <name> --root {}".format(root))
        return 1
    registry = build_registry()
    targets = _select_targets(registry, args.agents)
    scopes = _parse_scope(args.scope)
    writes = plan_sync(skills, targets, scopes, project_root=root)
    lines = apply_writes(writes, dry_run=args.dry_run)
    for line in lines:
        print(line)
    print()
    print("{} skill(s) -> {} target(s) -> {} file operation(s){}".format(
        len(skills), len(targets), len(writes),
        " (dry run, nothing written)" if args.dry_run else "",
    ))
    if args.report:
        print()
        print("Loss-aware mapping report (canonical fields carried / dropped):")
        for target in targets:
            for skill in skills:
                print("  {:<30} {:<24} {}".format(target.id, skill.name, target.report(skill)))
        print()
        print("Note: 'body' is always carried; 'drops' mean the field does not exist")
        print("in that agent's native format and is intentionally left out.")
    return 0


def cmd_clean(args) -> int:
    root = Path(args.root or os.getcwd())
    skills = discover_skills(root)
    keep = [s.name for s in skills]
    registry = build_registry()
    targets = _select_targets(registry, args.agents)
    scopes = _parse_scope(args.scope)
    changed = 0
    seen = set()
    for target in targets:
        if target.kind != "instructions":
            continue
        for scope in scopes:
            if scope not in target.scopes:
                continue
            base = root if scope == "project" else Path(os.path.expanduser("~"))
            rel = None
            # probe with a dummy skill to learn the merged file path
            dummy = Skill(
                name="dummy",
                description="",
                body="",
                frontmatter={},
                source=Path(),
                folder="dummy",
            )
            outs = target.emit(dummy, scope)
            if not outs:
                continue
            path = base / outs[0].rel_path
            if path in seen:
                continue
            seen.add(path)
            if args.dry_run:
                if path.exists():
                    print("[dry-run] would clean stale blocks in {}".format(path))
            else:
                if path.exists():
                    new_text = remove_stale_blocks(path.read_text(encoding="utf-8"), keep)
                    if new_text != path.read_text(encoding="utf-8"):
                        path.write_text(new_text, encoding="utf-8")
                        print("cleaned {}".format(path))
                        changed += 1
    print("done; {} file(s) changed".format(changed))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="skillbridge",
        description="Write one skill. Ship it to every agent.",
    )
    parser.add_argument("--version", action="version", version="skillbridge " + __version__)
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="scaffold a new skill")
    p_init.add_argument("name")
    p_init.add_argument("--root")

    sub.add_parser("list", help="list supported agents/targets")

    p_check = sub.add_parser("check", help="validate skills")
    p_check.add_argument("--root")

    p_sync = sub.add_parser("sync", help="compile skills to agent formats")
    p_sync.add_argument("--agents", help="comma-separated target ids (default: all)")
    p_sync.add_argument("--scope", default="project", help="project and/or user (default: project)")
    p_sync.add_argument("--root", help="project root (default: current directory)")
    p_sync.add_argument("--dry-run", action="store_true", help="print planned writes only")
    p_sync.add_argument("--report", action="store_true", help="print per-target loss-aware mapping report")

    p_clean = sub.add_parser("clean", help="remove blocks of deleted skills")
    p_clean.add_argument("--agents", help="comma-separated target ids (default: all)")
    p_clean.add_argument("--scope", default="project", help="project and/or user (default: project)")
    p_clean.add_argument("--root", help="project root (default: current directory)")
    p_clean.add_argument("--dry-run", action="store_true", help="print planned removals only")

    return parser


def main(argv: List[str] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    handlers = {
        "list": cmd_list,
        "init": cmd_init,
        "check": cmd_check,
        "sync": cmd_sync,
        "clean": cmd_clean,
    }
    return handlers[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
