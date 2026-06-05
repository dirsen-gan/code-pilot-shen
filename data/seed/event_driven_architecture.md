# 事件驱动架构

## 核心思想

服务之间不直接调用，而是通过事件异步通信：

```
Producer → Event Broker → Consumer
```

## 事件类型

| 类型 | 含义 |
|------|------|
| Event Notification | 某事发生了（轻量通知） |
| Event-Carried State Transfer | 事件携带足够状态，消费者不回调 |
| Event Sourcing | 所有状态变更作为事件序列存储 |
| CQRS | 读写分离，事件驱动同步 |

## Kafka 基础

```
Producer → Topic (Partition 0,1,2) → Consumer Group
```

- **高吞吐**：顺序写磁盘，百万消息/秒
- **持久化**：消息保存可配置时长
- **水平扩展**：增加 Partition 和 Broker

## 常见模式

- **Saga**：长时间事务拆为多个本地事务 + 补偿
- **Outbox Pattern**：先写数据库 outbox 表，再异步发消息
- **Dead Letter Queue**：处理失败的消息放 DLQ
- **Idempotent Consumer**：消费者去重处理

## 事件驱动的挑战
- 数据一致性问题
- 消息顺序保证
- 重复消息处理
