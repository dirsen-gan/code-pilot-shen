# 时序预测核心：从 ARIMA 到 Transformer

## 经典方法

| 方法 | 适用 |
|------|------|
| ARIMA | 平稳时间序列 |
| SARIMA | 带季节性 |
| Prophet | 业务指标（假期效应） |
| Exponential Smoothing | 简单的趋势+季节分解 |

## 深度学习时序模型

```python
# LSTM 多步预测
model = nn.LSTM(
    input_size=1,
    hidden_size=64,
    num_layers=2,
    batch_first=True,
    dropout=0.2
)

# PatchTST: 把时序切 patch 像 ViT 一样处理
```

## 时序特有注意事项

- **数据划分不能用随机 shuffle**，必须保持时间顺序
- 特征工程：滞后特征 (lag)、滚动统计量、时间编码
- **Stationarity 平稳性**: 非平稳序列需要差分
- **Lookback Window 回溯窗口**：太长过拟合，太短信息不足
- **Horizon 预测跨度**：越远越不准

## 评估指标

| 指标 | 公式 | 适用 |
|------|------|------|
| MAE | mean(|y - y_hat|) | 一般 |
| RMSE | sqrt(mean((y - y_hat)^2)) | 对大误差敏感 |
| MAPE | mean(|y - y_hat| / y) | 百分比 |
| SMAPE | 对称版本 MAPE | 有 0 值时 |
