# GAN 核心：生成对抗网络

## 核心思想

生成器 G 和判别器 D 相互博弈：
- G 从噪声生成假样本，目标是骗过 D
- D 区分真/假样本，目标是识破 G

```
噪声 z → Generator → 假样本 ──→ Discriminator → 真/假
                            真实样本 ──→
```

## 训练过程

```python
for epoch in range(epochs):
    # 1. 训练判别器
    real_pred = D(real_images)
    fake_images = G(noise)
    fake_pred = D(fake_images.detach())
    D_loss = -(log(real_pred) + log(1 - fake_pred))

    # 2. 训练生成器
    fake_pred = D(fake_images)
    G_loss = -log(fake_pred)  # 希望 D 误判
```

## GAN 变体

| 变体 | 特点 |
|------|------|
| DCGAN | 用 CNN 的 GAN |
| WGAN | 用 Wasserstein 距离，训练更稳定 |
| CGAN | 条件 GAN，可控制生成内容 |
| CycleGAN | 无配对图像风格迁移 |
| StyleGAN | 控制生成图像的风格属性 |

## 常见问题
- 模式崩塌：G 只生成少数几种样本
- 训练不稳定：D 太强 G 学不到，D 太弱梯度消失
- 评估困难：没有像分类任务那样明确的评价指标
