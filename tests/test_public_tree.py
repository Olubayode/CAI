import shutil
import subprocess
import sys
from pathlib import Path


def test_public_tree_rejects_force_added_ignored_paths(tmp_path):
    repository = Path(__file__).resolve().parents[1]
    script = Path("scripts/check_public_tree.py")
    (tmp_path / script.parent).mkdir()
    shutil.copyfile(repository / script, tmp_path / script)
    shutil.copyfile(repository / ".gitignore", tmp_path / ".gitignore")
    subprocess.run(["git", "init", "--quiet"], cwd=tmp_path, check=True)

    (tmp_path / "data").mkdir()
    (tmp_path / "data/README.md").write_text("Storage guidance.", encoding="utf-8")
    subprocess.run(["git", "add", "data/README.md"], cwd=tmp_path, check=True)

    fake_media = "synthetic clip.MOV"
    (tmp_path / fake_media).touch()
    command = [sys.executable, script]
    subprocess.run(command, cwd=tmp_path, check=True)

    subprocess.run(["git", "add", "--force", fake_media], cwd=tmp_path, check=True)
    rejected = subprocess.run(command, cwd=tmp_path, capture_output=True, text=True)
    assert rejected.returncode == 1
    assert "1 ignored path" in rejected.stderr
    assert fake_media not in rejected.stderr
