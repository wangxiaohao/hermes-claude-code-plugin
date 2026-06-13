#!/usr/bin/env bash
# claude-code hermes 插件安装脚本
# 用法:
#   ./install.sh            安装到默认 profile ($HERMES_HOME 或 ~/.hermes)
#   ./install.sh zyq        安装到指定 profile (~/.hermes/profiles/zyq)
set -euo pipefail

SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROFILE="${1:-}"

# 1) 前提检查
echo "▶ 检查前提..."
command -v tmux >/dev/null 2>&1 || {
  echo "✗ 缺 tmux —— 安装: brew install tmux (macOS) / apt install tmux (Linux)"; exit 1; }
if ! command -v claude-stable >/dev/null 2>&1 && ! command -v claude >/dev/null 2>&1 \
   && [ -z "${CLAUDE_CODE_BIN:-}" ]; then
  echo "✗ 找不到 claude / claude-stable —— 请先安装 Claude Code CLI，"
  echo "   或设环境变量 CLAUDE_CODE_BIN 指向它"; exit 1
fi
echo "  ✓ tmux:   $(command -v tmux)"
echo "  ✓ claude: ${CLAUDE_CODE_BIN:-$(command -v claude-stable || command -v claude)}"
command -v hermes >/dev/null 2>&1 || echo "  ⚠ 未找到 hermes 命令（若用其他方式运行 hermes 可忽略）"

# 2) 目标 hermes 插件目录
if [ -n "$PROFILE" ]; then
  HHOME="$HOME/.hermes/profiles/$PROFILE"
else
  HHOME="${HERMES_HOME:-$HOME/.hermes}"
fi
DEST="$HHOME/plugins/claude-code"
mkdir -p "$HHOME/plugins"

# 3) symlink（源仓库可在任意位置，软链到插件目录；改一处全更新）
if [ "$SRC" = "$DEST" ]; then
  echo "▶ 仓库已位于插件目录，无需链接"
else
  ln -sfn "$SRC" "$DEST"
  echo "▶ 已链接: $DEST -> $SRC"
fi

# 4) 启用提示
echo ""
echo "✓ 安装完成。下一步启用："
if [ -n "$PROFILE" ]; then
  echo "  hermes --profile $PROFILE plugins enable claude-code"
  echo "  然后编辑 $HHOME/config.yaml，在 toolsets: 下加一行   - claude_code"
else
  echo "  hermes plugins enable claude-code"
  echo "  然后编辑 ${HHOME}/config.yaml，在 toolsets: 下加一行   - claude_code"
fi
echo "  重启 hermes 会话 / gateway 生效"
echo ""
echo "⚠ 安全：本工具用 --dangerously-skip-permissions 运行 claude code（能跑任意代码）。"
echo "   面向外部的 profile（如微信 bot）务必配用户白名单/pairing，只允许你信任的人触发。"
