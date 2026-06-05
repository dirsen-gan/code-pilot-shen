# 线性代数直观理解（AI 视角）

## 为什么 AI 离不开线性代数

神经网络本质是一连串矩阵乘法 + 非线性激活。理解线性代数才能：

- 看懂 transformer 的 Q/K/V 矩阵
- 理解 embedding 为什么是"向量"
- 调试梯度爆炸/消失
- 实现自注意力机制

## 核心概念的几何图像

### 向量

向量不是"一列数字"，而是空间中的一支箭头。在 NLP 里，每个词被映射到一个高维向量空间，**语义相近的词在空间中距离更近**。

```python
import numpy as np

king = np.array([0.5, 0.8, 0.1])
queen = np.array([0.5, 0.7, 0.2])
banana = np.array([-0.3, 0.1, 0.9])

# 余弦相似度衡量语义接近
def cos_sim(a, b):
    return a @ b / (np.linalg.norm(a) * np.linalg.norm(b))

print(cos_sim(king, queen))   # 高
print(cos_sim(king, banana))  # 低
```

### 矩阵

矩阵是"线性变换"的代数表示。一个 m×n 矩阵把 n 维向量映射到 m 维向量。

神经网络的全连接层 `y = Wx + b` 就是这种映射。W 是 m×n 矩阵，x 是 n 维输入，b 是 m 维偏置。

### 矩阵乘法

`C = A @ B`，C 的第 (i, j) 个元素 = A 第 i 行与 B 第 j 列的点积。

直觉：B 的每一列被 A 重新表达。在 transformer 里，Q @ K.T 计算每个 query 与所有 key 的相关性矩阵。

## 必须掌握的运算

| 运算 | numpy 写法 | 含义 |
|---|---|---|
| 转置 | `A.T` | 行列互换 |
| 矩阵乘 | `A @ B` 或 `np.dot` | 线性变换组合 |
| 逆 | `np.linalg.inv(A)` | 解线性方程组 |
| 行列式 | `np.linalg.det(A)` | 体积缩放因子 |
| 特征值 | `np.linalg.eig(A)` | 找出"不变方向" |
| SVD | `np.linalg.svd(A)` | 矩阵分解，PCA 基础 |

## 常见陷阱

- 维度不匹配：m×n @ n×p 才能乘出 m×p
- 广播规则：numpy 自动扩展低维向量，但维度不对齐会静默出错
- 数值稳定性：求逆容易爆炸，能用 `solve` 就别用 `inv`

## 入门练习

1. 用 numpy 手写 KNN 分类器（计算距离 = 向量减法 + 范数）
2. 用 SVD 把一张图片压缩到原来 10% 大小
3. 用矩阵乘法实现一个两层 MLP 的前向传播
