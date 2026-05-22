#!/bin/bash
# 初始化项目规划文件
# 用法：./init-session.sh [project-name]

set -e

PROJECT_NAME="${1:-project}"
DATE=$(date +%Y-%m-%d)

echo "正在初始化规划文件：$PROJECT_NAME"

# 如果不存在，则创建 task_plan.md
if [ ! -f "task_plan.md" ]; then
    cat > task_plan.md << 'EOF'
# 任务计划：[简短描述]

## 目标
[一句话描述最终结果]

## 当前阶段
阶段 1

## 阶段拆分

### 阶段 1：需求与发现
- [ ] 理解用户真实意图
- [ ] 识别限制条件
- [ ] 将开发者偏好记录到 developer_preferences.md
- [ ] 将发现记录到 findings.md
- **Status:** in_progress

### 阶段 2：方案与结构
- [ ] 确定方案
- [ ] 明确改动结构
- **Status:** pending

### 阶段 3：实施
- [ ] 按计划实施
- [ ] 先写文件再执行
- **Status:** pending

### 阶段 4：验证
- [ ] 核对需求是否满足
- [ ] 记录验证结果
- **Status:** pending

### 阶段 5：交付
- [ ] 复核输出结果
- [ ] 向用户交付
- **Status:** pending

## 已做决策
| 决策 | 原因 |
|------|------|

## 遇到的错误
| 错误 | 尝试次数 | 解决方式 |
|------|----------|----------|
EOF
    echo "已创建 task_plan.md"
else
    echo "task_plan.md 已存在，跳过"
fi

# 如果不存在，则创建 findings.md
if [ ! -f "findings.md" ]; then
    cat > findings.md << 'EOF'
# 发现与决策

## 需求拆解
-

## 开发者信号
-

## 调研发现
-

## 技术决策
| 决策 | 原因 |
|------|------|

## 遇到的问题
| 问题 | 解决方式 |
|------|----------|

## 参考资料
-
EOF
    echo "已创建 findings.md"
else
    echo "findings.md 已存在，跳过"
fi

# 如果不存在，则创建 progress.md
if [ ! -f "progress.md" ]; then
    cat > progress.md << EOF
# 进度日志

## 会话：$DATE

### 当前状态
- **Phase:** 1 - 需求与发现
- **Started:** $DATE

### 已执行动作
-

### 偏好记忆更新
-

### 验证结果
| 验证项 | 期望 | 实际结果 | 状态 |
|--------|------|----------|------|

### 错误
| 错误 | 尝试次数 | 解决方式 |
|------|----------|----------|
EOF
    echo "已创建 progress.md"
else
    echo "progress.md 已存在，跳过"
fi

# 如果不存在，则创建 developer_preferences.md
if [ ! -f "developer_preferences.md" ]; then
    cat > developer_preferences.md << 'EOF'
# 开发者偏好与习惯

## 当前执行指引
-

## 已确认偏好
| 偏好 | 类别 | 强度 | 作用域 | 证据 | 落地指引 | 最近确认 | 状态 |
|------|------|------|--------|------|----------|----------|------|

## 已批准模式
| 模式 | 被认可原因 | 证据 | 复用指引 | 状态 |
|------|------------|------|----------|------|

## 已否定做法
| 做法 | 被否定原因 | 证据 | 避免指引 | 状态 |
|------|------------|------|----------|------|

## 高频关注点
| 关注点 | 提及次数 | 证据 | 行动含义 | 状态 |
|--------|----------|------|----------|------|

## 工作习惯
| 习惯 | 证据 | 置信度 | 执行指引 | 最近确认 | 状态 |
|------|------|--------|----------|----------|------|

## 待确认项
-
EOF
    echo "已创建 developer_preferences.md"
else
    echo "developer_preferences.md 已存在，跳过"
fi

echo ""
echo "规划文件初始化完成。"
echo "文件：task_plan.md, findings.md, progress.md, developer_preferences.md"
