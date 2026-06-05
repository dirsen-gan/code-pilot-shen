# MongoDB 核心：文档型 NoSQL

## 设计理念
- JSON/BSON 文档模型
- 动态 Schema
- 嵌套文档减少 JOIN
- 水平扩展 (Sharding)

## CRUD 操作

```javascript
// 插入
db.users.insertOne({ name: "Alice", age: 25, tags: ["coding"] });

// 查询
db.users.find({ age: { $gte: 18 } }).sort({ name: 1 }).limit(10);

// 聚合管道
db.orders.aggregate([
  { $match: { status: "completed" } },
  { $group: { _id: "$userId", total: { $sum: "$amount" } } },
  { $sort: { total: -1 } }
]);
```

## 索引

```javascript
// 单字段
db.users.createIndex({ email: 1 }, { unique: true });
// 复合索引
db.users.createIndex({ age: 1, name: 1 });
// 文本索引
db.articles.createIndex({ content: "text" });
```

## 嵌入 vs 引用

| 模式 | 何时用 |
|------|--------|
| 嵌入 | 1:1、1:few、数据总是一起读 |
| 引用 | 1:many、many:many、独立生命周期 |

## 写关注与读关注

```
writeConcern: { w: "majority" }  # 写入多数节点确认
readConcern: "majority"          # 读多数节点确认数据
```
