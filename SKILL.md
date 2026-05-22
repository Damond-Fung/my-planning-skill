---
name: my-planning-skill
version: "1.1.1"
description: 使用持久化项目文件规划复杂开发任务，并记录开发者确认过、认可过、频繁强调过的偏好与工作习惯。适用于多步骤开发、修复、重构、调研与交付。
user-invocable: true
allowed-tools:
  - Read
  - Write
  - Edit
  - Bash
  - Glob
  - Grep
  - WebFetch
  - WebSearch
hooks:
  PreToolUse:
    - matcher: "Write|Edit|Bash|Read|Glob|Grep"
      hooks:
        - type: command
          command: |
            SCRIPT_DIR=""
            for candidate in \
              "${CLAUDE_PLUGIN_ROOT:-}" \
              "$HOME/.trae/skills/my-planning-skill" \
              "$HOME/.claude/skills/my-planning-skill" \
              "$HOME/.claude/plugins/my-planning-skill"
            do
              if [ -n "$candidate" ] && [ -d "$candidate/scripts" ]; then
                SCRIPT_DIR="$candidate/scripts"
                break
              fi
            done

            if [ -z "$SCRIPT_DIR" ]; then
              SCRIPT_DIR="$HOME/.trae/skills/my-planning-skill/scripts"
            fi

            IS_WINDOWS=0
            if [ "${OS-}" = "Windows_NT" ]; then
              IS_WINDOWS=1
            else
              UNAME_S="$(uname -s 2>/dev/null || echo '')"
              case "$UNAME_S" in
                CYGWIN*|MINGW*|MSYS*) IS_WINDOWS=1 ;;
              esac
            fi

            if [ "$IS_WINDOWS" -eq 1 ]; then
              if command -v pwsh >/dev/null 2>&1; then
                pwsh -ExecutionPolicy Bypass -File "$SCRIPT_DIR/pre-tool-summary.ps1" 2>/dev/null ||
                powershell -ExecutionPolicy Bypass -File "$SCRIPT_DIR/pre-tool-summary.ps1" 2>/dev/null ||
                sh "$SCRIPT_DIR/pre-tool-summary.sh"
              else
                powershell -ExecutionPolicy Bypass -File "$SCRIPT_DIR/pre-tool-summary.ps1" 2>/dev/null ||
                sh "$SCRIPT_DIR/pre-tool-summary.sh"
              fi
            else
              sh "$SCRIPT_DIR/pre-tool-summary.sh"
            fi
  PostToolUse:
    - matcher: "Write|Edit"
      hooks:
        - type: command
          command: |
            SCRIPT_DIR=""
            for candidate in \
              "${CLAUDE_PLUGIN_ROOT:-}" \
              "$HOME/.trae/skills/my-planning-skill" \
              "$HOME/.claude/skills/my-planning-skill" \
              "$HOME/.claude/plugins/my-planning-skill"
            do
              if [ -n "$candidate" ] && [ -d "$candidate/scripts" ]; then
                SCRIPT_DIR="$candidate/scripts"
                break
              fi
            done

            if [ -z "$SCRIPT_DIR" ]; then
              SCRIPT_DIR="$HOME/.trae/skills/my-planning-skill/scripts"
            fi

            IS_WINDOWS=0
            if [ "${OS-}" = "Windows_NT" ]; then
              IS_WINDOWS=1
            else
              UNAME_S="$(uname -s 2>/dev/null || echo '')"
              case "$UNAME_S" in
                CYGWIN*|MINGW*|MSYS*) IS_WINDOWS=1 ;;
              esac
            fi

            if [ "$IS_WINDOWS" -eq 1 ]; then
              if command -v pwsh >/dev/null 2>&1; then
                pwsh -ExecutionPolicy Bypass -File "$SCRIPT_DIR/post-file-update.ps1" 2>/dev/null ||
                powershell -ExecutionPolicy Bypass -File "$SCRIPT_DIR/post-file-update.ps1" 2>/dev/null ||
                sh "$SCRIPT_DIR/post-file-update.sh"
              else
                powershell -ExecutionPolicy Bypass -File "$SCRIPT_DIR/post-file-update.ps1" 2>/dev/null ||
                sh "$SCRIPT_DIR/post-file-update.sh"
              fi
            else
              sh "$SCRIPT_DIR/post-file-update.sh"
            fi
  Stop:
    - hooks:
        - type: command
          command: |
            SCRIPT_DIR=""
            for candidate in \
              "${CLAUDE_PLUGIN_ROOT:-}" \
              "$HOME/.trae/skills/my-planning-skill" \
              "$HOME/.claude/skills/my-planning-skill" \
              "$HOME/.claude/plugins/my-planning-skill"
            do
              if [ -n "$candidate" ] && [ -d "$candidate/scripts" ]; then
                SCRIPT_DIR="$candidate/scripts"
                break
              fi
            done

            if [ -z "$SCRIPT_DIR" ]; then
              SCRIPT_DIR="$HOME/.trae/skills/my-planning-skill/scripts"
            fi

            IS_WINDOWS=0
            if [ "${OS-}" = "Windows_NT" ]; then
              IS_WINDOWS=1
            else
              UNAME_S="$(uname -s 2>/dev/null || echo '')"
              case "$UNAME_S" in
                CYGWIN*|MINGW*|MSYS*) IS_WINDOWS=1 ;;
              esac
            fi

            if [ "$IS_WINDOWS" -eq 1 ]; then
              if command -v pwsh >/dev/null 2>&1; then
                pwsh -ExecutionPolicy Bypass -File "$SCRIPT_DIR/check-complete.ps1" 2>/dev/null ||
                powershell -ExecutionPolicy Bypass -File "$SCRIPT_DIR/check-complete.ps1" 2>/dev/null ||
                sh "$SCRIPT_DIR/check-complete.sh"
              else
                powershell -ExecutionPolicy Bypass -File "$SCRIPT_DIR/check-complete.ps1" 2>/dev/null ||
                sh "$SCRIPT_DIR/check-complete.sh"
              fi
            else
              sh "$SCRIPT_DIR/check-complete.sh"
            fi
