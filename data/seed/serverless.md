# Serverless 无服务器架构

## 核心理念

开发者不需要管理服务器，按实际使用付费（包括冷到零）。适合事件驱动、突发流量场景。

## AWS Lambda 示例

```python
import json

def lambda_handler(event, context):
    user_id = event['pathParameters']['id']
    return {
        'statusCode': 200,
        'body': json.dumps({'user_id': user_id})
    }
```

## Serverless vs 传统部署

| 维度 | Serverless | 容器/VM |
|------|-----------|---------|
| 冷启动 | 100ms-2s+ | 无 |
| 并发 | 自动扩容 | 需配置 |
| 成本 | 按调用次数 | 持续付 |
| 状态 | 无状态 | 可有状态 |
| 时长限制 | 通常 15min | 无限制 |

## 常见服务

| 云 | 计算 | 函数 | 数据库 |
|----|------|------|--------|
| AWS | Lambda | Step Functions | DynamoDB |
| Azure | Functions | Logic Apps | Cosmos DB |
| GCP | Cloud Functions | Workflows | Firestore |

## Serverless 陷阱
- 冷启动延迟影响用户体验 → 用预热或 Provisioned Concurrency
- 本地调试困难 → 用 SAM CLI / Serverless Framework
- 供应商锁定 → 包装一层抽象
