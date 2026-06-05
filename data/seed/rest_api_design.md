# REST API 设计最佳实践

## 资源命名

```
GET    /api/users          # 列表
POST   /api/users          # 创建
GET    /api/users/42       # 详情
PUT    /api/users/42       # 全量更新
PATCH  /api/users/42       # 部分更新
DELETE /api/users/42       # 删除
GET    /api/users/42/posts # 子资源
```

## 响应格式

```json
// 成功
{
  "code": 0,
  "data": { "id": 42, "name": "Alice" },
  "message": "ok"
}

// 分页
{
  "code": 0,
  "data": { "items": [...], "total": 100, "page": 1, "pageSize": 20 }
}

// 错误
{
  "code": 40001,
  "message": "Invalid email format",
  "details": [{ "field": "email", "reason": "must be valid email" }]
}
```

## 状态码速查

| 状态码 | 含义 |
|--------|------|
| 200 | 成功 |
| 201 | 创建成功 |
| 204 | 无内容（删除成功） |
| 400 | 参数错误 |
| 401 | 未认证 |
| 403 | 无权限 |
| 404 | 资源不存在 |
| 409 | 冲突 |
| 429 | 频率限制 |
| 500 | 服务器错误 |

## 安全要点
- 始终 HTTPS
- 用 JWT 或 OAuth 2.0 鉴权
- 输入校验 + 输出转义
- 频率限制（Rate Limiting）
- CORS 精确配置
- API Key 管理通过环境变量