---

# My Planning Skill

这是一个“项目开发规划 + 开发者偏好记忆”型 Skill。

它的目标不是只记录任务计划，而是同时维护两类长期记忆：

- 任务记忆：目标、阶段、发现、进度、错误
- 开发者记忆：明确偏好、已批准方案、已否定做法、高频关注点、稳定工作习惯

当任务跨越很多工具调用、很多文件或多个会话时，本 Skill 用项目根目录中的 Markdown 文件来替代脆弱的短期上下文。

## 何时调用

在这些场景中使用本 Skill：

- 用户要做多步骤开发、功能交付、Bug 修复、重构或调研
- 任务会持续很多轮工具调用，容易丢失上下文
- 用户反复强调某些约束、偏好、边界或认可过的做法
- 需要把开发者的习惯沉淀下来，供后续任务复用

不要在这些场景中使用：

- 一次性简单问答
- 很小的单文件小改动，且几乎不需要计划
- 不需要沉淀上下文的快速查询

## 为什么这样设计

Trae 官方文档强调：Skill 应该清晰说明“什么时候用、怎么执行、产出什么”，并且适合承载可复用、按需加载的工作流；同时 `description` 要明确写出“做什么 + 何时触发”，这样模型更容易正确命中触发条件。

本 Skill 按这个原则设计：

- `SKILL.md` 负责定义边界、流程、规则和脚本入口
- `templates/` 提供稳定可复用的模板
- `scripts/` 提供初始化、恢复、检查和自动整理脚本
- 具体任务记忆落在项目根目录，不落在 Skill 安装目录

## 核心模型

把上下文窗口当作短期记忆，把项目文件当作长期记忆：

- 对话上下文：易丢失、易漂移
- 项目文件：可持久化、可重读、可跨会话恢复

所以：重要信息不要只留在聊天里，必须写入文件。

## 项目根目录中的 4 个核心文件

