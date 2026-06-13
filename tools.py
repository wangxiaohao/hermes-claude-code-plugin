"""claude_code 工具 handler —— 解析 action，委派给 runner，永不 raise。"""

import importlib.util
import json
from pathlib import Path


def _runner():
    """运行时按文件加载同目录 runner.py（插件非常规包）。"""
    p = Path(__file__).resolve().parent / "runner.py"
    spec = importlib.util.spec_from_file_location("cc_runner", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def claude_code(args: dict, **kwargs) -> str:
    try:
        action = (args or {}).get("action", "run")
        r = _runner()

        if action == "run":
            prompt = (args.get("prompt") or "").strip()
            if not prompt:
                return json.dumps({"status": "error", "error": "prompt is required for action=run"})
            res = r.run(
                prompt=prompt,
                session=args.get("session"),
                cwd=args.get("cwd"),
                timeout=int(args.get("timeout", 600)),
            )
            return json.dumps(res, ensure_ascii=False)

        if action == "list":
            return json.dumps({"status": "ok", "sessions": r.list_sessions()}, ensure_ascii=False)

        if action == "peek":
            session = args.get("session")
            if not session:
                return json.dumps({"status": "error", "error": "session is required for action=peek"})
            return json.dumps(r.peek(session), ensure_ascii=False)

        if action == "kill":
            session = args.get("session")
            if not session:
                return json.dumps({"status": "error", "error": "session is required for action=kill"})
            return json.dumps(r.kill(session), ensure_ascii=False)

        return json.dumps({"status": "error", "error": f"unknown action: {action}"})
    except Exception as e:  # 永不 raise
        return json.dumps({"status": "error", "error": f"{type(e).__name__}: {e}"})
