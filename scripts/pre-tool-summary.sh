#!/bin/sh
# 在执行关键工具前，输出任务计划与开发者偏好摘要

TASK_PLAN_FILE="${1:-task_plan.md}"
PREFERENCE_FILE="${2:-developer_preferences.md}"

if [ -f "$TASK_PLAN_FILE" ]; then
  head -30 "$TASK_PLAN_FILE"
fi

printf '\n'

if [ -f "$PREFERENCE_FILE" ]; then
  printf '%s\n' '--- developer_preferences.md ---'
  head -30 "$PREFERENCE_FILE"
fi
