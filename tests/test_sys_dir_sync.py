import json

from sys_dir_sync import plan_sync, sync_directories
from sys_dir_sync.cli import main


def make_tree(base, files):
    for rel, content in files.items():
        path = base / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")


def test_plan_and_sync(tmp_path):
    src, dst = tmp_path / "src", tmp_path / "dst"
    make_tree(src, {"a.txt": "new", "b.txt": "same", "sub/c.txt": "nested"})
    make_tree(dst, {"a.txt": "old", "b.txt": "same", "stale.txt": "x"})
    plan = plan_sync(src, dst, delete=True)
    assert plan["copy"] == ["a.txt", "sub/c.txt"]
    assert plan["delete"] == ["stale.txt"]
    sync_directories(src, dst, delete=True)
    assert (dst / "a.txt").read_text() == "new"
    assert not (dst / "stale.txt").exists()


def test_dry_run_and_ignore(tmp_path):
    src, dst = tmp_path / "src", tmp_path / "dst"
    make_tree(src, {"a.txt": "x", "skip.log": "y"})
    dst.mkdir()
    result = sync_directories(src, dst, ignore=["*.log"], dry_run=True)
    assert result["copy"] == ["a.txt"]
    assert result["dry_run"] is True
    assert not (dst / "a.txt").exists()


def test_cli(capsys):
    assert main(["--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["copied"] == ["a.txt"]
