# Flow as Code — 流程可视化编辑器规格说明

## 1. 项目概述

一个基于 Web 的流程可视化编辑器，允许用户通过拖拽画布编排流程图（Graph），并生成多种格式的可执行代码/定义文件。

**核心理念**：Flow as Code — 流程即代码，可版本化、可测试、可执行。

**MVP 定位**：先专注研发流程场景（需求→编码→测试→部署），验证后再泛化为通用流程编排工具。

---

## 2. 核心功能

### 2.1 可视化流程编辑器（前端）

**画布交互**：
- 拖拽式节点编排，基于 React Flow
- 节点之间手动连线定义边（Edge）
- 右侧属性面板编辑选中节点/边的详细配置
- 画布支持缩放、平移、框选、对齐辅助

**节点系统**：
- 可扩展类型系统：内置 4 类节点（LLM、工具、规则、人工），用户可自定义新类型
- 不同节点类型用不同颜色/图标区分
- 每种类型有专属配置项（如 LLM 节点有 model/prompt 配置，工具节点有 tool_name/params 配置）

**节点数据模型**（完整字段集，参考 flow-mod.md）：
```json
{
  "id": "N1",
  "name": "Requirement Structuring",
  "type": "llm | tool | rule | human | custom",
  "input": "原始需求描述",
  "output": "结构化 PRD",
  "validation": ["目标清晰", "验收可测试", "范围明确"],
  "automation_level": 0.6,
  "permission_level": "A | B | C",
  "owner": "人类 + AI",
  "description": "防止模糊需求污染后续流程",
  "config": {}
}
```

**边（Edge）数据模型**：
- 自由输入条件表达式，如 `state.signals.risk_level > 0.8`
- 边上显示条件标签
- 无条件边（默认路由）和条件边两种
```json
{
  "id": "e1",
  "source": "N4",
  "target": "N5",
  "condition": "state.test_passed == true",
  "label": "测试通过"
}
```

**子流程支持**：
- 节点可标记为"子流程"，双击展开为独立的画布编辑
- 子流程有自己的入口/出口节点
- 导出时子流程内嵌或引用外部定义

**实时验证**：
- 编辑时实时检查流程合法性：
  - 孤立节点（无入边无出边）
  - 缺少起始节点或终止节点
  - 类型不匹配的连接
- 问题节点/边高亮提示，类似 IDE 的错误标记

### 2.2 流程管理（前端 + 后端）

**流程列表**：
- 查看所有已保存的流程
- 支持新建、复制、删除流程
- 显示流程基本信息（名称、节点数、最后修改时间）

**版本历史**：
- 后端存储每次保存的历史版本
- 可查看版本列表、对比差异、回滚到历史版本

**预定义模板**：
- 内置研发流程模板（N1-N8，来自 flow-mod.md）
- 用户可基于模板快速创建新流程

### 2.3 多格式导出 / 代码生成

**JSON 导出**：
- 导出完整的流程定义 JSON 文件
- 包含所有节点、边、元数据、子流程

**Python 骨架代码生成**：
- 根据 JSON 定义生成 Python 节点函数框架 + 图执行代码
- 用户填充具体实现逻辑
- 生成的代码风格参考现有 main.py（LangGraph 风格或自研运行时均可适配）

**Mermaid 图导出**：
- 生成 Mermaid 流程图语法，方便嵌入文档

---

## 3. 技术架构

### 3.1 前端

- **框架**：React 18+ (TypeScript)
- **流程图库**：React Flow (xyflow)
- **状态管理**：Zustand（轻量，适合画布状态管理）
- **UI 组件**：shadcn/ui 或 Ant Design
- **构建工具**：Vite

### 3.2 后端

- **框架**：Python FastAPI
- **数据库**：SQLite（与现有 flow.db 一致）
- **ORM**：SQLModel 或直接用 sqlite3

### 3.3 API 设计（RESTful）

