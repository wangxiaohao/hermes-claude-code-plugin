# claude-code — hermes 插件

让 hermes 的 LLM 通过 **tmux** 无人值守驱动真实的 **Claude Code CLI** 执行开发任务并取回结果，人类可随时 `tmux attach` 旁观/接管。

## 是什么

给 hermes 加一个 `claude_code` 工具：

- **`action=run`**：在 tmux 会话里起一个 claude code，发任务 → 自动跳过 trust 确认 → 禁用全局 hooks 干扰 → 检测完成 → 读回结果
- 会话**按名复用**（多轮累积上下文），可 `list` / `peek` / `kill`
- 人类随时 `tmux -L hermes-cc attach -t hermes-cc-<session>` 旁观或手动接管

## 前提

- `tmux`（`brew install tmux` / `apt install tmux`）
- **Claude Code CLI**（`claude` 或 `claude-stable` 在 PATH；或设 `CLAUDE_CODE_BIN` 环境变量指向它）
- `hermes`

## 安装

```bash
git clone <this-repo> claude-code
cd claude-code
./install.sh            # 安装到默认 profile
./install.sh zyq        # 安装到指定 profile
```

然后按提示启用：

```bash
hermes plugins enable claude-code
# 在 ~/.hermes/config.yaml 的 toolsets: 列表加一行   - claude_code
# 重启 hermes 会话 / gateway 生效
```

> 验证工具是否暴露给 LLM：开一个新 hermes 会话，让它「用 claude_code 在 /tmp/cc-test 创建 hello.py 打印 hi」。

## 用法（在 hermes 里对 LLM 说）

- 「用 claude_code 在 `/path` 创建 X，完成告诉我结果」
- 多轮复用：「用同一个 session `<名>` 继续 …」
- 管理：`list`（列会话）/ `peek`（看画面）/ `kill`（关会话）

## 配置（环境变量）

| 变量 | 说明 |
|---|---|
| `CLAUDE_CODE_BIN` | claude 二进制路径（默认自动查找 `claude-stable` → `claude`）|

## 工作原理

- 任务经 **task 文件**传递，`send-keys` 只发固定单行指令（绕开多行/特殊字符转义）
- 启动加 `--settings {disableAllHooks:true}` **禁用全局 hooks**（claude-mem 等会注入输入/卡死）；**保留订阅 auth**（不像 `--bare` 切成 API 计费）
- **完成检测**：约定落盘 result 文件（强信号）+ pane 忙闲（`esc to interrupt`）稳定检测（兜底）
- 独立 tmux socket `hermes-cc`，与日常 tmux 隔离
- 结果落盘 `~/.hermes/claude-code-results/<session>.md`（不污染被委派的项目）
- 默认沙箱 cwd `~/.hermes/claude-code-workspaces/<session>`（不传 `cwd` 时；绝不在 `$HOME` 裸跑）

## ⚠️ 安全

本工具用 `--dangerously-skip-permissions` 运行 claude code —— 它能在你机器上**跑任意命令、读写任意文件**（claude 自带 Bash 工具，能逃出沙箱目录）。

**面向外部的 profile（如微信 bot）务必配用户白名单 / pairing**，只允许你信任的人触发。

## 测试

```bash
cd tests && python -m pytest -v                # 单元(默认跑)
cd tests && python -m pytest -m integration -v # 集成(需 tmux)
```

> 注：测试必须从 `tests/` 目录内运行（插件根有 `__init__.py`，从根目录跑 pytest 会把根当 Package 导致 collection 失败）。
