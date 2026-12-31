import subprocess

import pytest

import fetch_2023


def test_guard_needs_the_tag_and_unchanged_files(tmp_path, monkeypatch):
    def git(*args):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "commit.gpgsign=false",
                        "-c", "tag.gpgsign=false", *args], cwd=tmp_path, check=True, capture_output=True)

    monkeypatch.setattr(fetch_2023, "ROOT", tmp_path)
    monkeypatch.setattr(fetch_2023, "FROZEN", ["score.txt"])
    frozen = tmp_path / "score.txt"
    frozen.write_text("frozen")
    git("init")
    git("add", ".")
    git("commit", "-m", "score")
    with pytest.raises(SystemExit, match="tag is missing"):
        fetch_2023.check_frozen()

    git("tag", "score-frozen")
    fetch_2023.check_frozen()

    frozen.write_text("changed")
    with pytest.raises(SystemExit, match="differs"):
        fetch_2023.check_frozen()
