"""skillbridge CLI: write one skill, ship it to every agent.

Usage:
    skillbridge init <name>              scaffold skills/<name>/SKILL.md
    skillbridge list                     list supported agents/targets
    skillbridge check                    validate all skills in ./skills
    skillbridge sync [options]           compile skills/ to agent formats
    skillbridge clean [options]          remove files of deleted skills

sync options:
    --agents a,b,c   only these target ids (default: all)
    --scope s        project and/or user (default: project)
    --root PATH      project root (default: current directory)
    --force          overwrite foreign/user-modified files
    --check          exit 1 if the tree is out of sync (CI mode)
    --dry-run        print planned writes, write nothing
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path
from typing import List

from . import __version__
from .frontmatter import FrontmatterError
from .manifest import Manifest, digest_bytes
from .merge import MergeError, remove_stale_blocks
from .model import Skill, discover_skills_with_errors, load_skill, new_skill
from .sync import (
    DuplicateTargetError,
    apply_writes,
    check_writes,
    plan_sync,
)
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


def _manifests(scopes: List[str], root: Path) -> dict:
    home = Path(os.path.expanduser("~"))
    manifests = {}
    for scope in scopes:
        base = root if scope == "project" else home
        manifests[scope] = Manifest(base / ".skillbridge" / "manifest.json")
    return manifests


def cmd_list(_args) -> int:
    registry = build_registry()
    print("skillbridge {} — supported agents/targets".format(__version__))
    print()
    print("{:<24} {:<46} {:<14} {}".format("TARGET", "AGENT", "KIND", "SCOPES"))
    for target in registry.all():
        print(
            "{:<24} {:<46} {:<14} {}".format(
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
        print("error: {}".format(exc), file=sys.stderr)
        return 1
    print("created {}".format(target))
    print("edit it, then run: skillbridge sync --root {}".format(root))
    return 0


def cmd_check(args) -> int:
    root = Path(args.root or os.getcwd())
    skills_dir = root / "skills"
    paths = sorted(skills_dir.glob("*/SKILL.md")) if skills_dir.is_dir() else []
    if not paths:
        print("no skills found in {}/skills".format(root))
        return 1
    failures = 0
    valid = 0
    for path in paths:
        try:
            skill = load_skill(path)
            valid += 1
            print("ok  {} ({})".format(path.relative_to(root), skill.name))
            sidecars = _sidecar_files(skill)
            if sidecars:
                print(
                    "    warn: sidecar files ({}) are copied only to skill-dir "
                    "targets; rules/instructions targets drop them".format(
                        ", ".join(sidecars[:3]) + ("..." if len(sidecars) > 3 else "")
                    )
                )
        except ValueError as exc:
            failures += 1
            print("ERR {}: {}".format(path.relative_to(root), exc))
    print()
    if failures:
        print("{} skill(s) failed validation".format(failures))
        return 1
    print("{} skill(s) valid".format(valid))
    return 0


def _sidecar_files(skill: Skill) -> List[str]:
    folder = skill.source.parent
    found = []
    if not folder.is_dir():
        return found
    for p in sorted(folder.rglob("*")):
        if p.is_file() and p.name != "SKILL.md":
            found.append(p.relative_to(folder).as_posix())
    return found


def cmd_sync(args) -> int:
    root = Path(args.root or os.getcwd())
    skills, errors = discover_skills_with_errors(root)
    if errors:
        for error in errors:
            print("error: {} (skipped)".format(error), file=sys.stderr)
    if not skills:
        print("no valid skills found in {}/skills".format(root))
        print("create one with: skillbridge init <name> --root {}".format(root))
        return 1
    registry = build_registry()
    targets = _select_targets(registry, args.agents)
    scopes = _parse_scope(args.scope)
    writes = plan_sync(skills, targets, scopes, project_root=root)

    if args.check:
        drift = check_writes(writes)
        if drift:
            print("{} file(s) out of sync:".format(len(drift)))
            for line in drift:
                print("  {}".format(line))
            print("run: skillbridge sync{}".format(" --root " + str(root) if args.root else ""))
            return 1
        print("up to date ({} file(s))".format(len(writes)))
        return 0

    manifests = _manifests(scopes, root)
    lines, conflicts, changed = apply_writes(
        writes, manifests, force=args.force, dry_run=args.dry_run
    )
    for line in lines:
        print(line)
    print()
    print("{} skill(s) -> {} target(s) -> {} file operation(s){}".format(
        len(skills), len(targets), len(writes),
        " (dry run, nothing written)" if args.dry_run else "",
    ))
    if conflicts:
        print(
            "{} conflict(s): refusing to overwrite foreign or user-modified files; "
            "re-run with --force to overwrite".format(conflicts),
            file=sys.stderr,
        )
    if args.report:
        print()
        print("Loss-aware mapping report (canonical fields carried / dropped):")
        for target in targets:
            for skill in skills:
                print("  {:<30} {:<24} {}".format(target.id, skill.name, target.report(skill)))
        print()
        print("Note: 'body' is always carried; 'drops' mean the field does not exist")
        print("in that agent's native format and is intentionally left out.")
    return 1 if (conflicts or errors) else 0


def cmd_clean(args) -> int:
    root = Path(args.root or os.getcwd())
    skills, _errors = discover_skills_with_errors(root)
    keep = [s.name for s in skills]
    keep_folders = {p.parent.name for p in (root / "skills").glob("*/SKILL.md")} if (root / "skills").is_dir() else set()
    scopes = _parse_scope(args.scope)
    home = Path(os.path.expanduser("~"))
    changed = 0
    conflicts = 0

    for scope in scopes:
        base = root if scope == "project" else home
        manifest = Manifest(base / ".skillbridge" / "manifest.json")
        for rel, entry in manifest.entries():
            if entry.get("merge"):
                continue  # merged files are handled by marker stripping below
            entry_skills = entry.get("skills") or []
            if all(s in keep_folders for s in entry_skills) and entry_skills:
                continue  # all owning skills still exist
            path = base / rel
            if not path.exists():
                manifest.remove(rel)
                continue
            if digest_bytes(path.read_bytes()) != entry.get("sha256"):
                if args.force:
                    pass
                else:
                    print(
                        "[conflict] {} was modified after skillbridge wrote it "
                        "(use --force to delete)".format(path),
                        file=sys.stderr,
                    )
                    conflicts += 1
                    continue
            if args.dry_run:
                print("[dry-run] would delete {}".format(path))
                continue
            path.unlink()
            manifest.remove(rel)
            _prune_empty_dirs(path.parent, base)
            print("deleted {}".format(path))
            changed += 1
        manifest.save()

    # Merged files: strip stale marker blocks (probe targets for paths).
    registry = build_registry()
    targets = _select_targets(registry, args.agents)
    seen = set()
    for target in targets:
        if target.kind != "instructions":
            continue
        for scope in scopes:
            if scope not in target.scopes:
                continue
            base = root if scope == "project" else home
            dummy = Skill(
                name="dummy", description="", body="", frontmatter={},
                source=Path(), folder="dummy",
            )
            outs = target.emit(dummy, scope)
            if not outs:
                continue
            path = base / outs[0].rel_path
            if path in seen:
                continue
            seen.add(path)
            if not path.exists():
                continue
            if args.dry_run:
                print("[dry-run] would clean stale blocks in {}".format(path))
                continue
            new_text = remove_stale_blocks(path.read_text(encoding="utf-8"), keep)
            if new_text != path.read_text(encoding="utf-8"):
                path.write_text(new_text, encoding="utf-8")
                print("cleaned {}".format(path))
                changed += 1
    print("done; {} file(s) changed".format(changed))
    return 1 if conflicts else 0


def _prune_empty_dirs(start: Path, stop: Path) -> None:
    """Remove empty parent dirs up to (not including) ``stop``."""
    current = start
    while current != stop and current != current.parent and not any(current.iterdir()):
        current.rmdir()
        current = current.parent
        if current == stop:
            break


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
    p_sync.add_argument("--force", action="store_true", help="overwrite foreign or user-modified files")
    p_sync.add_argument("--check", action="store_true", help="exit 1 if the tree is out of sync")
    p_sync.add_argument("--dry-run", action="store_true", help="print planned writes only")
    p_sync.add_argument("--report", action="store_true", help="print per-target loss-aware mapping report")

    p_clean = sub.add_parser("clean", help="remove files of deleted skills")
    p_clean.add_argument("--agents", help="comma-separated target ids (default: all)")
    p_clean.add_argument("--scope", default="project", help="project and/or user (default: project)")
    p_clean.add_argument("--root", help="project root (default: current directory)")
    p_clean.add_argument("--force", action="store_true", help="delete user-modified orphan files")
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
    try:
        return handlers[args.command](args)
    except (KeyError, ValueError, FrontmatterError, MergeError, DuplicateTargetError, SystemExit) as exc:
        if isinstance(exc, SystemExit):
            raise
        message = exc.args[0] if exc.args else str(exc)
        print("error: {}".format(message), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
