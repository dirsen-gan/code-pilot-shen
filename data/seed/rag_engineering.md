# RAG 工程化：从向量召回到 Rerank 进阶

## 为什么需要 RAG

LLM 有三个天然短板：知识截止日期、私有领域不懂、容易幻觉。RAG（Retrieval-Augmented Generation）思路：**先检索，再生成**。把外部知识库切片 + 向量化 + 检索到的相关片段拼进 prompt，让模型基于事实回答。

工程上 RAG = 向量库 + Embedding 模型 + 召回逻辑 + Prompt 注入 + （可选）Rerank。

## 切块策略（Chunking）

切片大小直接决定召回质量。三种常见策略：

| 策略 | 适用场景 | 缺点 |
|---|---|---|
| 固定窗口 + overlap | Markdown / 通用文本 | 可能切断语义单元 |
| 按 Markdown 标题 | 结构化文档 | 需要文档结构清晰 |
| 语义切块（语义相似度） | 长篇连续文本 | 计算开销大 |

经验值：**chunk_size 500~1000，overlap 100~200**。太小召回片段语义不全，太大单条 chunk 信息密度被稀释。中文按字符算，英文按 token 算（用 tiktoken）。

## Embedding 模型选型

| 模型 | 维度 | 中文 | 多语言 | 备注 |
|---|---|---|---|---|
| OpenAI text-embedding-3-small | 1536 | 一般 | 强 | 商用通用 |
| OpenAI text-embedding-3-large | 3072 | 一般 | 强 | 精度更高 |
| 阿里 text-embedding-v3 | 1024 | **强** | 强 | DashScope，国内首选 |
| BAAI bge-large-zh-v1.5 | 1024 | **极强** | 中 | 开源，可本地部署 |
| BAAI bge-m3 | 1024 | 强 | 极强 | 支持稀疏+稠密+多向量 |

业务建议：**中文场景首选 bge-m3 或 DashScope text-embedding-v3**。OpenAI 的多语言模型在中文长尾词上偶尔翻车。

## 向量库选型

| 库 | 部署 | 适合规模 | 特点 |
|---|---|---|---|
| ChromaDB | 嵌入式 / Server | <100w 条 | 上手最快，单文件 sqlite |
| Qdrant | 自建 / Cloud | 千万级 | Rust 写，性能强，元数据过滤好 |
| Milvus | 集群 | 亿级 | 工业级，运维重 |
| Pinecone | SaaS | 任意 | 开箱即用，按量计费 |
| pgvector | PostgreSQL 插件 | 千万级 | 复用现有 PG，事务一致 |

POC 阶段直接用 ChromaDB：`PersistentClient(path=...)` 一行起步，metadata={"hnsw:space": "cosine"} 选距离度量。生产再迁 Qdrant 或 pgvector。

## 召回质量度量

不能光看「分数高就是好」，要建评测集：

- **Hit Rate@K**：相关 chunk 在前 K 个结果里的比例
- **MRR (Mean Reciprocal Rank)**：相关结果第一次出现的排名倒数的平均
- **NDCG@K**：考虑相关性等级的归一化折损累计增益

实操：人工标 50~100 条 (query, 期望 chunk_id) → 跑评测 → 调切块大小 / embedding 模型 / top_k。**没评测集的 RAG 调优都是瞎调**。

## Rerank：召回精度的核武器

Embedding 是双塔（query 和 doc 独立编码），快但精度有限。Rerank 是交叉编码器（query + doc 一起喂模型）：

```
Embedding 召回：top-50 候选（快，1ms）
       ↓
Rerank 精排：从 50 选 top-5（准，但慢，~50ms）
       ↓
塞进 prompt 给 LLM
```

主流 reranker：

- **bge-reranker-v2-m3**：BAAI 出品，中英都强，0.5B 参数，T4 上跑得动
- **Cohere Rerank**：API 调用，效果好但要钱
- **Jina reranker**：开源，多语言

Qwen + bge-rerank-v2-m3 这个组合在中文 RAG 上几乎是无脑选择。Rerank 后 NDCG@5 通常能从 0.6 拉到 0.85+。

## Query 改写

用户提问往往口语、含代词、缺关键词。直接拿原 query 去召回精度差。三种改写策略：

1. **HyDE**：让 LLM 先「假设」一个答案，用假设答案去召回（向量更接近真实文档）
2. **多查询扩展**：让 LLM 把一个问题改写成 3 个不同表达，3 路召回 union
3. **历史压缩**：多轮对话里把"它/上面那个"代词解析掉，再做检索

代价是每次额外调一次 LLM（~500 token），但精度收益显著。

## 完整 RAG 调用链（生产形态）

```
用户 query
  ↓ Query 改写 (LLM, 可选)
  ↓ Embedding (text-embedding-v3)
  ↓ 向量召回 (ChromaDB, top-20)
  ↓ Rerank (bge-reranker-v2-m3, top-4)
  ↓ Prompt 拼装（system + 4 个 chunk + query）
  ↓ LLM 生成（流式）
最终答案
```

## 常见坑

- **没做 chunk 重复检测**：同一份 PDF 入库两次，召回全是重复内容
- **metadata 没存来源**：模型答完没法引用，用户看不到出处
- **prompt 里把 chunk 顺序写死**：模型对位置敏感，重要 chunk 放最后（recency bias）
- **召回数量不够**：top_k=2 太少，LLM 没足够信息；top_k=20 太多，prompt 爆了
- **不做相关性阈值过滤**：score=0.1 的烂 chunk 也塞进去，反而干扰生成
