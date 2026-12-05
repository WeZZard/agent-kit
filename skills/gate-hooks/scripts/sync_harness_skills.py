#!/usr/bin/env python3
"""Non-invasive cross-harness skill symlink synchronizer and verifier.

Optionally converges one or more skill repositories (--source-repo) into
~/.agents/skills/* and manages uniform per-skill symlinks into Antigravity,
Claude Code, Pi, OpenCode, and Codex (automatically converting monolithic
whole-directory symlinks and stale copied skill directories into managed
per-skill symlinks). Strictly never reads, writes, or touches ~/CLAUDE.md,
~/AGENTS.md, or global Harness hook/settings files.
"""

from __future__ import annotations

import argparse
import os
import shutil
import sys
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

IGNORED_DIRS = frozenset({"__pycache__"})
IGNORED_FILES = frozenset({".DS_Store"})
IGNORED_SUFFIXES = (".pyc", ".pyo")


def discover_skills(skills_root: Path, only: Optional[Set[str]] = None) -> List[Path]:
    if not skills_root.is_dir():
        return []
    found: List[Path] = []
    for entry in sorted(skills_root.iterdir()):
        if entry.name.startswith("."):
            continue
        if only is not None and entry.name not in only:
            continue
        if entry.is_dir() and (entry / "SKILL.md").is_file():
            found.append(entry)
    return found


def harness_skill_roots(home: Path) -> Dict[str, Path]:
    return {
        "antigravity": home / ".gemini" / "config" / "skills",
        "claude": home / ".claude" / "skills",
        "pi": home / ".pi" / "agent" / "skills",
        "opencode": home / ".config" / "opencode" / "skills",
        "codex": home / ".codex" / "skills",
    }


def _dir_snapshot(root: Path) -> Dict[str, bytes]:
    snap: Dict[str, bytes] = {}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in IGNORED_DIRS)
        base = Path(dirpath)
        for fname in sorted(filenames):
            if fname in IGNORED_FILES or fname.endswith(IGNORED_SUFFIXES):
                continue
            full = base / fname
            snap[full.relative_to(root).as_posix()] = full.read_bytes()
    return snap


def _sync_single_source_skill(
    repo: Path, skill_dir: Path, skills_root: Path, check_only: bool
) -> Tuple[Optional[str], Optional[str]]:
    dst = skills_root / skill_dir.name
    if check_only:
        if not dst.is_dir() or _dir_snapshot(skill_dir) != _dir_snapshot(dst):
            return None, f"source({repo.name}): {dst} is missing or out of sync with {skill_dir}"
        return None, None
    if dst.is_symlink() or dst.is_file():
        dst.unlink()
    elif dst.exists():
        shutil.rmtree(dst)
    ignore = shutil.ignore_patterns("__pycache__", "*.pyc", "*.pyo", ".DS_Store")
    shutil.copytree(skill_dir, dst, ignore=ignore)
    return f"source({repo.name}): synced {skill_dir.name} -> {dst}", None


def converge_source_repos(
    source_repos: List[Path], skills_root: Path, check_only: bool, only: Optional[Set[str]] = None
) -> Tuple[List[str], List[str]]:
    actions: List[str] = []
    errors: List[str] = []
    if not check_only:
        skills_root.mkdir(parents=True, exist_ok=True)
    for repo in source_repos:
        src_skills = repo / "skills"
        if not src_skills.is_dir():
            errors.append(f"source({repo}): missing skills/ directory at {src_skills}")
            continue
        skills = discover_skills(src_skills, only=only)
        if not skills:
            errors.append(f"source({repo}): no matching skills found under {src_skills}")
            continue
        for skill_dir in skills:
            act, err = _sync_single_source_skill(repo, skill_dir, skills_root, check_only)
            if act:
                actions.append(act)
            if err:
                errors.append(err)
    return actions, errors