| 文件 | 作用 | 何时更新 |
|------|------|----------|
| `task_plan.md` | 目标、阶段、状态、关键决策、错误 | 每个阶段结束后或有重大决策时 |
| `findings.md` | 调研发现、代码发现、开发者原始信号、参考资料 | 每次重要发现后 |
| `progress.md` | 过程日志、验证结果、错误日志 | 全程持续更新 |
| `developer_preferences.md` | 已确认偏好、已批准模式、已否定做法、高频关注点、工作习惯 | 出现强信号后立即更新 |

## 开始工作前必须做的事

1. 先检查是否存在上一轮会话未同步的上下文
2. 若不存在核心文件，则初始化 4 个文件
3. 先读 `task_plan.md` 和 `developer_preferences.md`
4. 在做重大决策前，用一句话复述“当前目标 + 当前最重要的偏好”

## 会话恢复

### Windows PowerShell

```powershell
powershell -ExecutionPolicy Bypass -File "$env:USERPROFILE\.trae\skills\my-planning-skill\scripts\session-catchup.ps1"
```

### Linux/macOS

```bash
sh "$HOME/.trae/skills/my-planning-skill/scripts/session-catchup.sh"
```

如果脚本提示存在未同步上下文：

1. 运行 `git diff --stat`
2. 阅读 `task_plan.md`、`findings.md`、`progress.md`、`developer_preferences.md`
3. 让这些文件与当前代码实际状态重新对齐
4. 再继续任务

## 偏好捕获规则

只有满足以下任一条件，才把信号升级到 `developer_preferences.md`：

1. 用户明确表达了偏好、规则或约束
2. 用户明确认可或否定了某个方案、模式或实现方式
3. 用户对同一关注点重复强调了 2 次及以上
4. 用户在看到方案或部分实现后做了纠偏
5. 该行为跨会话稳定出现，足以构成习惯

以下内容不要直接记为稳定偏好：

- 一次性的随口建议
- 没有证据支撑的猜测
- 只适用于某个微小步骤的临时选择
- 从未被用户确认过的风格偏好

## 偏好优先级

冲突时按以下顺序处理：

1. 最新、最直接的用户指令
2. 当前任务中的明确偏好
3. 已确认的长期开发者偏好
4. 高频关注点或被多次认可的模式
5. 推断出的工作习惯

如果新指令与旧偏好冲突：

- 不要静默删除旧偏好
- 将旧条目标记为 `superseded`
- 用新证据新增或更新对应条目

## 要记录什么

`developer_preferences.md` 中每条有效记忆都应尽量包含：

- 偏好或习惯本身
- 类别，例如 architecture、workflow、testing、naming、ui、communication
- 证据：明确表达、认可、否定、重复提到、跨会话稳定出现
- 强度：explicit / approved / repeated / inferred
- 作用域：global / project / task
- 落地指引：后续应该优先什么、复用什么、避免什么
- 最近一次确认时间或节点

## 开发者信号的记录与自动整理

### 记录位置

原始信号先写入 `findings.md` 的 `## 开发者信号` 小节。

### 推荐写法

快速记录：

```markdown
- 用户明确要求优先在现有代码上迭代，不要大改架构
```

结构化记录，便于脚本更准确归类：

```markdown
- [confirmed][explicit][project][architecture] 优先在现有代码上迭代而不是重写 | guidance: 先复用现有模式 | evidence: 用户明确要求
- [approved][project][workflow] 认可“先规划再实施”的工作流 | reuse: 后续复杂任务继续沿用 | evidence: 用户确认当前方案
- [rejected][task][architecture] 引入新框架重写认证模块 | avoid: 未明确批准前不要更换现有实现 | evidence: 用户要求聚焦修复
- [concern][project] 避免修改无关文件 | count: 3 | action: 缩小改动范围 | evidence: 多次强调聚焦改动
- [habit][global] 复杂任务先计划再动手 | confidence: high | guidance: 先创建 task_plan.md 再实施 | evidence: 跨会话稳定出现
```

### 自动整理脚本

当 `findings.md` 中积累了新的 `开发者信号` 后，运行：

