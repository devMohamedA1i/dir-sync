# sys-dir-sync

Fast content-hash one-way directory synchronizer with dry-run planning, ignore globs, and optional deletions. A Python package for systems utilities, schedulers, and process management that runs locally, with a test suite designed to pass completely offline.

## Problem

Copy-everything sync is slow and blind. SHA-256 indexes of both trees decide copies precisely; plans can be previewed dry-run before anything moves.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Demo sync with delete:

```bash
sys-dir-sync --json
```

3. Real sync:

```bash
sys-dir-sync ./src ./backup --ignore "*.log" --dry-run --json
```

## Architecture

Both trees hash to `{relpath: sha256}` honoring ignore patterns; copy = missing/changed, delete = extras (opt-in), unchanged = identical hashes. Dry-run returns the plan without touching disk.

## Usage

```python
from sys_dir_sync import sync_directories

result = sync_directories("./src", "./backup", ignore=["*.tmp"], delete=True)
print(result["copied"])
```

CLI flags: positional `source target`, repeatable `--ignore`, `--delete`, `--dry-run`, and `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
