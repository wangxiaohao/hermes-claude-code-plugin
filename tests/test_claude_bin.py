from conftest import _load

runner = _load("runner", "runner.py")


def test_find_claude_bin_prefers_env(monkeypatch, tmp_path):
    fake = tmp_path / "myclaude"
    fake.write_text("#!/bin/sh\n")
    monkeypatch.setenv("CLAUDE_CODE_BIN", str(fake))
    assert runner._find_claude_bin() == str(fake)


def test_find_claude_bin_ignores_missing_env(monkeypatch, tmp_path):
    # 指向不存在的路径 → 应忽略 env，回退到 which/fallback（非空字符串）
    monkeypatch.setenv("CLAUDE_CODE_BIN", str(tmp_path / "nope"))
    result = runner._find_claude_bin()
    assert isinstance(result, str) and result and result != str(tmp_path / "nope")


def test_find_claude_bin_returns_string(monkeypatch):
    monkeypatch.delenv("CLAUDE_CODE_BIN", raising=False)
    result = runner._find_claude_bin()
    assert isinstance(result, str) and result  # which 命中或 fallback，总是非空
