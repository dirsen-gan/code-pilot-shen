# LangChain 核心：LLM 应用开发框架

## 核心概念

LangChain 解决 LLM 应用的"管道化"问题：把一个对话拆解为链式处理流程。

```python
from langchain.chat_models import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain.schema import StrOutputParser

prompt = ChatPromptTemplate.from_template("用{language}解释：{concept}")
model = ChatOpenAI(model="gpt-4o-mini")
chain = prompt | model | StrOutputParser()

result = chain.invoke({"language": "Python", "concept": "装饰器"})
```

## LCEL (LangChain Expression Language)

使用 `|` 管道操作符串联组件：

```python
chain = (
    prompt
    | model
    | output_parser
    | (lambda x: x.upper())  # 可插自定义函数
)
```

## 主要模块

| 模块 | 用途 |
|------|------|
| Model I/O | LLM/Chat 模型封装 |
| Retrieval | RAG 相关（文档加载/分割/向量化/检索） |
| Chains | 链式调用组合 |
| Agents | LLM 决策 + 工具调用 |
| Memory | 对话历史管理 |
| Callbacks | 日志/监控钩子 |

## 常见陷阱
- LangChain 抽象层多，调试困难——能用原生 SDK 就不加层
- 链式调用中间值不透明——加 callback 打印
- 版本迭代快，API 不稳定——锁定版本号