#### Windows PowerShell

```powershell
powershell -ExecutionPolicy Bypass -File "$env:USERPROFILE\.trae\skills\my-planning-skill\scripts\sync-preferences.ps1"
```

#### Linux/macOS

```bash
sh "$HOME/.trae/skills/my-planning-skill/scripts/sync-preferences.sh"
```

脚本会：

1. 读取 `findings.md` 的 `## 开发者信号`
2. 识别标签和辅助字段，例如 `guidance:`、`evidence:`、`count:`
3. 将内容归类进 `developer_preferences.md` 的对应小节
4. 自动刷新 `## 当前执行指引`
5. 已存在的同类条目优先更新，不重复堆积

## 执行规则

### 1. 先建计划，再执行

复杂任务开始前，必须先有计划文件和偏好文件。

### 2. 决策前先回读

做重大实现决策前，至少重读：

- `task_plan.md`
- `developer_preferences.md`
- `findings.md`（如果当前决策依赖调研或探索结果）

### 3. 两次查看后立刻沉淀

每做 2 次查看、浏览、搜索、阅读，就立刻把关键发现写入 `findings.md`。
如果这些发现改变了你对“开发者真实偏好”的判断，也要同步更新 `developer_preferences.md` 或运行整理脚本。

### 4. 阶段结束后立刻更新

每完成一个阶段：

- 推进 `task_plan.md` 的阶段状态
- 把本阶段动作写进 `progress.md`
- 补充或更新偏好记忆
- 记录改动文件和验证结果

### 5. 所有错误都留痕

错误、失败尝试、错误方向都不要隐藏。它们是防止重复犯错的重要记忆。

### 6. 不重复同样的失败动作

如果某个动作失败了，下一次尝试必须在方法、假设或工具选择上有所变化。

## 推荐工作流

1. 初始化 4 个核心文件
2. 先记录需求和开发者信号
3. 拆阶段并填写 `task_plan.md`
4. 调研与探索，把结论写进 `findings.md`
5. 需要时运行 `sync-preferences` 脚本，把信号整理进偏好记忆
6. 实施时持续参考偏好文件，避免偏离开发者惯用方式
7. 验证、更新进度、完成交付

## 模板

- [templates/task_plan.md](templates/task_plan.md) - 任务计划模板
- [templates/findings.md](templates/findings.md) - 调研发现与开发者信号模板
- [templates/progress.md](templates/progress.md) - 过程日志模板
- [templates/developer_preferences.md](templates/developer_preferences.md) - 开发者偏好与习惯模板

## 脚本

- `scripts/init-session.sh` / `scripts/init-session.ps1`：初始化 4 个核心文件
- `scripts/check-complete.sh` / `scripts/check-complete.ps1`：检查任务阶段是否全部完成
- `scripts/session-catchup.py`：恢复上一轮会话未同步的上下文
- `scripts/session-catchup.sh` / `scripts/session-catchup.ps1`：跨平台调用会话恢复脚本
- `scripts/sync-preferences.py`：把 `findings.md` 的开发者信号整理进 `developer_preferences.md`
- `scripts/sync-preferences.sh` / `scripts/sync-preferences.ps1`：跨平台调用整理脚本

## 值得沉淀的典型信号

- “优先在现有代码上迭代，不要大改架构”
- “不要为这个任务补测试”
- “文件保持短小、结构清晰”
- “这个方案我认可，后续继续沿用”
- “除非现有实现走不通，否则不要引入新框架”
- “避免修改无关文件，聚焦任务范围”

## 反模式

| 不要这样做 | 应该这样做 |
|------------|------------|
| 把所有建议都当成长期习惯 | 只记录有强证据的信号 |
| 让偏好只留在聊天里 | 把强信号写进 `developer_preferences.md` |
| 后续阶段忽略已认可模式 | 做决策前先重读偏好文件 |
| 冲突出现后静默覆盖旧偏好 | 保留旧条目并标记 `superseded` |
| 把所有信息塞进一个大文件 | 将计划、发现、进度、偏好拆开维护 |
