#!/bin/sh
# 同步 findings.md 中的“开发者信号”到 developer_preferences.md
# 用法：./sync-preferences.sh [project-path]

set -e

PROJECT_PATH="${1:-$(pwd)}"
SCRIPT_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
SCRIPT_PATH="$SCRIPT_DIR/sync-preferences.py"

if command -v python3 >/dev/null 2>&1; then
  python3 "$SCRIPT_PATH" "$PROJECT_PATH"
  exit $?
fi

if command -v python >/dev/null 2>&1; then
  python "$SCRIPT_PATH" "$PROJECT_PATH"
  exit $?
fi

echo "未找到可用的 Python 运行环境（python3 或 python）。" >&2
exit 1
