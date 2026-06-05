# PyTorch 核心：动态计算图的深度学习框架

## 为什么 PyTorch
- 动态计算图（Define-by-Run），调试友好
- Pythonic API
- 学术界和工业界广泛采用
- 生态丰富（TorchVision/TorchText/TorchAudio）

## 张量基础

```python
import torch

x = torch.tensor([[1., 2.], [3., 4.]])
y = torch.randn(2, 2)  # 标准正态分布
z = x @ y  # 矩阵乘法
z = z.cuda()  # 移到 GPU
```

## 自动微分

```python
x = torch.tensor(2.0, requires_grad=True)
y = x ** 3 + 2 * x
y.backward()  # dy/dx = 3x^2 + 2 = 14
print(x.grad)  # 14.0
```

## 训练循环

```python
model = MyModel().to('cuda')
optimizer = torch.optim.Adam(model.parameters(), lr=0.001)
criterion = nn.CrossEntropyLoss()

for epoch in range(epochs):
    for X, y in train_loader:
        optimizer.zero_grad()
        loss = criterion(model(X), y)
        loss.backward()
        optimizer.step()
```

## 常见注意事项
- `model.train()` / `model.eval()` 影响 Dropout/BN 行为
- `with torch.no_grad()` 推理时关闭梯度追踪
- `torch.save` 保存 state_dict 而非整个模型
- 混合精度训练 `torch.cuda.amp` 节省显存
