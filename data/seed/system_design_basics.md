# 系统设计基础：从 100 用户到 1 亿用户

## 系统设计面试为什么难

写代码看局部，系统设计看全局。同一个"做个短链服务"的题，**初级答 5 分钟**，**高级聊 1 小时**。差异在于能识别出多少个权衡（trade-off）。

## 容量估算：永远先算

设计前先做 **back-of-envelope** 估算：

```
微博：1 亿日活，平均每人发 0.5 条，看 50 条
- 写 QPS：1e8 * 0.5 / 86400 ≈ 580 写/秒
- 读 QPS：1e8 * 50 / 86400 ≈ 58000 读/秒
- 读写比 100:1 ➜ 重读，要加缓存

存储：每条微博 1 KB，5 年存
- 1e8 * 0.5 * 365 * 5 * 1KB ≈ 91 TB
- 加冗余 3 副本 ≈ 273 TB
```

QPS / 数据量决定架构，跳过这步直接画图就是空中楼阁。

## CAP 定理

分布式系统三选二：

- **C**onsistency 一致性：所有节点同时看到相同数据
- **A**vailability 可用性：每个请求有响应
- **P**artition tolerance 分区容错：网络分裂时仍工作

网络分区不可避免（P 必选），所以实际是 **CP** 还是 **AP** 二选一。

| 系统 | 选择 | 案例 |
|---|---|---|
| 银行转账 | CP | 宁可不可用也要正确 |
| 社交 timeline | AP | 短期不一致可接受 |
| MongoDB | CP（默认）| 主从切换时短暂不可用 |
| Cassandra | AP | 读到旧数据但永远响应 |

## 缓存：性能万金油

缓存层次：

```
浏览器缓存 → CDN 缓存 → 应用缓存（本地）→ 分布式缓存 (Redis) → 数据库
   < 1ms       < 50ms        < 1ms              < 5ms                  < 50ms
```

**缓存策略**：

| 模式 | 描述 | 适用 |
|---|---|---|
| Cache-Aside | 应用查缓存→未命中查 DB→回填 | 通用，最常见 |
| Read-Through | 缓存层封装 DB 查询 | 库（如 Caffeine）|
| Write-Through | 写时同步写缓存 + DB | 数据一致性高 |
| Write-Behind | 写缓存先返回，异步刷 DB | 写量大、可丢失少量 |

**三大缓存问题**：

1. **缓存穿透** —— 查不存在的 key（如 user_id=-1），永远穿透到 DB
   - 解：缓存空值 / 布隆过滤器拦截

2. **缓存击穿** —— 热点 key 失效瞬间，大量请求同时打 DB
   - 解：互斥锁重建缓存 / 永不过期 + 后台刷新

3. **缓存雪崩** —— 大量 key 同时失效（全设了相同 TTL）
   - 解：TTL 加随机抖动 / 多级缓存

## 数据库扩展三板斧

### 1. 读写分离

```
        Writes ──→ Master ──┐
                            ├── 异步复制 ──→ Slave (read)
        Reads  ───────────── ┴────────────  Slave (read)
```

主从延迟是天敌。读写分离后写完立刻读可能读到旧数据。解决：
- 读自己刚写的从主读
- 用版本号判断从是否落后
- 强一致需求查 master，弱的查 slave

### 2. 分库分表

单表 1 亿行就是性能拐点。

- **垂直拆分**：按业务（用户库/订单库/商品库）
- **水平拆分**：按 hash（user_id % 16）/ 范围（按时间分）

水平拆分坑：跨分片 join 难、聚合查询难、扩容数据迁移难。**能不分就不分**。

### 3. NoSQL 补位

| 类型 | 代表 | 适合 |
|---|---|---|
| KV | Redis, DynamoDB | 高速缓存、Session |
| 文档 | MongoDB, Couchbase | Schema 灵活的业务 |
| 列存 | Cassandra, HBase | 时序数据、海量写入 |
| 图 | Neo4j, ArangoDB | 社交关系、推荐 |
| 搜索 | Elasticsearch, OpenSearch | 全文搜索、日志分析 |

记住：**NoSQL 不是 SQL 的替代品，是补充。** 主存储仍然 PostgreSQL/MySQL。

## 消息队列：解耦 + 削峰