def _reconcile_skill_link(
    harness: str, target_root: Path, skill_dir: Path, check_only: bool, allow_copied: bool
) -> Tuple[Optional[str], Optional[str]]:
    target_link = target_root / skill_dir.name
    expected = skill_dir.resolve()
    if target_link.exists() or target_link.is_symlink():
        if target_link.is_symlink() and target_link.resolve() == expected and (target_link / "SKILL.md").is_file():
            return None, None
        if target_link.is_symlink():
            if check_only:
                return None, f"{harness}: stale symlink {target_link} -> {os.readlink(target_link)}"
            target_link.unlink()
        elif (target_link / "SKILL.md").is_file():
            if allow_copied:
                return f"{harness}: kept existing copied skill directory {target_link}", None
            if check_only:
                return None, f"{harness}: non-symlink copied skill directory {target_link} must be normalized to symlink"
            shutil.rmtree(target_link)
            rel_target = os.path.relpath(expected, target_root.resolve())
            target_link.symlink_to(rel_target)
            return f"{harness}: normalized copied skill directory {target_link} -> {rel_target}", None
        else:
            return None, f"{harness}: non-skill path blocks {target_link}"

    if check_only:
        return None, f"{harness}: missing skill link {target_link} -> {expected}"
    rel_target = os.path.relpath(expected, target_root.resolve())
    target_link.symlink_to(rel_target)
    return f"{harness}: linked {skill_dir.name} -> {rel_target}", None


def sync_or_check(
    skills_root: Path, home: Path, check_only: bool, only: Optional[Set[str]] = None, allow_copied: bool = False
) -> Tuple[List[str], List[str]]:
    skills = discover_skills(skills_root, only=only)
    if not skills:
        return [], [f"No matching skills with SKILL.md found under {skills_root}"]
    actions: List[str] = []
    errors: List[str] = []
    for harness, target_root in harness_skill_roots(home).items():
        if target_root.is_symlink():
            if check_only:
                errors.append(f"{harness}: whole-directory symlink {target_root} must be normalized to per-skill symlinks")
                continue
            target_root.unlink()
            target_root.mkdir(parents=True, exist_ok=True)
            actions.append(f"{harness}: converted whole-directory symlink {target_root} to managed per-skill directory")
        elif not check_only:
            target_root.mkdir(parents=True, exist_ok=True)
        elif not target_root.is_dir():
            errors.append(f"{harness}: missing skills directory {target_root}")
            continue
        for skill_dir in skills:
            act, err = _reconcile_skill_link(harness, target_root, skill_dir, check_only, allow_copied)
            if act:
                actions.append(act)
            if err:
                errors.append(err)
    return actions, errors


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Sync or check uniform per-skill symlinks across Antigravity, Claude Code, Pi, OpenCode, and Codex."
    )
    parser.add_argument("--home", default=str(Path.home()), help="Operator home directory (default: ~).")
    parser.add_argument("--skills-root", default=None, help="Canonical skills root (default: <home>/.agents/skills).")
    parser.add_argument(
        "--source-repo", action="append", default=[], help="Optional skill repository to converge into skills root (repeatable)."
    )
    parser.add_argument("--only", default="", help="Optional comma-separated skill names to selectively mount.")
    parser.add_argument("--allow-copied", action="store_true", help="Permit non-symlink copied skill directories.")
    parser.add_argument("--check", action="store_true", help="Read-only check; exit non-zero on drift.")
    ns = parser.parse_args()

    home = Path(ns.home).expanduser().resolve()
    skills_root = Path(ns.skills_root).expanduser().resolve() if ns.skills_root else (home / ".agents" / "skills")
    only = {s.strip() for s in ns.only.split(",") if s.strip()} or None
    source_repos = [Path(p).expanduser().resolve() for p in ns.source_repo]

    actions: List[str] = []
    errors: List[str] = []
    if source_repos:
        src_act, src_err = converge_source_repos(source_repos, skills_root, check_only=ns.check, only=only)
        actions.extend(src_act)
        errors.extend(src_err)

    link_act, link_err = sync_or_check(skills_root, home, check_only=ns.check, only=only, allow_copied=ns.allow_copied)
    actions.extend(link_act)
    errors.extend(link_err)

    for msg in actions:
        print(f"OK: {msg}")
    if errors:
        for err in errors:
            print(f"FAIL: {err}", file=sys.stderr)
        return 1
    mode = "check" if ns.check else "sync"
    print(f"PASS: cross-harness skill {mode} succeeded across 5 harnesses ({skills_root})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
