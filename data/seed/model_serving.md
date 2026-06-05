# 模型部署与服务

## 部署方案对比

| 方案 | 延迟 | 吞吐 | 复杂度 |
|------|------|------|--------|
| Flask/FastAPI 包装 | 中 | 低 | 低 |
| TorchServe | 低 | 中 | 中 |
| Triton Inference Server | 极低 | 极高 | 高 |
| vLLM | 极低 | 极高 | 中 |
| Ollama | 中 | 低 | 极低 |

## vLLM

PagedAttention 内存管理，吞吐提升数倍：

```python
from vllm import LLM
llm = LLM(model="Qwen/Qwen2-7B-Instruct")
outputs = llm.generate(["Hello, how are you?"])
```

## 关键优化
- **KV Cache**：缓存已计算的 Key/Value，避免重复计算
- **Continuous Batching**：动态组批提升 GPU 利用率
- **量化**：INT8/INT4 推理减少显存
- **Tensor Parallelism**：多 GPU 并行推理
- **Speculative Decoding**：小模型草稿 + 大模型验证

## 监控指标
- Time to First Token (TTFT)
- Tokens Per Second (TPS)
- GPU 利用率
- 请求排队时间
- 错误率
