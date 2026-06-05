# 计算机视觉核心：让机器看懂图像

## 核心任务

| 任务 | 描述 |
|------|------|
| 图像分类 | 这张图是什么 |
| 目标检测 | 图里有什么、在哪（BBox） |
| 语义分割 | 每个像素属于哪类 |
| 实例分割 | 每个物体实例的像素掩码 |
| 姿态估计 | 人体关节点定位 |

## CNN 经典架构

```
LeNet → AlexNet → VGG → GoogLeNet → ResNet → EfficientNet → ViT
```

## ResNet 关键创新

残差连接解决深层网络退化问题：

```python
class ResidualBlock(nn.Module):
    def __init__(self, channels):
        super().__init__()
        self.conv = nn.Sequential(
            nn.Conv2d(channels, channels, 3, padding=1),
            nn.BatchNorm2d(channels),
            nn.ReLU(),
            nn.Conv2d(channels, channels, 3, padding=1),
        )

    def forward(self, x):
        return x + self.conv(x)  # 残差连接
```

## YOLO 系列

目标检测的工业标准：
- YOLOv8/v9/v10：Ultralytics 维护
- 单次前向传播即可输出所有 bbox
- 实时性能（30+ FPS）

## ViT (Vision Transformer)

把图像分割为 patch，当作 token 序列输入 Transformer。大数据集上超越 CNN，但小数据集 CNN 仍占优。
