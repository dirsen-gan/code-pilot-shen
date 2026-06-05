# Web 安全核心：攻防思维

## OWASP Top 10 (2024)

| 排名 | 漏洞 | 防护 |
|------|------|------|
| 1 | 访问控制失效 | 服务端权限校验 |
| 2 | 加密失败 | TLS 1.3, 强哈希 |
| 3 | 注入 | 参数化查询 |
| 4 | 不安全设计 | 威胁建模 |
| 5 | 安全配置错误 | 最小权限原则 |
| 6 | 易受攻击组件 | 依赖扫描 |
| 7 | 认证失败 | MFA, 会话管理 |
| 8 | 软件完整性失效 | 签名校验 |
| 9 | 日志监控失效 | 集中日志+告警 |
| 10 | SSRF | 白名单校验 URL |

## XSS 防御

```javascript
// 输出转义
function escapeHtml(str) {
  return str
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

// CSP 头
// Content-Security-Policy: default-src 'self'; script-src 'self'
```

## CSRF 防御
- SameSite Cookie: `Set-Cookie: session=xxx; SameSite=Strict`
- CSRF Token: 表单中嵌入随机 token
- 关键操作前二次验证（验证码/密码）

## 密码存储
```python
import bcrypt
# 哈希
hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt(12))
# 验证
bcrypt.checkpw(attempt.encode(), hashed)
# 不要：MD5、SHA1、明文、简单加盐
```
