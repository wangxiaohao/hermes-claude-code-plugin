import shutil
import sys
import textwrap
import time
from pathlib import Path

import pytest
from conftest import _load

runner = _load("runner", "runner.py")

pytestmark = pytest.mark.integration
requires_tmux = pytest.mark.skipif(shutil.which("tmux") is None, reason="tmux not installed")


@requires_tmux
def test_run_collects_result_from_file(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))

    # fake claude：一个 python 脚本，读到任意一行输入后，
    # 读取 task 文件、把 "DONE:<task首行>" 写进 result 文件，然后保持运行。
    fake = tmp_path / "fakeclaude.py"
    fake.write_text(textwrap.dedent(f"""
        import sys, re, time
        print("fake-ready", flush=True)  # 让 runner._wait_ready 立即看到非空 pane
        line = sys.stdin.readline()      # 读 runner 发来的单行指令
        # 从指令里解析 task/result 路径（runner 用绝对路径，正则抓 .md）
        m = re.findall(r'(\\S+\\.md)', line)
        task_path, result_path = m[0], m[1]
        task = open(task_path).read().splitlines()[0]
        with open(result_path, 'w') as f:
            f.write('DONE:' + task)
        # 保持会话存活，模拟 claude 答完后回到空闲
        time.sleep(30)
    """))

    launch = f"{sys.executable} {fake}"
    res = runner.run(
        prompt="implement foo",
        session=None,
        cwd=str(tmp_path),
        timeout=15,
        launch_command=launch,
        poll_interval=0.5,
        stable_rounds=2,
        ready_timeout=5,
    )
    assert res["status"] == "completed"
    assert res["result"].strip() == "DONE:implement foo"
    assert res["session"]
    # 清理
    _load("tmux_session", "tmux_session.py").kill("hermes-cc-" + res["session"])
