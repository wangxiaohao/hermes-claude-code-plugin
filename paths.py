"""路径推导与沙箱解析 —— 纯函数，零外部依赖。"""

import os
import secrets

TMUX_SOCKET = "hermes-cc"


def _home() -> str:
    return os.environ.get("HOME", os.path.expanduser("~"))


def tmux_name(session: str) -> str:
    return f"hermes-cc-{session}"


def new_session_name() -> str:
    return secrets.token_hex(3)  # 6 位十六进制，alnum


def _hdir(*parts) -> str:
    return os.path.join(_home(), ".hermes", *parts)


def task_file(session: str) -> str:
    return _hdir("claude-code-tasks", f"{session}.md")


def result_file(session: str) -> str:
    return _hdir("claude-code-results", f"{session}.md")


def clean_settings_file() -> str:
    """禁用 hooks 的干净 settings 文件路径（内容由 runner 写入）。

    避免用户全局 ~/.claude hooks/MCP 干扰无人值守会话；不切 auth（保留订阅）。
    """
    return _hdir("claude-code-clean-settings.json")


def sandbox_cwd(session: str) -> str:
    return _hdir("claude-code-workspaces", session)


def resolve_cwd(session: str, cwd) -> str:
    """传了有效项目目录就用；否则（含传入 $HOME 本身）回退到沙箱并确保存在。"""
    home = os.path.realpath(_home())
    if cwd:
        real = os.path.realpath(os.path.expanduser(cwd))
        if os.path.isdir(real) and real != home:
            return real
    sb = sandbox_cwd(session)
    os.makedirs(sb, exist_ok=True)
    return sb
