# Redis 核心：内存数据结构服务器

## 五种核心数据结构

| 类型 | 操作 | 经典用法 |
|------|------|---------|
| String | SET/GET/INCR | 计数器、缓存 |
| Hash | HSET/HGET/HGETALL | 用户信息 |
| List | LPUSH/RPOP | 消息队列 |
| Set | SADD/SINTER | 标签、去重 |
| Sorted Set | ZADD/ZRANGE | 排行榜 |

## 缓存模式

```python
# Cache-Aside
def get_user(user_id):
    user = redis.get(f"user:{user_id}")
    if user: return json.loads(user)  # 命中
    user = db.query(user_id)          # 未命中，查 DB
    redis.setex(f"user:{user_id}", 3600, json.dumps(user))
    return user
```

## 缓存问题三件套

| 问题 | 原因 | 解法 |
|------|------|------|
| 缓存穿透 | 查不存在的数据 | 布隆过滤器 |
| 缓存击穿 | 热点 key 过期 | 互斥锁/永不过期 |
| 缓存雪崩 | 大量 key 同时过期 | 过期时间加随机值 |

## 持久化
- **RDB**：快照，恢复快但可能丢数据
- **AOF**：写日志，数据安全但文件大
- **混合**：Redis 4.0+ 混合模式
