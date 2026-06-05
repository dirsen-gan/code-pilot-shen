# SQL 与数据库索引：从 SELECT 到性能调优

## 关系模型为什么没死

NoSQL / 文档库 / 图库 都来过又过去。**关系模型**和 **SQL** 三十年屹立不倒，因为：

1. **数学基础硬** —— 关系代数严格定义，可证明等价变换
2. **ACID 事务** —— 银行系统能放心用
3. **声明式查询** —— 你说"要什么"，优化器决定"怎么取"
4. **生态完整** —— BI 工具、ORM、备份、监控都成熟

PostgreSQL 在 2024-26 几乎统治新项目。MySQL 在中国互联网历史包袱大但仍主流。

## 基础查询四件套

```sql
-- SELECT / FROM / WHERE / ORDER BY / LIMIT
SELECT id, name, age FROM users
WHERE age > 18 AND city = '上海'
ORDER BY age DESC
LIMIT 10;

-- JOIN（INNER / LEFT / RIGHT / FULL）
SELECT u.name, o.amount
FROM users u
LEFT JOIN orders o ON o.user_id = u.id
WHERE o.created_at > '2026-01-01';

-- GROUP BY + HAVING
SELECT city, COUNT(*) AS user_count
FROM users
GROUP BY city
HAVING COUNT(*) > 100
ORDER BY user_count DESC;

-- 子查询 + EXISTS
SELECT name FROM users u
WHERE EXISTS (SELECT 1 FROM orders WHERE user_id = u.id AND status = 'paid');
```

## JOIN 类型对照

```
表 A：[1, 2, 3]    表 B：[2, 3, 4]

INNER JOIN  → [2, 3]              交集
LEFT JOIN   → [1, 2, 3]           A 全要 + B 匹配项
RIGHT JOIN  → [2, 3, 4]           B 全要 + A 匹配项
FULL JOIN   → [1, 2, 3, 4]        并集
```

99% 时候 INNER 或 LEFT。RIGHT 很少用（写成 LEFT 更直观）。

## 索引：性能的 80%

**没有索引的查询 = O(N) 全表扫描**。1 亿行表，没索引一次查询要 10 秒。加了索引（B+ 树）= O(log N) = 微秒级。

### B+ 树索引

```
                 [50]
              /        \
           [20, 35]   [70, 85]
           /  |  \    /   |   \
        [..] [..] [..] [..] [..] [..]
```

- 内部节点只存 key 用于路由
- 叶子节点存全部数据 + 通过链表连接（范围扫描友好）
- 高度 3-4 层就能放上亿数据
- MySQL InnoDB / PostgreSQL 默认就是 B+ 树

### 何时加索引

```sql
-- 这些列加索引性价比最高：
-- 1. WHERE 子句频繁出现的列
-- 2. JOIN 关联键
-- 3. ORDER BY 的列
-- 4. UNIQUE 约束的列（自动加）

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_orders_user_status ON orders(user_id, status);  -- 联合索引
```

### 联合索引的最左前缀

```sql
-- 索引：(a, b, c)
WHERE a = 1                      -- ✅ 命中
WHERE a = 1 AND b = 2            -- ✅ 命中
WHERE a = 1 AND b = 2 AND c = 3  -- ✅ 命中
WHERE b = 2                      -- ❌ 不命中（最左缺失）
WHERE a = 1 AND c = 3            -- ⚠️ 部分命中（只用 a 那部分）
```

**经验**：选择性高的列放左边（如 user_id 比 status 选择性高）。

### 何时不要加索引

- 写多读少的表（每次写都要更新索引）
- 选择性低的列（如性别 M/F，扫一半还不如全表扫）
- 经常更新的列
- 表行数 < 1000

## EXPLAIN：执行计划

写完查询永远跑一次 `EXPLAIN`：

```sql
EXPLAIN ANALYZE
SELECT * FROM orders WHERE user_id = 123 AND status = 'paid';
```

关注：
- **type / Scan Type** —— ALL（全表扫，最差）/ index / range / ref / const（最优）
- **rows / Rows Removed** —— 扫描多少行
- **Using filesort** —— 没用上索引排序，慢
- **Using temporary** —— 用临时表，可能 GROUP BY 没走索引

## 四范式（仅记 1NF / 2NF / 3NF 即可）

| 范式 | 要求 |
|---|---|
| 1NF | 每个字段不可再分（不能存 "苹果,香蕉"）|
| 2NF | 1NF + 非主键字段完全依赖主键（联合主键时易违反）|
| 3NF | 2NF + 非主键字段不依赖其他非主键字段（消除传递依赖）|

**实战**：3NF 设计 → 性能瓶颈处反范式（加冗余字段提速）。比如订单表存 `user_name` 冗余 `user_id`，查询不用 join。