```
GET    /api/flows              — 流程列表
POST   /api/flows              — 创建流程
GET    /api/flows/{id}         — 获取流程详情
PUT    /api/flows/{id}         — 更新流程（自动存版本）
DELETE /api/flows/{id}         — 删除流程
GET    /api/flows/{id}/versions       — 获取版本列表
GET    /api/flows/{id}/versions/{v}   — 获取指定版本
POST   /api/flows/{id}/revert/{v}     — 回滚到指定版本
GET    /api/templates          — 获取模板列表
POST   /api/flows/{id}/export/json    — 导出 JSON
POST   /api/flows/{id}/export/python  — 生成 Python 代码
POST   /api/flows/{id}/export/mermaid — 生成 Mermaid 图
```

### 3.4 数据库表设计

```sql
-- 流程主表
CREATE TABLE flows (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT,
    data JSON NOT NULL,       -- 完整流程定义（节点+边+元数据）
    version INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 版本历史
CREATE TABLE flow_versions (
    id TEXT PRIMARY KEY,
    flow_id TEXT NOT NULL REFERENCES flows(id),
    version INTEGER NOT NULL,
    data JSON NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 自定义节点类型
CREATE TABLE node_types (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    icon TEXT,
    color TEXT,
    config_schema JSON,       -- 该类型节点的配置 JSON Schema
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

---

## 4. 流程定义 JSON Schema（核心数据结构）

```json
{
  "id": "flow-001",
  "name": "研发流程 v1",
  "description": "从需求到部署的完整研发闭环",
  "metadata": {
    "version": 1,
    "created_at": "2026-02-20T10:00:00Z",
    "updated_at": "2026-02-20T10:00:00Z"
  },
  "node_types": [
    {
      "id": "llm",
      "name": "LLM 节点",
      "icon": "brain",
      "color": "#7c3aed"
    }
  ],
  "nodes": [
    {
      "id": "N1",
      "type": "llm",
      "name": "需求结构化",
      "position": { "x": 100, "y": 200 },
      "input": "原始需求描述",
      "output": "结构化 PRD",
      "validation": ["目标清晰", "验收可测试"],
      "automation_level": 0.6,
      "permission_level": "A",
      "owner": "人类 + AI",
      "config": {},
      "is_subflow": false,
      "subflow_id": null
    }
  ],
  "edges": [
    {
      "id": "e1",
      "source": "N1",
      "target": "N2",
      "condition": null,
      "label": ""
    },
    {
      "id": "e2",
      "source": "N5",
      "target": "N4",
      "condition": "state.test_passed == false",
      "label": "测试失败回退"
    }
  ],
  "subflows": {}
}
```

---

## 5. 代码生成示例

### 5.1 Python 骨架代码

从上述 JSON 生成：

```python
# Auto-generated from flow: 研发流程 v1
from typing import TypedDict, Optional

class State(TypedDict, total=False):
    input: str
    # TODO: 根据节点 input/output 定义补充字段

# ---- Nodes ----

def n1_requirement_structuring(state: State) -> State:
    """需求结构化 — 原始需求描述 → 结构化 PRD"""
    # TODO: 实现节点逻辑
    raise NotImplementedError

def n2_solution_design(state: State) -> State:
    """方案设计 — PRD → 技术方案 + 风险评估"""
    # TODO: 实现节点逻辑
    raise NotImplementedError

# ... 其他节点

# ---- Routing ----

def after_n5_router(state: State) -> str:
    if state.test_passed == false:
        return "n4"
    return "n6"

# ---- Graph ----
# TODO: 根据你选择的运行时框架组装图
```

### 5.2 Mermaid 导出

```mermaid
graph TD
    N1[需求结构化] --> N2[方案设计]
    N2 --> N3[任务拆解]
    N3 --> N4[AI 编码实现]
    N4 --> N5[自动化验证]
    N5 -->|测试通过| N6[人工评审]
    N5 -->|测试失败| N4
    N6 -->|批准| N7[构建与预发布]
    N6 -->|拒绝| N4
    N7 --> N8[验证与反馈]
