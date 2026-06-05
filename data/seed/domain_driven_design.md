# DDD 核心：领域驱动设计

## 战略设计

```
领域 (Domain) → 子域 (Subdomain) → 限界上下文 (Bounded Context)
```

每个 Bounded Context 有自己的：
- 领域模型
- 通用语言 (Ubiquitous Language)
- 独立数据库

## 战术设计模式

| 模式 | 说明 |
|------|------|
| Entity | 有唯一标识的对象 |
| Value Object | 无标识，值相等即相等 |
| Aggregate | 一组关联对象的聚合根 |
| Repository | 聚合的持久化接口 |
| Domain Service | 不适合放 Entity/VO 的领域逻辑 |
| Domain Event | 领域中发生的重要事件 |

## 分层架构

```
User Interface → Application → Domain → Infrastructure
```

- **Domain 层**：核心业务逻辑，不依赖任何框架
- **Application 层**：编排领域对象完成用例
- **Infrastructure 层**：数据库、消息、外部 API

## DDD 的核心价值
- 复杂业务逻辑的结构化表达
- 技术团队和业务团队用同一套语言沟通
- 与微服务天然契合（一个 Bounded Context = 一个微服务）
