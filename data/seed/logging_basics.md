# 日志最佳实践：可观测性的基石

## 结构化日志

```python
import structlog
logger = structlog.get_logger()

logger.info("order_created",
    order_id="ord_123",
    user_id=42,
    amount=99.99,
    duration_ms=145
)
```

输出 JSON 格式，方便 log aggregation 系统解析：
```json
{"event":"order_created","order_id":"ord_123","user_id":42,"amount":99.99,"duration_ms":145,"level":"info","timestamp":"2026-05-13T10:30:00Z"}
```

## 日志级别

| 级别 | 用途 |
|------|------|
| DEBUG | 调试细节 |
| INFO | 正常业务流程记录 |
| WARN | 需要关注但不影响服务 |
| ERROR | 错误但服务继续 |
| FATAL | 致命，服务停止 |

## 日志设计原则
- **每条日志一个事件**：不要拼字符串描述
- **包含 trace_id**：串联分布式调用链
- **不要记录敏感信息**：密码/token/身份证号脱敏
- **合理 Sampling**：高频日志做采样，比如 1% 采样率
- **日志轮转**：logrotate 或应用内轮转，避免磁盘满
