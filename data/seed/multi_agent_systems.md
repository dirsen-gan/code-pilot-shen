# 多智能体协作架构（Multi-Agent Systems）

## 为什么单 Agent 不够

单个 LLM Agent 处理简单任务很好，但面对复杂业务（学习陪练、代码生成、数据分析）会暴露三个短板：

1. **上下文窗口被吃完** — 一个 agent 同时记住 RAG / 工具列表 / 历史对话 / 当前思考，超过 32K 后注意力涣散
2. **prompt 互相干扰** — "你是一个出题官 + 同时也是讲师 + 同时是评估者…" 角色冲突，输出会偏向最近一条指令
3. **能力天花板低** — 通用模型在专门领域不如"专门 agent + 专门 prompt + 专门工具"

**多智能体的核心思想**：分而治之，每个 agent 只做一件事，通过 orchestrator 协调。

## 三种主流协作模式

### 1. Pipeline（流水线）

最简单。Agent A 输出 → Agent B 输入 → Agent C 输入 → 最终结果。

```
ProfilerAgent → PlannerAgent → ContentAgent → EvaluatorAgent
   生成画像      规划路径       讲解节点       评估理解
```

**适合**：步骤明确、依赖单向（如 Code Pilot 学习闭环）。
**坑**：上游错误会级联放大。

### 2. Hub-and-Spoke（中心辐射 / Orchestrator）

一个主 agent 负责拆任务、调子 agent、合并结果。

```
            Orchestrator
           /      |       \
    Researcher  Coder  Reviewer
```

**适合**：任务可拆分但子任务无依赖（并行加速）。
**坑**：orchestrator 的 prompt 很难写好，容易"想太多"或"想太少"。

### 3. Debate / Critic（辩论 / 批评）

多个 agent 轮流提案 + 互相反驳，直到收敛。

```
Agent A 提方案 → Agent B 找问题 → Agent A 改方案 → Critic 投票
```

**适合**：高质量要求（医疗诊断、法律分析、复杂代码）。
**坑**：成本高（多次调用），收敛速度看任务。

## 关键设计决策

| 决策点 | 选项 | 取舍 |
|---|---|---|
| 状态共享 | 全局 blackboard / 消息传递 / 局部记忆 | 共享越多上下文越乱，越少协作越难 |
| 错误处理 | 子 agent 失败 → 重试 / 升级 / 降级 | 必须给 orchestrator 异常路径 |
| 终止条件 | 步数上限 / token 上限 / 显式 finish | 一定要有，否则会无限循环 |
| 模型选型 | 全用大模型 vs 大小搭配 | 推理用大模型，分类/抽取用小模型省钱 |

## Code Pilot 实战示例

我们项目 5 个 Agent 的 BaseAgent 抽象：

```python
class BaseAgent:
    name: str = "base"
    provider_setting: str | None = None  # 指向 settings 中的字段名

    def __init__(self, llm: BaseLLM | None = None):
        self.llm = llm or LLMFactory.get(self._resolve_provider())
        self.system_prompt = load_system_prompt(self.name)

    async def run(self, user_input: str, **ctx) -> str:
        # 拼 system prompt + 历史消息（如果有）+ 用户输入
        messages = self._build_messages(user_input, **ctx)
        return await self.llm.generate(messages)

    async def stream(self, user_input: str, **ctx):
        messages = self._build_messages(user_input, **ctx)
        async for chunk in self.llm.generate_stream(messages):
            yield chunk

class ProfilerAgent(BaseAgent):
    name = "profiler"
    provider_setting = "PROFILER_LLM_PROVIDER"

class PlannerAgent(BaseAgent):
    name = "planner"
    provider_setting = "PLANNER_LLM_PROVIDER"
# ... 其他 3 个一样
```

每个 Agent 只重写 `name`（决定加载哪个 YAML prompt）和可选的 `provider_setting`（让用户在 .env 里给不同 agent 配不同模型）。**5 行代码新增一个 agent**。

## Anthropic 2026 多 Agent 报告 5 个发现

1. **拆分粒度 3-7 个最优** — 少了不解耦，多了协调成本爆炸
2. **角色边界要硬** — system prompt 第一句必须是 "你只做 X，绝不做 Y"
3. **共享只共享必要** — agent 之间传 JSON 比传整段对话更稳
4. **观测必须埋点** — 每个 agent 的输入/输出/耗时/token 数都要记录，否则坏了根本不知道哪个 agent 出问题
5. **fallback 链是底线** — 主 agent 挂了能切备用 agent，备用挂了能直接回降级答案

## 框架选型

| 框架 | 风格 | 评价 |
|---|---|---|
| **LangGraph** | 显式状态机 + 节点边 | 控制力最强，调试友好，2026 主流选择 |
| **CrewAI** | 角色 + 任务编排 | 上手快，适合 demo，复杂场景受限 |
| **AutoGen**（Microsoft） | 多 agent 自由对话 | 研究友好，生产部署需要包装 |
| **OpenAI Swarm**（实验性）| 极简 handoff | 概念清晰，能力弱 |
| **裸写**（推荐 Code Pilot 这种规模） | 自己定义 BaseAgent + orchestrator | 轻量、可控、不锁定框架 |

经验法则：**Agent 数 ≤ 6** 自己写；**>10** 用 LangGraph；**多团队协作**才上 CrewAI。

## 调试与监控

- **每个 Agent 的 IO 都落 SQLite/Postgres** — 出问题能回放
- **加 trace ID** — 一次用户请求的所有 agent 调用串起来
- **失败 case 入回归集** — 修了之后跑一遍确认不再出现
- **成本仪表盘** — 按 agent 维度统计 token 消耗，发现"某个 agent 在烧钱"

## 常见误区

1. **Agent 越多越好** — 错。每多一个 agent，就多一处上下文丢失风险。从 3 个开始，按需加。
2. **让 agent 自己决定调用谁** — 不稳定。orchestrator 的路由逻辑写硬编码（switch / state machine）比让 LLM 决定靠谱 10 倍。
3. **共享一个大 system prompt** — 角色冲突。每个 agent 独立 prompt，别合并。
4. **没有终止条件** — 会无限循环。永远设步数 + token 双上限。
5. **不做幂等设计** — 重试时重复消费副作用。所有写操作打 idempotency key。

## 下一步

读 LangGraph 官方教程的 multi-agent 章节，跑通 Hierarchical Agent Teams 例子，对比和裸写的差异。决定项目用哪个的关键是：**调试和回滚的便利度**，而不是模型能力。
