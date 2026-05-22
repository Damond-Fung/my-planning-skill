# my-planning-skill

让 AI 记住你的习惯，告别“每次都要从头解释”。

`my-planning-skill` 是一个“项目开发规划 + 开发者偏好记忆”型 Skill。它把容易丢失的聊天上下文，沉淀为项目根目录中的 4 个 Markdown 文件，并通过偏好记忆管线持续学习开发者的工作习惯、已批准模式和明确否定的做法。

这个仓库适合以下人群：

- 经常做多步骤开发、Bug 修复、重构、交付
- 经常跨会话和 AI 协作，讨厌重复解释偏好
- 希望把“先复用现有代码”“不要乱改无关文件”这类约束沉淀下来

## 为什么有用

传统对话式协作有两个典型问题：

- 上下文窗口会满，AI 容易忘记最初目标和限制
- 新会话会重置，昨天确认过的方案今天还要重新解释

`my-planning-skill` 的核心思路是：

> 上下文窗口是短期记忆，项目文件是长期记忆。

它通过 4 个核心文件解决这两个问题：

| 文件 | 作用 | 何时更新 |
|------|------|----------|
| `task_plan.md` | 目标、阶段、状态、关键决策、错误 | 每个阶段结束后或有重大决策时 |
| `findings.md` | 调研发现、代码发现、开发者原始信号 | 每次重要发现后 |
| `progress.md` | 过程日志、验证结果、错误日志 | 全程持续更新 |
| `developer_preferences.md` | 已确认偏好、已批准模式、已否定做法、工作习惯 | 出现强信号后立即更新 |

## 核心能力

- 任务规划持久化：把复杂任务拆成阶段并持续更新状态
- 开发者偏好记忆：记录明确偏好、认可方案、否定做法和稳定习惯
- 偏好自动整理：从 `findings.md` 的原始信号整理到 `developer_preferences.md`
- 生命周期提醒：在关键节点自动回读计划和偏好，减少跑偏
- 跨会话恢复：通过 `session-catchup` 找回上一轮未同步上下文
- 跨平台可用：提供 Bash + PowerShell 双版本脚本，核心逻辑使用 Python

## 适用场景

### 1. 多步骤开发与功能交付

复杂任务做到一半时，AI 往往会逐渐偏离最初约束。这个 Skill 会把阶段计划和偏好持续写入文件，让后续决策始终回到既定目标上。

### 2. 跨会话持续开发

昨天已经确认过的方案和限制，不该在新会话里重新解释。这个 Skill 会把稳定偏好沉淀下来，新会话先读文件再继续。

### 3. Bug 修复与重构

用户明确否定过的做法，例如“不要引入新框架重写”“不要改无关文件”，会作为长期记忆保留，后续任务会主动回避。

## 目录结构

```text
my-planning-skill/
├── SKILL.md
├── README.md
├── MANUAL.zh-CN.md
├── examples/
│   └── examples.md
├── scripts/
│   ├── init-session.ps1
│   ├── init-session.sh
│   ├── session-catchup.py
│   ├── session-catchup.ps1
│   ├── session-catchup.sh
│   ├── sync-preferences.py
│   ├── sync-preferences.ps1
│   ├── sync-preferences.sh
│   ├── check-complete.ps1
│   ├── check-complete.sh
│   ├── pre-tool-summary.ps1
│   ├── pre-tool-summary.sh
│   ├── post-file-update.ps1
│   └── post-file-update.sh
├── templates/
│   ├── task_plan.md
│   ├── findings.md
│   ├── progress.md
│   └── developer_preferences.md
└── resources/
    └── reference.md
```

## 快速开始

### 方案一：导入到 Trae

根据 Trae 官方技能说明，Skill 是一个包含 `SKILL.md` 的文件夹，可通过 `Settings -> Rule & Skills -> Skills -> Create` 导入。你可以直接下载或克隆本仓库，然后导入根目录中的 `SKILL.md`。

### 方案二：放到本地 Skills 目录

如果你使用兼容 `SKILL.md` 的技能目录约定，也可以把整个文件夹放到本地技能目录，例如：

