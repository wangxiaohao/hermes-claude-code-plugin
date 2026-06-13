"""编排：发任务 → 完成检测 → 取结果。依赖 paths/detect/tmux_session。"""

import importlib.util
import json
import os
import shlex
import shutil
import time
from pathlib import Path


def _sib(name):
    """按文件加载同目录兄弟模块（插件非常规包；测试与运行时统一走这条路）。"""
    p = Path(__file__).resolve().parent / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"cc_{name}", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


paths = _sib("paths")
detect = _sib("detect")
tmux_session = _sib("tmux_session")

def _find_claude_bin():
    """定位 claude code 二进制 —— 可移植，不硬编码用户路径。

    顺序：环境变量 CLAUDE_CODE_BIN > PATH 里的 claude-stable > claude > fallback。
    """
    env = os.environ.get("CLAUDE_CODE_BIN")
    if env and os.path.exists(os.path.expanduser(env)):
        return os.path.expanduser(env)
    for name in ("claude-stable", "claude"):
        found = shutil.which(name)
        if found:
            return found
    return os.path.expanduser("~/.local/bin/claude")  # 尽力而为


def _ensure_clean_settings():
    """写/确保一个禁用 hooks 的干净 settings 文件。

    避免用户全局 ~/.claude 的 hooks(claude-mem 等)在嵌套会话里注入输入、
    卡 stop hooks。disableAllHooks 不切 auth —— 保留 Claude Max 订阅。
    """
    path = paths.clean_settings_file()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    Path(path).write_text(json.dumps({"disableAllHooks": True}))
    return path


def _default_launch():
    settings = _ensure_clean_settings()
    return (f"{shlex.quote(_find_claude_bin())} --settings {shlex.quote(settings)} "
            f"--dangerously-skip-permissions")


# claude 首访新目录会弹 "Is this a project you trust?" 确认对话
# "trust this folder" 命中默认选项 "1. Yes, I trust this folder"
_TRUST_MARKERS = ("trust this folder", "do you trust")


def _start_and_ready(tmux_name, ready_timeout, poll_interval):
    """启动后自动跳过 trust 确认对话，等到真正空闲就绪。尽力而为，超时也返回。"""
    deadline = time.time() + ready_timeout
    trusted = False
    while time.time() < deadline:
        time.sleep(poll_interval)
        pane = tmux_session.capture(tmux_name)
        low = pane.lower()
        if any(m in low for m in _TRUST_MARKERS):
            if not trusted:
                tmux_session.send_key(tmux_name, "Enter")  # 默认高亮 "1. Yes"，回车确认
                trusted = True
            continue  # 等 trust 界面消失
        if pane.strip():  # 非 trust 且 TUI 已渲染 = 就绪
            return
    return  # 不阻塞：就绪检测尽力而为


def run(prompt, session=None, cwd=None, timeout=600,
        launch_command=None, poll_interval=2.0, stable_rounds=3, ready_timeout=20):
    session = session or paths.new_session_name()
    tname = paths.tmux_name(session)
    workdir = paths.resolve_cwd(session, cwd)
    task_path = paths.task_file(session)
    result_path = paths.result_file(session)

    os.makedirs(os.path.dirname(task_path), exist_ok=True)
    os.makedirs(os.path.dirname(result_path), exist_ok=True)

    # 清旧结果 + 写任务
    try:
        os.remove(result_path)
    except FileNotFoundError:
        pass
    Path(task_path).write_text(prompt)

    if not tmux_session.exists(tname):
        tmux_session.new_session(tname, workdir, launch_command or _default_launch())
        _start_and_ready(tname, ready_timeout, poll_interval)

    # 固定单行指令：读 task 文件执行，完成后把结果摘要写 result 文件
    instruction = (
        f"Read the task in {task_path} and complete it. "
        f"When fully done, write a concise result summary to {result_path}."
    )
    tmux_session.send(tname, instruction)

    deadline = time.time() + timeout
    prev = None
    stable = 0
    while time.time() < deadline:
        time.sleep(poll_interval)
        pane = tmux_session.capture(tname)
        busy = detect.is_busy(pane)
        result_ready = os.path.exists(result_path)

        if result_ready and not busy:
            return _result(session, tname, "completed", result_path, pane)

        if not busy and pane == prev:
            stable += 1
            if stable >= stable_rounds:
                status = "waiting_input" if detect.looks_like_question(
                    "\n".join(detect.last_nonempty_lines(pane, 3))
                ) else "completed"
                return _result(session, tname, status, result_path, pane)
        else:
            stable = 0
        prev = pane

    return _result(session, tname, "timeout", result_path, tmux_session.capture(tname))


def _result(session, tname, status, result_path, pane):
    result_text = ""
    if os.path.exists(result_path):
        result_text = Path(result_path).read_text()
    if not result_text:
        # 回退：pane 截取（去 ANSI）
        result_text = "\n".join(detect.last_nonempty_lines(pane, 20))
    return {
        "session": session,
        "status": status,
        "result": result_text,
        "tail": "\n".join(detect.last_nonempty_lines(pane, 5)),
        "attach_hint": f"tmux -L {paths.TMUX_SOCKET} attach -t {tname}",
    }


def peek(session):
    tname = paths.tmux_name(session)
    if not tmux_session.exists(tname):
        return {"session": session, "status": "error", "error": "no such session"}
    pane = tmux_session.capture(tname)
    return {"session": session, "status": "ok",
            "tail": "\n".join(detect.last_nonempty_lines(pane, 30)),
            "attach_hint": f"tmux -L {paths.TMUX_SOCKET} attach -t {tname}"}


def list_sessions():
    names = [n for n in tmux_session.list_sessions() if n.startswith("hermes-cc-")]
    return [n[len("hermes-cc-"):] for n in names]


def kill(session):
    tmux_session.kill(paths.tmux_name(session))
    return {"session": session, "status": "killed"}
