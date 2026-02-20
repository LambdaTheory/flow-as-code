from typing import TypedDict, Optional, Literal

from langgraph.graph import StateGraph, END
from langgraph.types import interrupt, Command
from langgraph.checkpoint.sqlite import SqliteSaver  # 需要 langgraph-checkpoint-sqlite
# pip install langgraph langgraph-checkpoint-sqlite

class State(TypedDict, total=False):
    input: str
    plan: str
    code_patch: str
    test_passed: bool
    risk_level: Literal["low", "high"]
    approved: bool

# ---- Nodes ----

def plan_node(state: State) -> State:
    # TODO: 用 LLM 生成计划
    return {"plan": f"Plan for: {state['input']}"}

def codegen_node(state: State) -> State:
    # TODO: 用 LLM 生成/修改代码（产出 patch / PR diff）
    return {"code_patch": "diff --git a/... (patch here)"}

def test_node(state: State) -> State:
    # TODO: 运行测试/静态检查/回归；这里用占位
    passed = True  # 替换为真实测试结果
    return {"test_passed": passed}

def risk_node(state: State) -> State:
    # TODO: 风险评分（例如改动范围、权限、触达生产等）
    risk = "high" if not state.get("test_passed", False) else "low"
    return {"risk_level": risk}

def approval_node(state: State) -> State:
    # 触发人工审批：把要审批的信息抛给调用方
    payload = {
        "plan": state.get("plan"),
        "risk_level": state.get("risk_level"),
        "code_patch": state.get("code_patch"),
    }
    decision = interrupt(payload)  # 等待外部输入
    # decision 由你在恢复时提供，例如 {"approved": True}
    return {"approved": bool(decision.get("approved", False))}

# ---- Routers ----

def after_test_router(state: State) -> str:
    return "risk" if state.get("test_passed") else "codegen"

def after_risk_router(state: State) -> str:
    return "approval" if state.get("risk_level") == "high" else END

def after_approval_router(state: State) -> str:
    return END if state.get("approved") else "codegen"

# ---- Build graph ----

g = StateGraph(State)
g.add_node("plan", plan_node)
g.add_node("codegen", codegen_node)
g.add_node("test", test_node)
g.add_node("risk", risk_node)
g.add_node("approval", approval_node)

g.set_entry_point("plan")
g.add_edge("plan", "codegen")
g.add_edge("codegen", "test")

g.add_conditional_edges("test", after_test_router, {"risk": "risk", "codegen": "codegen"})
g.add_conditional_edges("risk", after_risk_router, {"approval": "approval", END: END})
g.add_conditional_edges("approval", after_approval_router, {END: END, "codegen": "codegen"})

# ---- Persistence (checkpoint) ----
with SqliteSaver.from_conn_string("flow.db") as memory:
    app = g.compile(checkpointer=memory)

    # ---- Run (stream 模式查看每步) ----
    config = {"configurable": {"thread_id": "t-001"}}
    for event in app.stream({"input": "修复登录报错并加回归测试"}, config=config):
        for node, output in event.items():
            print(f"[{node}] {output}")

    # 检查是否有 interrupt（人工审批）
    snapshot = app.get_state(config)
    if snapshot.next:
        print(f"\n⏸ 等待人工审批，中断于: {snapshot.next}")
        decision = {"approved": True}
        for event in app.stream(Command(resume=decision), config=config):
            for node, output in event.items():
                print(f"[{node}] {output}")
