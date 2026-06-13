import json
import types

from conftest import _load


def test_run_requires_prompt():
    tools = _load("tools", "tools.py")
    out = json.loads(tools.claude_code({"action": "run"}))
    assert out["status"] == "error"
    assert "prompt" in out["error"].lower()


def test_run_delegates_to_runner(monkeypatch):
    tools = _load("tools", "tools.py")
    monkeypatch.setattr(tools, "_runner", lambda: types.SimpleNamespace(
        run=lambda **kw: {"session": "x", "status": "completed", "result": "ok",
                          "tail": "", "attach_hint": "h"},
    ))
    out = json.loads(tools.claude_code({"action": "run", "prompt": "do x"}))
    assert out["status"] == "completed"
    assert out["result"] == "ok"


def test_unknown_action_errors():
    tools = _load("tools", "tools.py")
    out = json.loads(tools.claude_code({"action": "bogus"}))
    assert out["status"] == "error"


def test_handler_never_raises(monkeypatch):
    tools = _load("tools", "tools.py")

    def boom():
        raise RuntimeError("kaboom")

    monkeypatch.setattr(tools, "_runner", boom)
    out = json.loads(tools.claude_code({"action": "list"}))
    assert out["status"] == "error"  # 异常被吞，返回 error JSON
