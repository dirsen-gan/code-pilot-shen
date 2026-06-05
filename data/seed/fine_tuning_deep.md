# 模型微调深入：LoRA / QLoRA 实战

## 什么时候需要微调
- 基础模型在新领域表现差
- 需要特定风格/格式输出
- 知识截止时间导致信息过时
- 成本控制（小模型+微调 vs 大模型推理）

## LoRA 原理

在原有权重旁加低秩矩阵，只训练增量部分：

```
y = x @ W + (x @ A) @ B
# A: d×r, B: r×d, r 通常 8/16/32
```
- 可训练参数只有 0.1%~1%
- 一个 base 模型可以挂多个 LoRA adapter

## QLoRA

比 LoRA 更进一步：把 base 模型 4-bit 量化 + LoRA 训练：
- 70B 模型在 48GB GPU 上就能微调
- 精度损失通常 < 1%
- 用 bitsandbytes 库实现

## 微调数据格式

```json
[
  {"instruction": "解释{主题}", "input": "装饰器", "output": "装饰器是Python中用于修改函数行为的语法糖..."},
  {"instruction": "写一个{语言}{任务}", "input": "Python 斐波那契", "output": "def fib(n):\n    ..."}
]
```

## 关键超参数
| 参数 | 作用 | 常见值 |
|------|------|--------|
| r (rank) | LoRA 秩 | 8-64 |
| alpha | 缩放因子 | 16-32 |
| learning_rate | 学习率 | 1e-4 ~ 5e-5 |
| epochs | 训练轮数 | 2-5 |
| lora_dropout | 正则化 | 0.05-0.1 |
