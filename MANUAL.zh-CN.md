# my-planning-skill 使用手册

## 1. 手册目标

这份手册面向准备把 `my-planning-skill` 用在日常开发协作中的用户，重点回答 5 个问题：

- 这个 Skill 解决什么问题
- 应该在什么场景下使用
- 如何安装和导入
- 如何在真实项目里跑起来
- 如何维护“任务记忆”和“开发者记忆”

## 2. 解决的问题

### 问题一：AI 容易忘记阶段目标

复杂任务一旦持续很多轮工具调用，模型会逐渐偏离原目标，尤其容易忘记最初的限制条件、已确认方案和被否定做法。

### 问题二：新会话不记得昨天聊过什么

昨天刚确认过“优先复用现有代码，不要改无关文件”，今天新开一轮会话，AI 又会从零开始问。

### 问题三：用户偏好难以沉淀

很多关键约束并不是一次性需求，而是开发者稳定的工作习惯，例如：

- 复杂任务先规划再动手
- 优先迭代现有实现
- 不随意引入新框架
- 聚焦任务范围，不改无关代码

如果这些信息只留在聊天里，就会反复丢失。

## 3. 核心设计

### 3.1 两类长期记忆

`my-planning-skill` 同时维护两类记忆：

- 任务记忆：目标、阶段、发现、进度、错误
- 开发者记忆：明确偏好、已批准模式、已否定做法、高频关注点、稳定工作习惯

### 3.2 四个核心文件

| 文件 | 主要内容 | 更新时机 |
|------|----------|----------|
| `task_plan.md` | 目标、阶段、状态、关键决策、错误 | 阶段切换、重要决策后 |
| `findings.md` | 调研发现、代码发现、开发者原始信号 | 每次重要发现后 |
| `progress.md` | 过程日志、验证结果、失败尝试 | 全程持续更新 |
| `developer_preferences.md` | 已确认偏好、已批准模式、已否定做法、工作习惯 | 出现强信号后 |

### 3.3 偏好记忆管线

偏好不会直接“凭空出现”，而是通过一条可追踪的管线形成：

1. 用户在对话中表达偏好、认可、否定、纠偏或重复强调某个关注点
2. 原始信号先写入 `findings.md`
3. 运行 `sync-preferences`
4. 脚本解析结构化标签和辅助字段
5. 结果写入 `developer_preferences.md`
6. 顶部的 `## 当前执行指引` 被刷新

## 4. 安装与导入

### 4.1 目录要求

一个可分享的 Skill 至少要有：

- `SKILL.md`
- 可选的 `examples/`
- 可选的 `templates/`
- 可选的 `resources/`
- 本仓库额外提供的 `scripts/`

### 4.2 导入到 Trae

根据 Trae 官方文章，Skill 是一个包含 `SKILL.md` 的目录，可以直接导入：

1. 下载或克隆本仓库
2. 打开 Trae
3. 进入 `Settings -> Rule & Skills -> Skills -> Create`
4. 选择本仓库中的 `SKILL.md`

### 4.3 作为本地 Skill 使用

你也可以把整个目录放进本地技能目录：

#### Windows

```powershell
%USERPROFILE%\.trae\skills\my-planning-skill
```

#### Claude Code 常见目录

```bash
~/.claude/skills/my-planning-skill
```

## 5. 第一次使用

### 5.1 初始化核心文件

在你的项目根目录运行：

#### Windows PowerShell

```powershell
powershell -ExecutionPolicy Bypass -File "C:\path\to\my-planning-skill\scripts\init-session.ps1" "project-name"
```

#### macOS / Linux / Git Bash

```bash
sh /path/to/my-planning-skill/scripts/init-session.sh project-name
```

执行后会创建：

- `task_plan.md`
- `findings.md`
- `progress.md`
- `developer_preferences.md`

## 6. 日常工作流

### 6.1 开始阶段

开始复杂任务时，遵循这个顺序：

1. 初始化 4 个核心文件
2. 先读 `task_plan.md` 和 `developer_preferences.md`
3. 把需求拆解写进 `task_plan.md`
4. 把用户明确表达的开发者信号写入 `findings.md`

### 6.2 调研阶段

每做 2 次左右查看、搜索、阅读后，就应该把关键信息沉淀到 `findings.md`，而不是继续把信息只放在上下文窗口里。

### 6.3 实施阶段

在做重大实现决策前，至少回读：

- `task_plan.md`
- `developer_preferences.md`
- `findings.md`（如果决策依赖调研结果）

### 6.4 收尾阶段

阶段完成后，更新：

- `task_plan.md` 中的阶段状态
- `progress.md` 中的执行记录
- `developer_preferences.md` 中的新偏好

## 7. 开发者信号怎么写

### 7.1 简单写法

```markdown
- 用户明确要求优先在现有代码上迭代，不要大改架构
```

### 7.2 结构化写法

推荐使用结构化标签，脚本更容易准确归类：

