# 数据仓库核心：OLAP 分析

## OLTP vs OLAP

| 维度 | OLTP | OLAP |
|------|------|------|
| 用途 | 业务交易 | 分析决策 |
| 查询 | 简单、高频 | 复杂、低频 |
| 数据量 | GB | TB-PB |
| 范式 | 3NF | 星型/雪花 |

## 数仓分层

```
ODS (贴源层) → DWD (明细层) → DWS (汇总层) → ADS (应用层)
```

## 常见技术栈

| 组件 | 代表 |
|------|------|
| 计算引擎 | Spark, Flink, Presto/Trino |
| 存储 | HDFS, S3, OSS |
| 查询 | Hive, ClickHouse, Doris |
| 调度 | Airflow, DolphinScheduler |
| 建模 | dbt |

## 维度建模

- **星型模型**：事实表 + 维度表直接关联
- **雪花模型**：维度表进一步规范化
- **事实表类型**：事务事实、周期快照、累积快照
