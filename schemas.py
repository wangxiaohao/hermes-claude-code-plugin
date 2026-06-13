"""Tool schema — what the LLM sees (description 决定 LLM 何时调用本工具)。"""

CLAUDE_CODE = {
    "name": "claude_code",
    "description": (
        "Delegate a software-engineering task to a REAL claude code instance running "
        "in a tmux session (autonomous, --dangerously-skip-permissions). Best for "
        "multi-step coding, refactoring, or debugging in a project directory.\n"
        "- action='run' with a 'prompt' to execute a task; pass 'cwd' to point at the "
        "project (defaults to a hermes sandbox). Returns status + result.\n"
        "- Reuse the returned 'session' on a later call to continue the SAME claude "
        "with accumulated context (multi-turn).\n"
        "- status='waiting_input' means claude asked a clarifying question (see 'tail'); "
        "call again with the SAME session and a 'prompt' that answers it.\n"
        "- status='timeout' means it's still working; you can peek or run again.\n"
        "- action='list' lists sessions; 'peek' captures the pane without sending; "
        "'kill' ends a session.\n"
        "A human can watch or take over any session via the returned 'attach_hint'."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "action": {
                "type": "string",
                "enum": ["run", "list", "peek", "kill"],
                "description": "run=send task & wait; list=list sessions; peek=capture pane only; kill=end session",
            },
            "prompt": {"type": "string", "description": "Task for claude code (required when action=run)"},
            "session": {"type": "string", "description": "Session name to reuse/continue; omit to create a new one"},
            "cwd": {"type": "string", "description": "Working dir for a new session; defaults to a hermes sandbox"},
            "timeout": {"type": "integer", "description": "Max seconds to wait for completion (default 600)"},
        },
        "required": ["action"],
    },
}
