#!/bin/bash
# 检查 task_plan.md 中的所有阶段是否完成
# 完成返回 0，未完成返回 1
# 供 Stop hook 在结束时检查任务状态

PLAN_FILE="${1:-task_plan.md}"

if [ ! -f "$PLAN_FILE" ]; then
    echo "错误：找不到 $PLAN_FILE"
    echo "没有任务计划文件，无法检查完成状态。"
    exit 1
fi

echo "=== 任务完成检查 ==="
echo ""

# Count phases by status (using -F for fixed string matching)
TOTAL=$(grep -c "### Phase" "$PLAN_FILE" || true)
COMPLETE=$(grep -cF "**Status:** complete" "$PLAN_FILE" || true)
IN_PROGRESS=$(grep -cF "**Status:** in_progress" "$PLAN_FILE" || true)
PENDING=$(grep -cF "**Status:** pending" "$PLAN_FILE" || true)

# Default to 0 if empty
: "${TOTAL:=0}"
: "${COMPLETE:=0}"
: "${IN_PROGRESS:=0}"
: "${PENDING:=0}"

echo "阶段总数：      $TOTAL"
echo "已完成：        $COMPLETE"
echo "进行中：        $IN_PROGRESS"
echo "未开始：        $PENDING"
echo ""

# Check completion
if [ "$COMPLETE" -eq "$TOTAL" ] && [ "$TOTAL" -gt 0 ]; then
    echo "所有阶段均已完成"
    exit 0
else
    echo "任务尚未完成"
    echo ""
    echo "请在所有阶段完成后再结束任务。"
    exit 1
fi
