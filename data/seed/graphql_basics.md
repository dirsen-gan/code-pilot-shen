# GraphQL 核心：让前端自由要数据

## 为什么 GraphQL
- 一次请求精确拿到所需字段，避免 Over/Under-fetching
- 强类型 Schema，前后端契约清晰
- 订阅 (Subscription) 天然支持实时
- 自文档化（GraphiQL 浏览器）

## Schema 定义

```graphql
type User {
  id: ID!
  name: String!
  email: String
  posts: [Post!]!
}

type Post {
  id: ID!
  title: String!
  author: User!
}

type Query {
  user(id: ID!): User
  posts(page: Int = 1): [Post!]!
}

type Mutation {
  createPost(title: String!, content: String!): Post!
}
```

## Query 示例

```graphql
query GetUserWithPosts($userId: ID!) {
  user(id: $userId) {
    name
    posts(page: 1) {
      title
    }
  }
}
```

## 关键问题

| 问题 | 解法 |
|------|------|
| N+1 查询 | DataLoader 批量 + 缓存 |
| 深度嵌套攻击 | query depth limit |
| 大查询 DoS | query complexity analysis |
| 文件上传 | GraphQL multipart request spec |
| 缓存 | 用 persisted queries + CDN |

## 对比 REST

| 维度 | REST | GraphQL |
|------|------|---------|
| 数据获取 | 多个端点 | 单一端点 |
| 版本管理 | URL 版本化 | Schema 演进 |
| 缓存 | HTTP 缓存天然 | 需要额外处理 |
| 学习成本 | 低 | 中高 |
| 适用 | 简单 CRUD | 复杂数据关系 |
