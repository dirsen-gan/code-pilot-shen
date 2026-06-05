# Elasticsearch 核心：分布式搜索引擎

## 核心概念

| 概念 | 类比 MySQL | 说明 |
|------|-----------|------|
| Index | Database | 数据存储单元 |
| Document | Row | JSON 文档 |
| Field | Column | 字段 |
| Mapping | Schema | 字段类型定义 |
| Shard | 分区 | 水平分片 |

## 倒排索引

```
Term → Doc IDs
"python" → [1, 3, 7]
"java"   → [2, 5]
"golang" → [4, 6]
```

搜索 "python" 时直接定位到文档 1,3,7，O(1) 查找而非全文扫描。

## 基础查询

```json
// bool 复合查询
{
  "query": {
    "bool": {
      "must": [{ "match": { "title": "python" } }],
      "filter": [{ "range": { "price": { "gte": 100 } } }],
      "must_not": [{ "term": { "status": "deleted" } }]
    }
  }
}
```

## 性能优化
- 合理设置 shard 数量（单 shard 10-50GB 为宜）
- 用 `filter` 而非 `must` 进行精确匹配（不需要评分）
- 批量操作用 `_bulk` API
- 控制字段数，不必要的字段不索引
- 用别名(alias)做零停机索引切换
