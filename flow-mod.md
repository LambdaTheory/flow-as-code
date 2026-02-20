# 一、整体结构（主价值流）

```
N1 需求结构化
  ↓
N2 方案设计
  ↓
N3 任务拆解
  ↓
N4 AI 编码实现
  ↓
N5 自动化验证
  ↓
N6 人工评审
  ↓
N7 构建与预发布
  ↓
N8 验证与反馈
```

这是“最小闭环”。

---

# 二、节点详细结构定义

---

## N1 — 需求结构化

```
id: N1
name: Requirement Structuring
input: 原始需求描述
output: 结构化 PRD (含验收标准)
validation:
  - 目标清晰
  - 验收可测试
  - 范围明确
automation_level: 0.6
permission_level: A
owner: 人类 + AI
```

目的：防止模糊需求污染后续流程。

---

## N2 — 方案设计

```
id: N2
name: Solution Design
input: PRD
output: 技术方案 + 风险评估
validation:
  - 关键路径清晰
  - 依赖明确
  - 风险列表
automation_level: 0.5
permission_level: A
owner: 人类主导
```

此阶段决策密度高，不建议完全自动。

---

## N3 — 任务拆解

```
id: N3
name: Task Decomposition
input: 技术方案
output: 可执行任务列表 (原子化)
validation:
  - 每任务 < 1 天工作量
  - 有明确完成标准
automation_level: 0.8
permission_level: A
owner: AI 主导
```

这是 AI 擅长的节点。

---

## N4 — AI 编码实现

```
id: N4
name: Implementation
input: 原子任务
output: Pull Request
validation:
  - 编译通过
  - Lint 通过
  - 单元测试通过
automation_level: 0.85
permission_level: B
owner: Agent
```

高自动化，但限制权限。

---

## N5 — 自动化验证

```
id: N5
name: Automated Validation
input: PR
output: 测试报告 + 覆盖率
validation:
  - 回归测试通过
  - UI 自动化通过
  - 覆盖率 >= 阈值
automation_level: 0.95
permission_level: B
owner: CI 系统
```

这是你提高可靠性的关键。

---

## N6 — 人工评审

```
id: N6
name: Human Review
input: PR + 测试报告
output: Approve / Reject
validation:
  - 架构一致性
  - 风险评估
automation_level: 0.3
permission_level: A
owner: 人类
```

高风险必须保留。

---

## N7 — 构建与预发布

```
id: N7
name: Build & Staging Deploy
input: 已批准代码
output: Staging 环境
validation:
  - 构建成功
  - 部署成功
  - 无关键监控告警
automation_level: 0.9
permission_level: B
owner: CI/CD
```

可自动执行，但不可直达生产。

---

## N8 — 验证与反馈

```
id: N8
name: Validation & Feedback
input: Staging
output: 发布决策 + 学习记录
validation:
  - 功能验证
  - 性能验证
  - 是否进入生产
automation_level: 0.4
permission_level: C (生产审批)
owner: 人类
```

生产必须 C 级。

---

# 三、权限等级模型（建议）

| 等级 | 含义   |
| -- | ---- |
| A  | 决策权  |
| B  | 执行权  |
| C  | 生产授权 |

默认规则：

* AI 可以持有 B
* A 和 C 必须人类最终确认
* 随可靠性提升可调整
