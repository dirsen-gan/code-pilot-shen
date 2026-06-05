# 向量数据库选型 2026

## 市场现状（2026）

向量数据库市场从 2024 年的 17 亿美元涨到 2026 年预计 100 亿+。GitHub stars 排序：

| 数据库 | Stars | 语言 | 类型 |
|---|---|---|---|
| Milvus | 35K+ | C++ | 分布式专用 |
| Qdrant | 22K+ | Rust | 单机/集群专用 |
| Weaviate | 13K+ | Go | 云原生 |
| ChromaDB | 18K+ | Python | 嵌入式（轻量）|
| pgvector | 14K+ | C (PG ext) | 关系库扩展 |
| LanceDB | 4K+ | Rust | 嵌入式（列存）|

## 性能对比（2026 实测）

**延迟（10M 向量，1024 维）**

| DB | p50 latency | p99 latency | QPS @ 99% recall |
|---|---|---|---|
| Qdrant | 4ms | 12ms | 2800 |
| Milvus (GPU) | 6ms | 14ms | 4200 |
| Weaviate | 7ms | 16ms | 2200 |
| pgvector + IVF | 9ms | 22ms | 1800 |
| pgvectorscale | 5ms | 13ms | 3100 |
| ChromaDB | 12ms | 35ms | 800 |

**规模上限**

| DB | 适用规模 |
|---|---|
| ChromaDB | < 1M 向量（演示/原型）|
| pgvector | 10-50M（单机）|
| Redis Vector | 10-100M（受 RAM 限制）|
| Qdrant | 10M-1B（分布式）|
| Weaviate | 10M-1B（分布式）|
| Milvus | 100M-10B（K8s 部署）|
| Vespa | 10B+（Yahoo 级）|

## 选型决策矩阵

```
团队是否已经在用 PostgreSQL？
  ├─ 是 ──→ pgvector / pgvectorscale（零运维）
  └─ 否
      ├─ 数据量 < 1M ──→ ChromaDB（嵌入式起步）
      ├─ 数据量 1M-100M ──→ Qdrant（最佳性价比）
      ├─ 数据量 100M+ ──→ Milvus（K8s 集群）
      └─ 想用 SaaS ──→ Pinecone（最贵但最省心）
```

经验：**有 Postgres 选 pgvector，没有就选 Qdrant。Milvus 留给真大规模。**

## 各家深度评测

### ChromaDB
- **优点**：Python 嵌入式起步零配置，3 行代码上手
- **缺点**：> 1M 向量性能崩，不支持 ACID，集群弱
- **适合**：Code Pilot 这种 ~20 chunks 的演示/原型；本地开发期

```python
import chromadb
client = chromadb.PersistentClient(path="./.chroma")
collection = client.get_or_create_collection("my_docs")
collection.add(documents=["..."], embeddings=[[...]], ids=["1"])
hits = collection.query(query_embeddings=[[...]], n_results=4)
```

### Qdrant（最受欢迎的开源专用 DB）
- **优点**：Rust 写的，单机性能最强；filter 表达力强（数值范围/地理位置/字符串匹配）；HNSW 自研优化
- **缺点**：相对年轻，企业生态比 Milvus 弱
- **适合**：1M-100M 规模、对 latency 敏感的生产环境

```python
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams
qd = QdrantClient(url="http://localhost:6333")
qd.create_collection(
    collection_name="docs",
    vectors_config=VectorParams(size=1024, distance=Distance.COSINE),
)
qd.upsert(collection_name="docs", points=[...])
results = qd.search(
    collection_name="docs",
    query_vector=[...],
    query_filter=Filter(must=[FieldCondition(key="lang", match=MatchValue(value="zh"))]),
    limit=4,
)
```

### pgvector + pgvectorscale（如果用 Postgres）
- **优点**：完整 ACID + 可以和关系数据 join；运维成本接近零（DBA 已经会了）；pgvectorscale 用 StreamingDiskANN 后性能赶上专用 DB
- **缺点**：需要懂 Postgres 调优；HNSW 参数（m, ef_construction）需要手调
- **适合**：80% 的场景。除非真到亿级，pgvector 是默认选择

```sql
CREATE EXTENSION vector;
CREATE TABLE docs (
    id SERIAL PRIMARY KEY,
    text TEXT,
    embedding vector(1024)
);
CREATE INDEX ON docs USING hnsw (embedding vector_cosine_ops)
WITH (m = 16, ef_construction = 64);

SELECT id, text, embedding <=> '[...]' AS distance
FROM docs ORDER BY distance LIMIT 4;
```

### Milvus（重型选手）
- **优点**：分布式架构，billions 规模；GPU 加速索引；多种索引算法（IVF/HNSW/SCANN/DiskANN）
- **缺点**：架构复杂，依赖 etcd/Pulsar/MinIO；K8s 部署起步；运维门槛高
- **适合**：搜索引擎、广告系统、推荐系统等真大规模

### Pinecone（SaaS）
- **优点**：完全托管，免运维；起步 $70/月；BYOC（Bring Your Own Cloud）模式合规友好
- **缺点**：贵；锁定平台；privacy-sensitive 场景受限
- **适合**：团队没运维资源 / 想最快上线

## 混合检索（Hybrid Search）2026 必备

纯向量检索在生产中不够：用户查"GPT-4 v2.3"时，"v2.3" 这种精确字符串会被向量化模糊化掉。

**混合 = 向量检索（语义）+ BM25（关键词）+ metadata filter（结构化）**

| DB | 原生混合检索 |
|---|---|
| Weaviate | ✅ 内置 |
| Vespa | ✅ 内置 |
| Qdrant | ✅ 内置（v1.10+）|
| Pinecone | ✅ 增加了支持 |
| Milvus | ✅ 2.4+ 支持 |
| pgvector | ⚠️ 手工组合（pgvector + ts_vector + 加权）|
| ChromaDB | ❌ 不支持 |

如果项目要做 Agent memory 或多类型内容 RAG，**hybrid search 是非选项，必须有**。

## 索引算法速览

| 算法 | 内存 | 召回率 | 速度 | 备注 |
|---|---|---|---|---|
| **HNSW** | 高 | 99% | 极快 | 主流默认 |
| **IVF**（倒排）| 低 | 95-98% | 快 | 适合超大规模，调 nprobe |
| **DiskANN** | 极低 | 98% | 中 | 数据放 SSD，TB 级首选 |
| **暴力搜索** | 中 | 100% | 慢 | < 10K 向量直接用 |

## 常见坑

1. **维度不匹配** — 入库用 OpenAI 1536 维，查询用阿里 1024 维 → 报错或召回乱
2. **没归一化** — Cosine 相似度需要 L2 归一化，否则结果错
3. **Embedding 模型混用** — 同一个 collection 里塞了不同模型的向量 → 距离计算无意义
4. **chunk 太大** — 单个 chunk 2000+ token，召回片段语义被稀释
5. **chunk 太小** — 100 token / chunk，召回片段没上下文
6. **不监控召回质量** — 上线后只看请求量，不看 hit rate / MRR / nDCG，就是裸奔

## Code Pilot 实战选择

我们用 ChromaDB 因为：
- 演示规模（~20 chunks）远小于 ChromaDB 的甜点
- 嵌入式部署 = 单容器 = 部署最简单
- 团队后续若上量，向 pgvector 迁移成本低（结构相似）

**如果你们项目要上量** → 优先评估 pgvector / Qdrant，不要一开始就 Milvus。

[2026 详细 benchmark](https://callsphere.ai/blog/vector-database-benchmarks-2026-pgvector-qdrant-weaviate-milvus-lancedb)
