"""pane 文本解析 —— 纯函数，零外部依赖。

claude code TUI 在干活时底部出现 BUSY_MARKERS 之一；答完回到空闲输入框。
已端到端校准(2026-06-13)：禁用 hooks 后，干活时底部稳定显示 "esc to interrupt"，
空闲时为 "← for agents"。
"""

import re

_ANSI_RE = re.compile(r"\x1b\[[0-9;?]*[a-zA-Z]")

# 已用真实 claude TUI 校准：禁 hooks 后干活态稳定显示 "esc to interrupt"
BUSY_MARKERS = (
    "esc to interrupt",
    "esc to cancel",
)


def strip_ansi(text: str) -> str:
    return _ANSI_RE.sub("", text)


def is_busy(pane_text: str) -> bool:
    low = strip_ansi(pane_text).lower()
    return any(m in low for m in BUSY_MARKERS)


def last_nonempty_lines(text: str, n: int):
    lines = [ln.strip() for ln in strip_ansi(text).splitlines()]
    nonempty = [ln for ln in lines if ln]
    return nonempty[-n:]


def looks_like_question(text: str) -> bool:
    tail = strip_ansi(text).strip()
    return tail.endswith("?") or tail.endswith("？")