```markdown
- [confirmed][explicit][project][architecture] 优先在现有代码上迭代而不是重写 | guidance: 先复用现有模式 | evidence: 用户明确要求
- [approved][project][workflow] 认可“先规划再实施”的工作流 | reuse: 后续复杂任务继续沿用 | evidence: 用户确认当前方案
- [rejected][task][architecture] 引入新框架重写认证模块 | avoid: 未明确批准前不要更换现有实现 | evidence: 用户要求聚焦修复
- [concern][project] 避免修改无关文件 | count: 3 | action: 缩小改动范围 | evidence: 多次强调聚焦改动
- [habit][global] 复杂任务先计划再动手 | confidence: high | guidance: 先创建 task_plan.md 再实施 | evidence: 跨会话稳定出现
```

## 8. 偏好同步

### 8.1 什么时候同步

当 `findings.md` 里出现新的强信号后，就应该运行同步脚本，而不是等到很久以后再整理。

### 8.2 运行方式

#### Windows PowerShell

```powershell
powershell -ExecutionPolicy Bypass -File "C:\path\to\my-planning-skill\scripts\sync-preferences.ps1"
```

#### macOS / Linux / Git Bash

```bash
sh /path/to/my-planning-skill/scripts/sync-preferences.sh
```

### 8.3 同步结果

同步后，`developer_preferences.md` 中会更新这些部分：

- `当前执行指引`
- `已确认偏好`
- `已批准模式`
- `已否定做法`
- `高频关注点`
- `工作习惯`

## 9. 会话恢复

### 9.1 使用场景

新会话启动、上下文丢失、任务中断后恢复，都应该先运行会话恢复脚本。

### 9.2 运行方式

#### Windows PowerShell

```powershell
powershell -ExecutionPolicy Bypass -File "C:\path\to\my-planning-skill\scripts\session-catchup.ps1"
```

#### macOS / Linux / Git Bash

```bash
sh /path/to/my-planning-skill/scripts/session-catchup.sh
```

### 9.3 恢复后应该做什么

如果脚本提示存在未同步上下文，建议立刻：

1. 阅读 `task_plan.md`
2. 阅读 `findings.md`
3. 阅读 `progress.md`
4. 阅读 `developer_preferences.md`
5. 让这些文件与代码当前状态重新对齐

## 10. 完成检查

任务结束前可以运行：

#### Windows PowerShell

```powershell
powershell -ExecutionPolicy Bypass -File "C:\path\to\my-planning-skill\scripts\check-complete.ps1"
```

#### macOS / Linux / Git Bash

```bash
sh /path/to/my-planning-skill/scripts/check-complete.sh
```

它会检查 `task_plan.md` 中各阶段的完成情况。

## 11. 生命周期 Hook

仓库内置 3 个关键 Hook：

- `PreToolUse`：在工具调用前提示当前计划和偏好摘要
- `PostToolUse`：在文件更新后提醒同步规划文件
- `Stop`：在任务结束时检查阶段是否全部完成

它们的目的不是干扰工作，而是把重要目标反复拉回当前注意力窗口。

## 12. 什么时候应当升级为长期偏好

只有满足以下任一条件，才应该写入 `developer_preferences.md`：

1. 用户明确表达偏好、规则或约束
2. 用户明确认可某个方案或明确否定某种做法
3. 同一关注点被重复强调 2 次及以上
4. 用户看到方案后做了明确纠偏
5. 某种行为跨会话稳定出现

以下情况不建议直接记为长期偏好：

- 一次性的随口建议
- 没有证据支撑的猜测
- 只在某个微小步骤里出现的临时选择
- 从未被用户确认过的风格判断

## 13. 冲突处理规则

当新指令和旧偏好冲突时，优先级如下：

1. 最新、最直接的用户指令
2. 当前任务中的明确偏好
3. 已确认的长期开发者偏好
4. 高频关注点和已批准模式
5. 推断出的工作习惯

不要静默删除旧偏好，应该把旧条目标记为 `superseded`，保留决策痕迹。

## 14. 推荐实践

- 复杂任务一定先规划，再执行
- 每次出现新发现都及时沉淀，不要只留在聊天里
- 每个阶段结束后都更新计划和进度
- 所有失败尝试都留痕，避免重复犯错
- 能复用现有模式就先复用，不要过早引入新实现

## 15. 常见问题

### Q1：这个 Skill 适合一次性小任务吗？

不太适合。它更适用于多步骤、长周期、跨会话的任务。

### Q2：需要每次都手动同步偏好吗？

不一定，但当出现明确偏好、否定做法或重复强调时，最好尽快同步。

### Q3：如果我只是临时说了一句建议，会被永久记住吗？

不会。只有满足升级条件的强信号才应该沉淀为长期偏好。

### Q4：为什么要拆成 4 个文件？

因为计划、发现、进度和偏好是不同类型的信息。拆开维护，才能在回读时快速定位并减少噪声。

## 16. 仓库文件说明

| 路径 | 说明 |
|------|------|
| `SKILL.md` | Skill 核心定义、触发描述、执行规则、Hook 配置 |
| `README.md` | GitHub 首页说明 |
| `examples/examples.md` | 典型使用示例 |
| `scripts/` | 初始化、同步、恢复、检查与 Hook 脚本 |
| `templates/` | 4 个核心文件模板 |
| `resources/reference.md` | 补充参考资料 |

## 17. 一句话总结

如果你经常在长期协作里反复纠正 AI、反复重申个人偏好，`my-planning-skill` 的价值不在于“再加一段 Prompt”，而在于把目标和偏好变成可持久化、可恢复、可复用的长期记忆。
