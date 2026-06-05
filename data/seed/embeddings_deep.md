# Embeddings 深入：向量化的秘密

## 什么是 Embedding

把文本/图片等非结构化数据映射为高维稠密向量，使语义相近的内容在向量空间中距离相近。

## 常用模型

| 模型 | 维度 | 特点 |
|------|------|------|
| OpenAI text-embedding-v3 | 256-3072 | 可变维度，多语言 |
| BGE-M3 | 1024 | 中文效果好，开源 |
| E5-large-v2 | 1024 | Sentence Transformers |
| Cohere Embed-v3 | 1024 | 多语言 |
| Jina Embeddings | 768 | 长文本（8K token） |

## 使用示例

```python
from openai import OpenAI
client = OpenAI(api_key="sk-xxx")
resp = client.embeddings.create(
    model="text-embedding-v3",
    input=["Python 编程入门", "怎样学 Python"]
)
# 两个向量的余弦相似度
import numpy as np
def cos_sim(a, b):
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))
```

## 评估 Embedding 质量
- MTEB (Massive Text Embedding Benchmark) 排行榜
- 用你的实际数据做准确率/召回率测试
- 余弦相似度阈值通常 0.5-0.8 为合理区间
