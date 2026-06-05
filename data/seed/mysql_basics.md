# MySQL 核心：最流行的关系型数据库

## 存储引擎

| 引擎 | 事务 | 锁粒度 | 适用 |
|------|------|--------|------|
| InnoDB | 支持 | 行锁 | OLTP（默认） |
| MyISAM | 不支持 | 表锁 | 只读/日志 |
| Memory | 不支持 | 表锁 | 临时表 |

## 索引原理

B+ 树索引：叶子节点存完整行数据（聚簇索引）或主键值（二级索引），支持范围查询。

```sql
-- 普通索引
CREATE INDEX idx_name ON users(name);

-- 联合索引（最左前缀原则）
CREATE INDEX idx_name_age ON users(name, age);

-- EXPLAIN 查看执行计划
EXPLAIN SELECT * FROM users WHERE name = 'Alice';
```

## 事务隔离级别

| 级别 | 脏读 | 不可重复读 | 幻读 |
|------|------|-----------|------|
| READ UNCOMMITTED | Y | Y | Y |
| READ COMMITTED | N | Y | Y |
| REPEATABLE READ | N | N | Y (InnoDB 用 Next-Key Lock 防止) |
| SERIALIZABLE | N | N | N |

## 慢查询优化
- `EXPLAIN` 看执行计划
- 避免 `SELECT *`
- 合理使用覆盖索引
- 大表分页用游标 `WHERE id > ? LIMIT ?`
- JOIN 小表驱动大表
