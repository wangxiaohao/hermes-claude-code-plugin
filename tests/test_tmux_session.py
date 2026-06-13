import shutil
import time

import pytest
from conftest import _load

ts = _load("tmux_session", "tmux_session.py")

pytestmark = pytest.mark.integration

requires_tmux = pytest.mark.skipif(shutil.which("tmux") is None, reason="tmux not installed")


@requires_tmux
def test_session_lifecycle(tmp_path):
    name = "pytest-cc-life"
    ts.kill(name)  # 清理可能的残留
    assert ts.exists(name) is False

    # 启动一个会一直读 stdin 的会话（cat：把输入回显，模拟交互程序）
    ts.new_session(name, str(tmp_path), "cat")
    time.sleep(0.5)
    assert ts.exists(name) is True
    assert name in ts.list_sessions()

    ts.send(name, "hello-from-test")
    time.sleep(0.5)
    pane = ts.capture(name)
    assert "hello-from-test" in pane

    ts.kill(name)
    time.sleep(0.3)
    assert ts.exists(name) is False


@requires_tmux
def test_send_key_sends_raw_keys(tmp_path):
    name = "pytest-cc-key"
    ts.kill(name)
    ts.new_session(name, str(tmp_path), "cat")
    time.sleep(0.5)
    ts.send_key(name, "xyz")  # 裸键序列(非 literal)，cat 回显
    time.sleep(0.5)
    assert "xyz" in ts.capture(name)
    ts.kill(name)
