# Stable Diffusion 核心：文生图原理与实战

## 扩散模型直觉

正向过程：逐步加噪直到纯噪声
反向过程：学习从噪声中还原图像

```python
from diffusers import StableDiffusionPipeline
pipe = StableDiffusionPipeline.from_pretrained("runwayml/stable-diffusion-v1-5")
image = pipe("a cat sitting on a laptop, digital art").images[0]
```

## LoRA 在图像生成中的应用

用 5-20 张图片就能教 SD 一个新概念（特定人脸/风格/物体）：
- Kohya SS GUI 训练
- CivitAI 社区分享海量 LoRA
- 一个 checkpoint 可同时加载多个 LoRA

## 提示词工程

| 手法 | 示例 |
|------|------|
| 正负提示词 | `masterpiece, 1girl` + `nsfw, lowres` |
| 权重 | `(cat:1.2)` 加强，`(dog:0.8)` 减弱 |
| 风格指定 | `by Studio Ghibli, oil painting` |
| 质量标签 | `8k, highly detailed, sharp focus` |

## 重要参数
- Steps：采样步数，20-30 通常够
- CFG Scale：提示词相关性，7-9 常用
- Seed：固定种子可复现同一张图
- Sampler：DPM++ 2M Karras 效果和速度平衡好