```

---

## 6. 权限等级模型

沿用 flow-mod.md 中的定义：

| 等级 | 含义 | 谁可持有 |
|------|------|----------|
| A    | 决策权 | 人类最终确认 |
| B    | 执行权 | AI/CI 可持有 |
| C    | 生产授权 | 人类必须审批 |

在编辑器中作为节点属性可配置。

---

## 7. 项目目录结构

```
flow-as-code/
├── frontend/                   # React 前端
│   ├── src/
│   │   ├── components/
│   │   │   ├── Canvas/         # React Flow 画布
│   │   │   ├── NodePanel/      # 节点属性面板
│   │   │   ├── EdgePanel/      # 边属性面板
│   │   │   ├── FlowList/       # 流程列表
│   │   │   ├── Toolbar/        # 顶部工具栏
│   │   │   └── Validation/     # 验证提示
│   │   ├── nodes/              # 自定义 React Flow 节点组件
│   │   ├── store/              # Zustand 状态管理
│   │   ├── types/              # TypeScript 类型定义
│   │   ├── utils/              # 工具函数（验证、导出等）
│   │   └── api/                # API 调用层
│   └── package.json
├── backend/                    # FastAPI 后端
│   ├── app/
│   │   ├── main.py             # FastAPI 入口
│   │   ├── models.py           # 数据模型
│   │   ├── routes/             # API 路由
│   │   ├── services/           # 业务逻辑（代码生成等）
│   │   └── db.py               # SQLite 连接
│   └── templates/              # 内置流程模板
├── schemas/                    # JSON Schema 定义
├── flow-code.md
├── flow-mod.md
└── plan.md
```

---

## 8. MVP 实现优先级

### Phase 1：核心编辑器（最高优先）
1. React Flow 画布 + 4 种内置节点类型（不同样式）
2. 拖拽添加节点、手动连线
3. 右侧属性面板（编辑节点完整字段）
4. 边的条件表达式编辑
5. JSON 导出/导入

### Phase 2：后端存储 + 流程管理
6. FastAPI + SQLite 后端
7. 流程 CRUD API
8. 流程列表页面
9. 版本历史存储与查看

### Phase 3：高级功能
10. 内置研发流程模板（N1-N8）
11. 实时流程验证（孤立节点、缺少终止等）
12. 子流程支持
13. Python 骨架代码生成
14. Mermaid 图导出
15. 自定义节点类型

---

## 9. 关键设计决策记录

| 决策 | 选择 | 理由 |
|------|------|------|
| 编辑交互方式 | 拖拽式画布 | 直观、所见即所得，适合流程编排 |
| 前端框架 | React + React Flow | 社区大、文档好、成熟稳定 |
| 后端框架 | FastAPI + SQLite | 与现有项目一致，轻量易部署 |
| 节点数据模型 | 完整字段集 | 保留 flow-mod.md 的所有元数据，便于后续扩展 |
| 边条件定义 | 自由输入表达式 | 灵活度最高，适合高级用户 |
| 导出格式 | JSON + Python + Mermaid | 多格式覆盖不同使用场景 |
| 版本管理 | 后端 SQLite 存历史版本 | 无需用户手动管理，自动保存 |
| 子流程 | 支持 | 复杂流程必须分层，否则画布会过于复杂 |
| 流程验证 | 实时 | 编辑时即时反馈，减少导出后才发现问题 |
| 节点类型系统 | 可扩展 | 内置 4 类 + 支持自定义，兼顾开箱即用和灵活性 |

---

## 10. 待明确 / 后续迭代

- [ ] State Schema 的可视化编辑（目前条件表达式引用 state 字段，但 state 结构在哪定义？）
- [ ] 流程执行/调试（在编辑器中模拟运行流程，观察状态流转）
- [ ] 多人协作编辑
- [ ] 与现有 main.py LangGraph 运行时的深度集成
- [ ] 节点市场 / 插件系统