```
Producer ──→ Queue ──→ Consumer
                         ├──→ Consumer
                         └──→ Consumer
```

**典型场景**：
- 异步处理（注册后发邮件，不阻塞响应）
- 流量削峰（秒杀 10 万订单慢慢消化）
- 系统解耦（服务之间用消息而非直接调用）
- 分布式事务（最终一致性）

**选型**：

| MQ | 特点 |
|---|---|
| Kafka | 高吞吐 + 持久化，日志/流处理首选 |
| RabbitMQ | 功能丰富 + 可靠，业务消息首选 |
| Redis Streams | 轻量，规模小时省一个组件 |
| RocketMQ | 阿里出品，事务消息支持 |
| Pulsar | 多租户 + 分层存储，下一代 |

**坑**：消息可能重复（at-least-once），消费者要做幂等。

## 限流（Rate Limit）

保护系统免被打挂。算法：

| 算法 | 描述 | 优缺点 |
|---|---|---|
| 固定窗口 | 每分钟最多 N 个 | 简单，边界突刺 |
| 滑动窗口 | 滚动 60 秒计数 | 精确，实现稍复杂 |
| 漏桶 | 固定速率漏水 | 平滑流量 |
| 令牌桶 | 按速率发令牌，请求消耗 | 允许突发，最常用 |

```python
# 令牌桶简化版
class TokenBucket:
    def __init__(self, capacity, refill_rate):
        self.capacity = capacity
        self.tokens = capacity
        self.refill_rate = refill_rate  # 每秒补多少
        self.last_refill = time.time()

    def allow(self):
        now = time.time()
        self.tokens = min(self.capacity,
                          self.tokens + (now - self.last_refill) * self.refill_rate)
        self.last_refill = now
        if self.tokens >= 1:
            self.tokens -= 1
            return True
        return False
```

生产环境用 Redis + Lua 脚本实现分布式限流。

## 幂等性（Idempotency）

同一请求执行多次和一次效果一样。**网络不稳，重试不可避免**，幂等设计是分布式系统底线。

```python
# 客户端生成唯一 idempotency_key 传给服务器
@app.post("/orders")
async def create_order(req: OrderReq, idem_key: str = Header()):
    # 服务器先检查 key 是否已处理
    cached = await redis.get(f"idem:{idem_key}")
    if cached:
        return json.loads(cached)
    result = await actually_create_order(req)
    await redis.setex(f"idem:{idem_key}", 3600, json.dumps(result))
    return result
```

## 一致性哈希

普通 hash 分片：节点数变化时 100% 数据要重哈希。一致性哈希：变化只影响相邻节点的数据（约 1/N）。

```
        [0]
     /       \
  [节点A]   [节点B]
   |           |
  data        data
   |           |
  [节点C]   [节点D]
     \       /
        [N]
```

数据按 hash 顺时针找下一个节点。新增节点 X 只需要把 X 顺时针上一个节点的部分数据迁过来。

## 微服务还是单体？

**先单体后微服务**。

| 单体 | 微服务 |
|---|---|
| 部署简单 | 部署复杂（K8s）|
| 调用零成本 | RPC 序列化 + 网络开销 |
| 事务直接 | 分布式事务难 |
| 团队 < 10 人 | 团队 > 30 人，按服务拆 |

**Code Pilot 这种规模 100% 应该单体**。等你团队 20+ 人、QPS 10K+，再考虑拆。

## 设计题模板（5 步）

1. **澄清需求**（5 分钟）—— 功能需求 + 非功能需求（QPS / 延迟 / 容量）
2. **容量估算**（5 分钟）—— 上面给过的 back-of-envelope
3. **顶层架构**（10 分钟）—— 客户端 / 网关 / 服务 / 缓存 / 存储 / 消息队列
4. **关键组件深入**（20 分钟）—— 选 1-2 个最核心的细化（DB schema / 缓存策略 / 算法）
5. **扩展性 + 容错**（10 分钟）—— 怎么应对流量翻 10 倍 / 单点故障 / 数据备份

## 进阶阅读

- 《Designing Data-Intensive Applications》（DDIA）—— 神书，必读
- 《Database Internals》—— 存储引擎深入
- ByteByteGo 系统设计图解（YouTube + 书）
- High Scalability 博客 —— 读各大厂踩坑案例
