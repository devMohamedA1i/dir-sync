"""CLI for sys-dir-sync."""

from __future__ import annotations

import argparse
import json
import tempfile
from pathlib import Path

from . import __version__
from .core import sync_directories


def build_parser():
    p = argparse.ArgumentParser(prog="sys-dir-sync", description="Directory synchronizer demo.")
    p.add_argument("source", nargs="?", default=None)
    p.add_argument("target", nargs="?", default=None)
    p.add_argument("--ignore", action="append", default=[])
    p.add_argument("--delete", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    if args.source and args.target:
        result = sync_directories(
            args.source, args.target, ignore=args.ignore, delete=args.delete, dry_run=args.dry_run
        )
    else:
        base = Path(tempfile.mkdtemp(prefix="dirsync-demo-"))
        src, dst = base / "src", base / "dst"
        src.mkdir()
        dst.mkdir()
        (src / "a.txt").write_text("hello")
        (dst / "old.txt").write_text("stale")
        result = sync_directories(src, dst, delete=True)
    print(json.dumps(result, indent=2) if args.json else result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
