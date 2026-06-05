# Prompt 工程 2026 实战指南

## 它从"小技巧"变成了"工程纪律"

2024 年之前，prompt 工程基本是"加 emoji 让模型更努力"这种玄学。2026 年，市场规模 ~70 亿美元、CAGR 33%，专门职位有了，工具链有了，标准也有了。

**核心心智转变**：
- 旧：写 prompt 是为了避免幻觉
- 新：**Context Engineering**（情境工程）—— 设计模型看到的所有信息（系统指令、对话历史、RAG 文档、可用工具、示例）的内容、顺序与优先级

Anthropic 把它列为"构建可靠 Agent 的核心学科"。

## Chain-of-Thought (CoT) — 还能用，但有例外

CoT 让模型一步步推理：「先… 然后… 因此…」。在标准模型上做难题，CoT 能在 MMLU-Pro 上提升 19 分。

**2026 年关键变化**：**reasoning 模型不要加 CoT**！

| 模型类型 | 例子 | 是否加 CoT |
|---|---|---|
| 标准模型 | GPT-4o, Claude Sonnet, Qwen-Plus | **加** |
| 推理模型 | o-series, Claude Extended Thinking, Gemini Thinking | **不加**（已经内置）|

给推理模型说 "think step by step" 就像让一个正在思考的人请开始思考 —— 浪费 token 还可能干扰它内部的推理流程。

## ReAct：推理 + 行动

CoT 只能用模型已有知识。**ReAct**（Reasoning + Acting）让模型穿插使用工具：

```
Thought: 我需要查 2026 年最新的 vector DB 性能数据
Action: web_search("vector database benchmark 2026")
Observation: [搜索结果]
Thought: Qdrant p50 latency 4ms，最快。但用户场景是 RAG…
Action: read_doc("rag_engineering.md")
Observation: [文档内容]
Thought: 综合两个信息源，结论是…
Final Answer: ...
```

ReAct + CoT 组合是 2026 年 agentic 工作流的事实标准。

## Agentic 三大模式

| 模式 | 工作方式 | 适合场景 |
|---|---|---|
| **ReAct** | 想 → 选工具 → 看结果 → 再想 | 探索式任务（研究、调试）|
| **Plan-and-Execute** | 先出完整计划 → 顺序执行 → 修计划 | 步骤可预知（数据 ETL、代码生成）|
| **Reflection** | 完成 → 自评 → 不达标重做 | 质量敏感（写作、复杂代码）|

## DSPy：让 prompt 自动优化

Stanford NLP 的 DSPy 把 prompt 工程从"写文字"变成"写代码"：

```python
import dspy

class RAGModule(dspy.Signature):
    """根据上下文回答问题。"""
    context = dspy.InputField()
    question = dspy.InputField()
    answer = dspy.OutputField(desc="简洁回答，少于 50 字")

# 你只声明输入输出 + 给 20 条标注数据
optimizer = dspy.MIPROv2(metric=dspy.evaluate.answer_match)
optimized_prompt = optimizer.compile(
    student=RAGModule,
    trainset=labeled_examples,
)
# DSPy 自己生成 + 测试 + 选最优 prompt
```

斯坦福官方数据：在 RAG 和分类任务上 DSPy 比手写 prompt 提升 **10-40%**。

## 7 条 2026 实战准则

1. **正面表述，不要负面** —— "只用真实数据" 比 "不要用 mock 数据" 效果稳定得多。这是粉色大象问题：跟模型说"别想粉色大象"，它就一定会想。

2. **关键信息放两端** —— 中间位置的信息容易被忽略（lost in the middle）。把关键约束放在 prompt 的开头或结尾。

3. **Role prompting 别滥用** —— 创造性任务有效（"你是一个诗人"），但分类/事实问答几乎无效，别 cargo-cult。

4. **模型特定格式** ——
   - Claude → XML 标签：`<task>...</task>`
   - GPT → JSON schema 简洁字段
   - Qwen → 中文系统提示效果更好

5. **Prompt 当代码管** —— 版本化、测试、度量。
   - PromptFoo（开源测试框架）
   - LangSmith（追踪 + 评估）
   - Braintrust（A/B 测 + 统计显著性）
   - 最低 20 条多样测试用例：happy path + 边缘 + 对抗输入

6. **Few-shot 选有代表性的** —— 3-5 个高质量示例 > 20 个普通示例。多样性比数量重要。

7. **Multi-agent 是新前沿** —— 单 agent 处理不了的任务，用 orchestrator 拆分 → 专家 agent → critic 综合。Anthropic 2026 报告称之为「single-agent 到 multi-agent 的转折年」。

## Prompt 模板示例（Claude 友好）

```xml
<task>
你是一个代码评审者。审查下面的 Python 函数，找出 bug 和性能问题。
</task>

<input>
def find_duplicates(items):
    dups = []
    for i in range(len(items)):
        for j in range(len(items)):
            if i != j and items[i] == items[j] and items[i] not in dups:
                dups.append(items[i])
    return dups
</input>

<requirements>
1. 列出所有问题（按严重性排序）
2. 给出修复后的代码
3. 解释复杂度变化
</requirements>

<output_format>
JSON 对象：{ "issues": [...], "fixed_code": "...", "complexity": "..." }
不要包裹 markdown 代码块。
</output_format>
```

## 常见反模式

- **问"你能不能…"** —— 模型会礼貌答能，没真做。直接说"做这件事："
- **嵌套 5 层条件** —— "如果是 A 就 B，但如果同时是 C 就 D 除非 E …" → 拆成多次调用
- **要求 1000 字精确长度** —— LLM 不会数字。改"约 1 段，3-5 句"
- **不给输出格式** —— 让模型自由发挥 = 让你下游解析地狱。永远说清要 JSON / Markdown / 纯文本

## 2026 写好 prompt 的最小流程

1. 写一版 v1，跑 10 条测试用例
2. 标记哪些失败、为什么
3. 加 1-2 个针对性 few-shot 示例
4. 重测，记录通过率
5. 通过率 > 90% 入产，加监控
6. 失败 case 持续回流到测试集

把 prompt 当代码，不是当玄学。
