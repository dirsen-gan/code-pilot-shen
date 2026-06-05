# LoRA 微调原理与实战：在单卡上微调大模型

## LoRA 解决了什么

全参微调 7B 模型显存需要 80GB+（梯度 + 优化器状态 + 激活），单张 4090（24GB）跑不动。LoRA（Low-Rank Adaptation）思路：**冻结原权重 W，只训练两个低秩矩阵 A、B**，让 ΔW = B @ A 近似全参微调的更新量。

```
原始线性层： y = x @ W
LoRA 改造： y = x @ W + (x @ A) @ B  # A: d×r, B: r×d, r 通常 8/16/32
```

参数量从 d² 降到 2dr，r=16 时大约只训 0.1%~1% 参数。**显存占用骤降 90%**，4090 单卡就能微调 Qwen2-7B / Phi-3 / Llama-3-8B。

## QLoRA：再压一刀

QLoRA = **4-bit 量化 base 模型** + LoRA。用 NF4（NormalFloat 4-bit）+ double quantization 把基础模型从 fp16 压到 4bit，显存再省 50%。代价是推理时反量化有少量精度损失，但在微调场景几乎察觉不到。

| 方案 | Qwen2-7B 显存占用 | 训练速度 | 精度 |
|---|---|---|---|
| 全参微调 | 80GB+ | 1x | 基准 |
| LoRA (fp16) | 18GB | ~1.2x | -0.5% |
| QLoRA (4bit) | 9GB | ~0.9x | -1% |

## 关键超参

- **rank (r)**：8/16/32/64。任务越复杂越大。SQL 抽取这种结构化任务 r=8 够；多轮对话风格迁移 r=32+
- **alpha**：缩放因子，常设 alpha = 2r。最终更新 = (alpha/r) × B @ A
- **target_modules**：默认只挂 q_proj/v_proj。想要效果好挂全部 linear（q/k/v/o + gate/up/down），代价是参数翻倍
- **dropout**：0.05~0.1，防止过拟合
- **学习率**：1e-4 ~ 3e-4，比全参微调（1e-5）大 10 倍

## peft + transformers 起步代码

```python
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
from transformers import BitsAndBytesConfig
import torch

bnb = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_compute_dtype=torch.bfloat16,
    bnb_4bit_use_double_quant=True,
)

model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen2-7B-Instruct",
    quantization_config=bnb,
    device_map="auto",
)
model = prepare_model_for_kbit_training(model)

lora = LoraConfig(
    r=16, lora_alpha=32, lora_dropout=0.05,
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj"],
    task_type="CAUSAL_LM",
)
model = get_peft_model(model, lora)
model.print_trainable_parameters()
# trainable params: 20,971,520 || all params: 7,635,615,744 || trainable%: 0.27
```

## 数据格式：Alpaca / ShareGPT

业界最通用两种：

```jsonl
# Alpaca 单轮（指令微调）
{"instruction": "把下面 SQL 转成自然语言", "input": "SELECT ...", "output": "查询用户表..."}

# ShareGPT 多轮（对话微调）
{"conversations": [
    {"from": "human", "value": "你好"},
    {"from": "gpt",   "value": "你好！有什么可以帮你的？"}
]}
```

训练脚本会把它们拼成模型对应的 chat template（Qwen 用 ChatML，Llama-3 用 `<|begin_of_text|>...`）。

## 常见坑

- **全 loss 训练 vs 仅 response loss**：默认 transformers Trainer 会对整个 prompt 算 loss，模型会学着复述 instruction。正解是 mask 掉 instruction 部分，只对 response token 算 loss
- **chat template 不匹配**：训练时用了 Llama 模板，推理时用 Qwen 模板，模型直接精神错乱
- **过拟合到 1k 条数据**：epoch 跑 5+，loss 降到 0.1 以下，看起来很美但泛化崩。500-2000 条数据 epoch=2~3 即可
- **adapter 合并后忘了保存 tokenizer**：`model.save_pretrained()` 只存权重，`tokenizer.save_pretrained()` 也得调，否则推理端加载不了
