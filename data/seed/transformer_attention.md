# Transformer 与自注意力机制：从直觉到工程

## 为什么 Transformer 取代了 RNN

RNN/LSTM 的两个致命短板：

| 问题 | RNN/LSTM | Transformer |
|---|---|---|
| 长程依赖 | 信息在序列中传递衰减 | 任意位置直接注意 |
| 并行性 | 必须串行（依赖前一时刻）| 整段序列并行计算 |
| 训练速度 | 慢（GPU 利用率低）| 快（矩阵乘法吃满 GPU）|

2017 年 *Attention Is All You Need* 论文用一句话总结：**"我们扔掉了 recurrence，只用 attention。"**

## 自注意力的核心：QKV

每个 token 同时扮演三种角色：

- **Query (Q)**：我在问什么
- **Key (K)**：我有什么标签可以被找到
- **Value (V)**：如果被选中，我贡献的内容

公式：

```
Attention(Q, K, V) = softmax(QKᵀ / √d_k) V
```

直觉理解：
1. `QKᵀ` — 每个 query 和所有 key 的相似度（打分）
2. `/ √d_k` — 防止点积过大导致 softmax 梯度消失
3. `softmax` — 归一化成"注意力权重"（和为 1）
4. `× V` — 用权重加权所有 value，得到新表示

## 多头注意力（Multi-Head）

单头注意力只能学一种"关注模式"。多头就是把 Q/K/V 切成 h 份并行算，每份学不同的关系（语法/语义/位置等），最后拼接。

```python
import torch
import torch.nn as nn

class MultiHeadAttention(nn.Module):
    def __init__(self, d_model=512, n_heads=8):
        super().__init__()
        self.d_k = d_model // n_heads
        self.n_heads = n_heads
        self.Wq = nn.Linear(d_model, d_model)
        self.Wk = nn.Linear(d_model, d_model)
        self.Wv = nn.Linear(d_model, d_model)
        self.Wo = nn.Linear(d_model, d_model)

    def forward(self, x):
        B, T, _ = x.shape
        # split into heads: (B, T, h, d_k) -> (B, h, T, d_k)
        Q = self.Wq(x).view(B, T, self.n_heads, self.d_k).transpose(1, 2)
        K = self.Wk(x).view(B, T, self.n_heads, self.d_k).transpose(1, 2)
        V = self.Wv(x).view(B, T, self.n_heads, self.d_k).transpose(1, 2)
        scores = (Q @ K.transpose(-2, -1)) / (self.d_k ** 0.5)
        attn = scores.softmax(dim=-1)
        out = (attn @ V).transpose(1, 2).contiguous().view(B, T, -1)
        return self.Wo(out)
```

## 位置编码：Transformer 怎么知道顺序

Self-attention 本身对位置无感（打乱输入顺序结果不变）。两种主流方案：

| 方案 | 模型 | 特点 |
|---|---|---|
| 正弦位置编码（Sinusoidal）| 原始 Transformer | 固定函数，可外推到训练未见过的长度 |
| 学习式（Learned）| BERT / GPT-2 | 当成 embedding 学，超长序列泛化差 |
| **RoPE**（Rotary）| LLaMA / Qwen / DeepSeek | **2024-26 主流**，相对位置 + 外推友好 |
| ALiBi | BLOOM | 注意力分数加距离惩罚，外推强 |

**RoPE 直觉**：把 Q/K 在每个频率维度上旋转一个角度，角度与位置成正比。两个 token 的内积自动包含相对位置信息，绝对位置无关。

## 三种主流架构

| 架构 | 代表 | 用途 |
|---|---|---|
| **Encoder-only** | BERT, RoBERTa | 理解类任务（分类/NER），双向注意力 |
| **Decoder-only** | GPT, LLaMA, Qwen | 生成类任务，单向（因果）注意力 |
| **Encoder-Decoder** | T5, BART, mT5 | 翻译/摘要，跨注意力连两端 |

**2024-26 趋势：decoder-only 几乎一统天下**。理由：
- 通用生成能力更强（写代码、对话、推理统一框架）
- 训练数据对齐更简单（next-token prediction）
- 推理时 KV-cache 复用率高

## 计算与内存：长上下文的瓶颈

注意力的复杂度是 **O(L²)**（L = 序列长度）。32K 上下文相比 4K，计算和显存都涨 64 倍。

工程优化：

| 技术 | 原理 | 收益 |
|---|---|---|
| **FlashAttention v2/v3** | tile-based 计算 + 减少 HBM 读写 | 2-4x 加速 + 显存降一半 |
| **GQA**（Grouped-Query Attention）| 多个 query head 共享 K/V head | KV-cache 减少 4-8x |
| **MLA**（Multi-head Latent Attention）| KV 投影到低秩空间 | DeepSeek-V3 KV-cache 压缩 90%+ |
| **滑动窗口注意力** | 每个 token 只看附近 W 个 | 突破 O(L²) |
| **FlexAttention** | PyTorch 2.5+ 提供，自定义 mask | 灵活组合各种注意力变种 |

## 推理优化关键路径

**第一阶段：prefill** —— 处理整个 prompt（高并行）。
**第二阶段：decode** —— 逐个生成 token（带宽受限，主要瓶颈）。

KV-cache 是核心：把已计算的 K/V 缓存起来，每生成一个新 token 只算它的 Q × 已有 KV。否则每个新 token 都要重算整段。

```python
# 简化伪代码：带 KV-cache 的生成
def generate(model, prompt, max_new=100):
    kv_cache = None
    tokens = tokenize(prompt)
    for _ in range(max_new):
        logits, kv_cache = model(tokens[-1:], kv_cache=kv_cache)
        next_token = logits[-1].argmax()
        tokens.append(next_token)
        if next_token == EOS: break
    return tokens
```

## 常见误区

1. **以为 Transformer = LLM** — Transformer 是架构，LLM 是大模型。BERT 也是 transformer 但不是 LLM。
2. **认为 attention 必须是软的** — Sparse attention（如 BigBird、Mistral）只算部分位置，能扩到百万级上下文。
3. **混淆参数量与上下文** — 7B 是模型参数，32K 是能处理的最长输入，两者无关。
4. **忽视 tokenizer** — 同样 4096 token 在 GPT-4 是 ~3000 中文字，在 Qwen 是 ~5000，影响推理成本。
5. **不区分 pre-training 和 instruction-tuning** — 前者学语言，后者学如何"被指令"。两阶段产物用法完全不同。

## 推荐路线

1. **看一遍** — Andrej Karpathy 的 "Let's build GPT from scratch" 视频（YouTube）
2. **手撕一次** — 自己用 numpy 实现 100 行 self-attention，跑一个最小 demo
3. **读论文** — Attention Is All You Need + LLaMA 1/2/3 + GPT-3 + DeepSeek-V3
4. **跑一个微调** — Qwen-7B + LoRA + 自己 100 条数据，体感参数量影响

理解 Transformer 是理解 2024+ 所有 AI 工程的钥匙。
