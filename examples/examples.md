# 示例：My Planning Skill 的使用方式

## 示例 1：复杂开发任务开场

**用户请求：**
“修复登录模块的 bug，尽量沿用现有实现，不要大改架构。”

### 第一步：初始化文件

```powershell
powershell -ExecutionPolicy Bypass -File "C:\Users\damon\.trae\skills\my-planning-skill\scripts\init-session.ps1" "auth-module"
```

### 第二步：在 `findings.md` 中记录原始开发者信号

```markdown
## 开发者信号
- [confirmed][explicit][project][architecture] 优先在现有代码上迭代，不要大改架构 | guidance: 先复用现有模式，再考虑新方案 | evidence: 用户在需求中明确提出
- [concern][project][scope] 避免修改无关文件 | count: 2 | action: 缩小改动范围 | evidence: 用户多次强调聚焦问题本身
```

### 第三步：运行自动整理脚本

```powershell
powershell -ExecutionPolicy Bypass -File "C:\Users\damon\.trae\skills\my-planning-skill\scripts\sync-preferences.ps1"
```

### 第四步：整理后的 `developer_preferences.md`

```markdown
## 当前执行指引
- 优先在现有代码上迭代，不要大改架构：先复用现有模式，再考虑新方案
- 避免修改无关文件：缩小改动范围

## 已确认偏好
| 偏好 | 类别 | 强度 | 作用域 | 证据 | 落地指引 | 最近确认 | 状态 |
|------|------|------|--------|------|----------|----------|------|
| 优先在现有代码上迭代，不要大改架构 | architecture | explicit | project | 用户在需求中明确提出 | 先复用现有模式，再考虑新方案 | 2026-05-22 | active |

## 高频关注点
| 关注点 | 提及次数 | 证据 | 行动含义 | 状态 |
|--------|----------|------|----------|------|
| 避免修改无关文件 | 2 | 用户多次强调聚焦问题本身 | 缩小改动范围 | active |
```

---

## 示例 2：方案被认可后的沉淀

**场景：**
你提出“保留现有主题系统，只在现有 CSS 变量体系上扩展暗黑模式”，用户回复“这个方案可以，继续这样做”。

### 先写入 `findings.md`

```markdown
## 开发者信号
- [approved][project][workflow] 认可“在现有 CSS 变量体系上扩展暗黑模式”的方案 | reuse: 相关主题能力优先沿用 CSS 变量方案 | evidence: 用户确认“这个方案可以，继续这样做”
```

### 再运行整理脚本

```bash
sh "$HOME/.trae/skills/my-planning-skill/scripts/sync-preferences.sh"
```

### 整理结果

```markdown
## 已批准模式
| 模式 | 被认可原因 | 证据 | 复用指引 | 状态 |
|------|------------|------|----------|------|
| 认可“在现有 CSS 变量体系上扩展暗黑模式”的方案 | 由开发者信号自动整理 | 用户确认“这个方案可以，继续这样做” | 相关主题能力优先沿用 CSS 变量方案 | active |
```

---

## 示例 3：被否定做法的沉淀

**场景：**
你提议“引入一个新框架整体重做认证逻辑”，用户明确拒绝，说“先不要引入新框架，尽量在现有逻辑上修”。

### 在 `findings.md` 中这样记

```markdown
## 开发者信号
- [rejected][task][architecture] 引入新框架整体重做认证逻辑 | avoid: 未经明确批准前不要替换现有实现 | evidence: 用户明确拒绝引入新框架
- [confirmed][explicit][project][architecture] 修复问题时优先在现有逻辑上调整 | guidance: 先局部修复，再考虑替换方案 | evidence: 用户要求尽量在现有逻辑上修
```

### 整理后会得到两类记忆

```markdown
## 已否定做法
| 做法 | 被否定原因 | 证据 | 避免指引 | 状态 |
|------|------------|------|----------|------|
| 引入新框架整体重做认证逻辑 | 由开发者信号自动整理 | 用户明确拒绝引入新框架 | 未经明确批准前不要替换现有实现 | active |

## 已确认偏好
| 偏好 | 类别 | 强度 | 作用域 | 证据 | 落地指引 | 最近确认 | 状态 |
|------|------|------|--------|------|----------|----------|------|
| 修复问题时优先在现有逻辑上调整 | architecture | explicit | project | 用户要求尽量在现有逻辑上修 | 先局部修复，再考虑替换方案 | 2026-05-22 | active |
```

---

## 示例 4：如何在长任务中使用

当工具调用越来越多时，保持以下节奏：

1. 开始前读 `task_plan.md` 和 `developer_preferences.md`
2. 发现新信息时更新 `findings.md`
3. 一旦出现强开发者信号，运行 `sync-preferences` 脚本
4. 实施前再次回读 `developer_preferences.md`
5. 阶段结束后更新 `progress.md`

### 决策前回读模式

```text
[已经发生了很多次工具调用]
[任务目标容易丢]
[用户之前确认过的偏好也容易丢]

-> 先读 task_plan.md
-> 再读 developer_preferences.md
-> 如当前决策依赖调研，再读 findings.md
-> 然后再决定下一步怎么做
```

这个模式的目的不是“多写文件”，而是把目标和开发者习惯一起拉回当前注意力窗口，减少任务后期跑偏。
