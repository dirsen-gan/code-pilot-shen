# 数据库性能优化实战

## SQL 优化清单

### 1. 索引优化
- 用 EXPLAIN 查看执行计划
- 避免在 WHERE 子句中对列用函数：`WHERE YEAR(date) = 2026` 无法用索引
- 联合索引最左前缀原则
- 避免 SELECT *，覆盖索引减少回表

### 2. 查询优化
```sql
-- 坏: 子查询
SELECT * FROM orders WHERE user_id IN (SELECT id FROM users WHERE status = 1);

-- 好: JOIN
SELECT o.* FROM orders o JOIN users u ON o.user_id = u.id WHERE u.status = 1;

-- 大分页优化
SELECT * FROM orders WHERE id > 10000 ORDER BY id LIMIT 20;  -- 游标
```

### 3. 表设计优化
- 合理范式化，必要时反范式化减少 JOIN
- 字段类型选小不选大（TINYINT 够用就别 INT）
- 大字段（TEXT/BLOB）拆到附属表
- 冷热数据分离

### 4. 监控指标
- 慢查询日志（> 200ms 重点关注）
- QPS / TPS
- 连接数
- 缓冲池命中率（> 99%）
- 表锁/行锁等待时间