- Windows Trae：`%USERPROFILE%\.trae\skills\my-planning-skill`
- Claude Code：`~/.claude/skills/my-planning-skill`

## 使用步骤

1. 在一个需要长期协作的项目里启用本 Skill。
2. 第一次运行时，执行 `init-session` 初始化 4 个核心文件。
3. 过程中把新发现和开发者信号记入 `findings.md`。
4. 当出现强信号后，运行 `sync-preferences` 整理偏好记忆。
5. 做重大决策前，先回读 `task_plan.md` 和 `developer_preferences.md`。
6. 新会话开始时，运行 `session-catchup` 恢复未同步上下文。
7. 任务结束时，运行 `check-complete` 检查阶段是否都完成。

## 常用命令

### Windows PowerShell

```powershell
powershell -ExecutionPolicy Bypass -File ".\scripts\init-session.ps1" "my-project"
powershell -ExecutionPolicy Bypass -File ".\scripts\sync-preferences.ps1"
powershell -ExecutionPolicy Bypass -File ".\scripts\session-catchup.ps1"
powershell -ExecutionPolicy Bypass -File ".\scripts\check-complete.ps1"
```

### macOS / Linux / Git Bash

```bash
sh ./scripts/init-session.sh my-project
sh ./scripts/sync-preferences.sh
sh ./scripts/session-catchup.sh
sh ./scripts/check-complete.sh
```

## 偏好记忆是怎么形成的

这套 Skill 的重点不只是“记任务”，而是“记住开发者”。

完整管线如下：

1. 开发者在对话中表达偏好、认可、否定、纠偏或重复强调某个点
2. 这些原始信号先写入 `findings.md` 的 `## 开发者信号`
3. 运行 `sync-preferences` 脚本，解析结构化标签和辅助字段
4. 自动归类到 `developer_preferences.md`
5. 刷新顶部的 `## 当前执行指引`
6. 后续决策优先参考这些记忆，而不是只依赖近期聊天内容

只有满足以下任一条件，信号才应升级为长期偏好：

- 用户明确表达了偏好、规则或约束
- 用户明确认可或否定某个方案
- 同一关注点被重复强调 2 次及以上
- 用户在方案展示后做了明确纠偏
- 该行为跨会话稳定出现，足以构成习惯

## 生命周期 Hook

仓库内置了 3 类生命周期辅助脚本：

- `PreToolUse`：工具调用前展示计划与偏好摘要
- `PostToolUse`：文件改动后提醒同步规划文件
- `Stop`：任务结束时检查阶段是否完成

这些 Hook 的目标不是增加流程负担，而是在关键时刻把“目标”和“偏好”重新拉回 AI 的注意力窗口。

## 示例

更完整的示例见 [examples.md](examples/examples.md)。

典型信号写法：

```markdown
- [confirmed][explicit][project][architecture] 优先在现有代码上迭代而不是重写 | guidance: 先复用现有模式 | evidence: 用户明确要求
- [approved][project][workflow] 认可“先规划再实施”的工作流 | reuse: 后续复杂任务继续沿用 | evidence: 用户确认当前方案
- [rejected][task][architecture] 引入新框架重写认证模块 | avoid: 未明确批准前不要更换现有实现 | evidence: 用户要求聚焦修复
```

## 手册

如果你想看更细的安装、命令、文件职责、使用范式和常见问题，请阅读 [MANUAL.zh-CN.md](MANUAL.zh-CN.md)。

## 灵感来源

本 Skill 的设计思路受到 Manus 的上下文工程理念启发：把文件系统当作长期记忆，把上下文窗口当作短期记忆，让重要信息始终可持久化、可重读、可恢复。

## 参考

- GitHub 官方文档：现有本地项目可通过 `git init`、`git remote add origin`、`git push -u origin main` 发布到 GitHub
- Trae 官方文章：Skill 是一个包含 `SKILL.md` 的目录，可通过设置页导入并按需触发
- Claude 官方帮助：自定义 Skill 至少包含带 YAML frontmatter 的 `SKILL.md`，`description` 需要同时说明“做什么”和“何时使用”
