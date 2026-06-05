# TensorFlow 2.x 核心：Google 的 ML 平台

## TF 2.x 特色
- Eager Execution 默认开启
- Keras 作为官方高级 API
- TF Serving 生产部署
- TF Lite 移动端推理
- TF.js 浏览器端运行

## Keras API

```python
import tensorflow as tf

model = tf.keras.Sequential([
    tf.keras.layers.Dense(128, activation='relu'),
    tf.keras.layers.Dropout(0.2),
    tf.keras.layers.Dense(10, activation='softmax')
])
model.compile(optimizer='adam', loss='sparse_categorical_crossentropy', metrics=['accuracy'])
model.fit(X_train, y_train, epochs=10, validation_split=0.2, batch_size=32)
```

## 数据管道 tf.data

```python
dataset = tf.data.Dataset.from_tensor_slices((X, y))
dataset = dataset.shuffle(10000).batch(32).prefetch(tf.data.AUTOTUNE)
```

## PyTorch vs TF 选择

| 维度 | PyTorch | TensorFlow |
|------|---------|------------|
| 调试 | 原生 Python 调试器 | 需要 tf.debugging |
| 部署 | TorchServe | TF Serving 更成熟 |
| 移动端 | 较弱 | TF Lite 领先 |
| 学术研究 | 首选 | 次选 |
| 工业生产 | 赶超中 | 有先发优势 |
