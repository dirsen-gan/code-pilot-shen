# PostgreSQL 核心：最先进的 ORDBMS

## PG 独特优势
- 强大的 JSON/JSONB 支持
- 丰富的索引类型（B-tree/Hash/GiST/GIN/BRIN）
- 原生全文搜索 `tsvector/tsquery`
- 物化视图
- 窗口函数
- FDW (Foreign Data Wrapper)

## JSONB 操作

```sql
-- JSONB 查询
SELECT data->>'name' FROM users WHERE data @> '{"age": 25}';

-- JSONB 索引
CREATE INDEX idx_user_data ON users USING GIN (data);
```

## 索引优化

```sql
-- 部分索引
CREATE INDEX idx_active ON orders (created_at)
  WHERE status = 'active';

-- 覆盖索引
CREATE INDEX idx_cover ON orders (user_id) INCLUDE (total);
```

## PG vs MySQL

| 维度 | PostgreSQL | MySQL |
|------|-----------|-------|
| 复杂查询 | 优化器更强 | 简单查询更快 |
| JSON | JSONB 性能好 | JSON 函数丰富 |
| 扩展性 | 自定义类型/函数 | 存储引擎插件 |
| 复制 | 流复制成熟 | GTID 易用 |
| 管理 | 工具略少 | 生态更广 |
