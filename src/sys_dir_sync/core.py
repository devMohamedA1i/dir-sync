"""Content-hash one-way directory synchronizer with dry-run and ignore globs."""

from __future__ import annotations

import fnmatch
import hashlib
import shutil
from pathlib import Path


def _ignored(rel, patterns):
    rel_posix = rel.as_posix()
    return any(
        fnmatch.fnmatch(rel_posix, p) or fnmatch.fnmatch(rel_posix, f"*/{p}")
        for p in patterns or []
    )


def _index(root, ignore):
    root = Path(root)
    index = {}
    if not root.exists():
        return index
    for path in sorted(root.rglob("*")):
        if path.is_dir():
            continue
        rel = path.relative_to(root)
        if _ignored(rel, ignore):
            continue
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        index[rel.as_posix()] = digest
    return index


def plan_sync(source, target, ignore=(), delete=False):
    src = _index(source, ignore)
    dst = _index(target, ignore)
    copy = sorted(p for p in src if dst.get(p) != src[p])
    delete_list = sorted(set(dst) - set(src)) if delete else []
    unchanged = sorted(p for p in src if dst.get(p) == src[p])
    return {
        "copy": copy,
        "delete": delete_list,
        "unchanged": unchanged,
        "source_files": len(src),
        "target_files": len(dst),
    }


def sync_directories(source, target, ignore=(), delete=False, dry_run=False):
    plan = plan_sync(source, target, ignore=ignore, delete=delete)
    if dry_run:
        return {**plan, "dry_run": True, "copied": [], "deleted": []}
    source_path, target_path = Path(source), Path(target)
    copied = []
    for rel in plan["copy"]:
        dest = target_path / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source_path / rel, dest)
        copied.append(rel)
    deleted = []
    for rel in plan["delete"]:
        (target_path / rel).unlink(missing_ok=True)
        deleted.append(rel)
    return {**plan, "dry_run": False, "copied": copied, "deleted": deleted}