## 事务与 ACID

- **A**tomicity 原子性 —— 要么全成功要么全失败
- **C**onsistency 一致性 —— 数据状态合法（约束不被破坏）
- **I**solation 隔离性 —— 并发事务互不干扰
- **D**urability 持久性 —— 提交后断电也不丢

```sql
BEGIN;
UPDATE accounts SET balance = balance - 100 WHERE id = 1;
UPDATE accounts SET balance = balance + 100 WHERE id = 2;
COMMIT;  -- 失败用 ROLLBACK
```

## 隔离级别

| 级别 | 脏读 | 不可重复读 | 幻读 | 性能 |
|---|---|---|---|---|
| READ UNCOMMITTED | ❌可能 | ❌可能 | ❌可能 | 最好 |
| READ COMMITTED | ✅防 | ❌可能 | ❌可能 | 好（PostgreSQL 默认）|
| REPEATABLE READ | ✅防 | ✅防 | ❌可能（MySQL InnoDB 用 MVCC 防）| 中（MySQL 默认）|
| SERIALIZABLE | ✅防 | ✅防 | ✅防 | 最差 |

**坑**：MySQL 默认 RR 但通过 MVCC + 间隙锁防了幻读。PostgreSQL 默认 RC，需要写代码时小心。

## 死锁

两个事务互相等对方持有的锁。死锁检测器自动 kill 一方，事务回滚。

```sql
-- 事务 A
UPDATE orders SET amount = 100 WHERE id = 1;
-- 此时持有 row 1 锁
UPDATE orders SET amount = 200 WHERE id = 2;  -- 等 row 2 锁

-- 事务 B（同时）
UPDATE orders SET amount = 300 WHERE id = 2;
-- 此时持有 row 2 锁
UPDATE orders SET amount = 400 WHERE id = 1;  -- 等 row 1 锁 → 死锁
```

**预防**：
1. 统一访问顺序（永远先锁 id 小的）
2. 缩短事务时长
3. 用乐观锁（版本号 / CAS）替代悲观锁

## 慢 SQL 排查清单

1. **加 EXPLAIN ANALYZE** 看真实执行
2. **type = ALL** 缺索引
3. **rows = 1M+** 扫描太多，加更精确的过滤
4. **filesort / temporary** 排序/分组没走索引
5. **OR 条件** 拆成 UNION ALL 试试
6. **SELECT \*** 改成只取需要的列（少 IO）
7. **大表 OFFSET 100000** 不能直接翻页，改用 cursor（基于上次 last_id 的 WHERE id > X）

## 高级 SQL（必学）

```sql
-- 1. CTE（公共表表达式）：递归查组织架构
WITH RECURSIVE org_tree AS (
  SELECT id, name, parent_id, 0 AS level FROM employees WHERE id = 1
  UNION ALL
  SELECT e.id, e.name, e.parent_id, ot.level + 1
  FROM employees e JOIN org_tree ot ON e.parent_id = ot.id
)
SELECT * FROM org_tree;

-- 2. 窗口函数：每个用户最近 3 个订单
SELECT * FROM (
  SELECT *,
    ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY created_at DESC) AS rn
  FROM orders
) t WHERE rn <= 3;

-- 3. 累积统计
SELECT date, amount,
  SUM(amount) OVER (ORDER BY date) AS running_total,
  AVG(amount) OVER (ORDER BY date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) AS ma7
FROM daily_revenue;
```

## ORM vs 裸 SQL

| 方案 | 优点 | 缺点 |
|---|---|---|
| ORM（SQLAlchemy / Django ORM）| 类型安全、迁移工具、避免 SQL 注入 | 复杂查询难写 / 性能黑盒 |
| 裸 SQL | 性能可控、表达力强 | 易写错、难维护、有注入风险 |
| 混合（推荐）| ORM 写 80% CRUD，复杂查询用 SQL | 需要团队约定 |

**SQLAlchemy 2.0 推荐写法**（async + 类型友好）：

```python
from sqlalchemy import select
async with AsyncSession(engine) as session:
    stmt = (
        select(User, func.count(Order.id).label("order_count"))
        .outerjoin(Order, Order.user_id == User.id)
        .where(User.created_at > datetime(2026, 1, 1))
        .group_by(User.id)
        .order_by(desc("order_count"))
        .limit(10)
    )
    rows = (await session.execute(stmt)).all()
```

## 学习建议

1. 跑通 PostgreSQL（推荐用 docker），玩 100 条 SQL
2. 自己设计一个 5 张表的小项目（博客系统）
3. 故意造 1000 万行数据，故意写慢 SQL，用 EXPLAIN 调
4. 读《高性能 MySQL》第 5 章索引 + 第 6 章查询优化（必读）
