# LangGraph 核心：有状态的 Agent 图

## 为什么要 LangGraph

传统 Chain 是线性的，Agent 交互需要循环 + 条件分支 + 状态持久化。
LangGraph 把 Agent 建模为有向图：节点是处理步骤，边是控制流。

```python
from langgraph.graph import StateGraph
from typing import TypedDict

class State(TypedDict):
    messages: list
    next_step: str

graph = StateGraph(State)
graph.add_node("agent", agent_node)
graph.add_node("tools", tool_node)
graph.add_conditional_edges("agent", router, {"tools": "tools", "end": END})
graph.add_edge("tools", "agent")  # 工具结果返回 Agent
graph.set_entry_point("agent")
app = graph.compile()
```

## 核心概念

| 概念 | 说明 |
|------|------|
| State | 在各节点间传递的共享状态 |
| Node | 处理函数，读/写 State |
| Edge | 普通边 (固定) 或 条件边 (动态路由) |
| Checkpointer | 状态持久化（支持人类介入和回退） |

## 人类介入 (Human-in-the-Loop)

```python
graph.compile(checkpointer=MemorySaver(), interrupt_before=["tool_node"])
# 在工具执行前暂停，等待人工审批
```
