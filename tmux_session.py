"""tmux 薄封装 —— 全部走独立 socket `hermes-cc`，与用户日常 tmux 隔离。

send() 用 `-l`（literal）发送文本，再单独发一次 Enter，避免特殊字符被解释。
"""

import subprocess

SOCKET = "hermes-cc"


def _tmux(*args, timeout=10):
    return subprocess.run(
        ["tmux", "-L", SOCKET, *args],
        capture_output=True, text=True, timeout=timeout,
    )


def exists(name: str) -> bool:
    return _tmux("has-session", "-t", name).returncode == 0


def new_session(name: str, cwd: str, command: str) -> None:
    # -d 后台；-s 名称；-c 工作目录；最后是要执行的命令字符串
    _tmux("new-session", "-d", "-s", name, "-c", cwd, command)


def send(name: str, text: str) -> None:
    _tmux("send-keys", "-t", name, "-l", text)  # literal 文本
    _tmux("send-keys", "-t", name, "Enter")      # 单独回车提交


def send_key(name: str, key: str) -> None:
    _tmux("send-keys", "-t", name, key)  # 发送键名(如 Enter/Up)，非 literal


def capture(name: str) -> str:
    return _tmux("capture-pane", "-p", "-t", name).stdout


def list_sessions():
    r = _tmux("list-sessions", "-F", "#{session_name}")
    if r.returncode != 0:
        return []
    return [ln for ln in r.stdout.splitlines() if ln.strip()]


def kill(name: str) -> None:
    _tmux("kill-session", "-t", name)
