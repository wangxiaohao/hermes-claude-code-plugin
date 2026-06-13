import os
from conftest import _load

paths = _load("paths", "paths.py")


def test_session_tmux_name_prefixes():
    assert paths.tmux_name("ab12") == "hermes-cc-ab12"


def test_new_session_name_is_short_and_unique():
    a = paths.new_session_name()
    b = paths.new_session_name()
    assert a != b
    assert a.isalnum() and 4 <= len(a) <= 12


def test_task_and_result_paths(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))
    assert paths.task_file("ab12") == str(tmp_path / ".hermes/claude-code-tasks/ab12.md")
    assert paths.result_file("ab12") == str(tmp_path / ".hermes/claude-code-results/ab12.md")


def test_resolve_cwd_uses_sandbox_when_missing(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))
    got = paths.resolve_cwd("ab12", None)
    assert got == str(tmp_path / ".hermes/claude-code-workspaces/ab12")
    assert os.path.isdir(got)  # 沙箱目录被创建


def test_resolve_cwd_rejects_home_root(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))
    got = paths.resolve_cwd("ab12", str(tmp_path))  # 传入 $HOME 本身
    # 不允许在 $HOME 裸跑 → 回退沙箱
    assert got == str(tmp_path / ".hermes/claude-code-workspaces/ab12")


def test_resolve_cwd_accepts_real_project(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))
    proj = tmp_path / "proj"
    proj.mkdir()
    assert paths.resolve_cwd("ab12", str(proj)) == str(proj)


def test_clean_settings_file_path(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))
    assert paths.clean_settings_file() == str(
        tmp_path / ".hermes/claude-code-clean-settings.json"
    )
