# 计算机网络与 HTTP 实战

## OSI 7 层 vs TCP/IP 4 层

OSI 是教科书模型，TCP/IP 是真实世界。

| TCP/IP 层 | 协议 | 关键概念 |
|---|---|---|
| 应用层 | HTTP/HTTPS, DNS, FTP, SSH, WebSocket | 业务报文 |
| 传输层 | **TCP**, UDP, QUIC | 端口、可靠传输 |
| 网络层 | IP, ICMP, ARP | IP 地址、路由 |
| 链路层 | Ethernet, WiFi | MAC 地址、帧 |

理解一个 HTTP 请求经历的完整路径：浏览器 → DNS 查域名 → TCP 三次握手 → TLS 握手（HTTPS）→ 发 HTTP 请求 → 服务器响应 → TCP 四次挥手。每一步都可能出问题。

## TCP：可靠传输三大机制

### 1. 三次握手 / 四次挥手

```
SYN ────────────────────→
                        ←──── SYN+ACK
ACK ────────────────────→         （连接建立）

... 数据传输 ...

FIN ────────────────────→
                        ←──── ACK
                        ←──── FIN
ACK ────────────────────→         （连接关闭）
```

**为什么 3 次握手不能少**：双向都要确认能收能发。少一次会导致资源浪费。
**为什么 4 次挥手**：TCP 全双工，两个方向各自关闭。

### 2. 滑动窗口 + 流控

接收方告诉发送方"我窗口还剩 X 字节"，发送方控制发送速度。避免快发慢收导致丢包。

### 3. 拥塞控制

慢启动 → 拥塞避免 → 快重传 → 快恢复。Linux 内核默认 CUBIC 算法，BBR 是 Google 在 2016 年推出的新算法（基于带宽-时延探测，面对丢包稳健得多）。

## UDP：快但不可靠

无连接、不保证顺序、不保证送达。但延迟低、开销小。

| 协议 | 适用 |
|---|---|
| UDP | DNS、视频流、游戏、QUIC 底层 |
| TCP | HTTP、SSH、文件传输、数据库 |
| QUIC | HTTP/3，Google 推出，UDP 基础上做可靠传输 + 加密 |

## HTTP 演进

| 版本 | 特点 | 问题 |
|---|---|---|
| HTTP/1.0 | 一连接一请求 | 慢，每次都要重新握手 |
| HTTP/1.1 | Keep-Alive 复用连接 + pipelining | 队头阻塞（HOL blocking）|
| HTTP/2 | 多路复用 + 头部压缩（HPACK）+ 二进制帧 | TCP 层仍队头阻塞 |
| HTTP/3 | 跑在 QUIC（UDP）上 | 真正解决 HOL，握手 0-RTT |

**2026 现状**：大厂 80%+ 流量已经是 HTTP/2 或 HTTP/3。Cloudflare / Caddy 默认开 HTTP/3。

## HTTP 报文结构

```
GET /api/users/123 HTTP/1.1
Host: api.example.com
User-Agent: Mozilla/5.0
Accept: application/json
Authorization: Bearer eyJhbGc...
Content-Type: application/json

{ "filter": "active" }
```

```
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
Content-Length: 156
Cache-Control: max-age=3600
Set-Cookie: session=abc123; HttpOnly; Secure

{"id":123,"name":"Alice","status":"active"}
```

## HTTP 方法语义

| 方法 | 幂等 | 安全 | 用途 |
|---|---|---|---|
| GET | ✅ | ✅ | 查询 |
| POST | ❌ | ❌ | 创建 / 触发动作 |
| PUT | ✅ | ❌ | 全量更新 / 创建（指定 ID）|
| PATCH | ❌ | ❌ | 部分更新 |
| DELETE | ✅ | ❌ | 删除 |
| HEAD | ✅ | ✅ | 只要响应头 |
| OPTIONS | ✅ | ✅ | 预检（CORS）|

**幂等**：调多次和调一次效果一样。**安全**：不修改服务器状态。

`PUT` 是幂等的（覆盖一次和覆盖 N 次都是同一个结果），但 `POST` 不是（每次都创建新资源）。

## 状态码大全

| 范围 | 含义 | 重点码 |
|---|---|---|
| 1xx | 临时 | 101 切换协议（WebSocket）|
| 2xx | 成功 | 200 OK / 201 Created / 204 No Content |
| 3xx | 重定向 | 301 永久 / 302 临时 / 304 未变（缓存）|
| 4xx | 客户端错误 | 400 / 401 未授权 / 403 禁止 / 404 / 409 冲突 / 429 限流 |
| 5xx | 服务器错误 | 500 / 502 网关 / 503 服务不可用 / 504 网关超时 |

**常见混淆**：
- 401 vs 403：401 = "你是谁我不知道"，403 = "知道你是谁但没权限"
- 502 vs 504：502 = 上游返回错误，504 = 上游超时无响应

## HTTPS：TLS 1.3 握手

老 TLS 1.2 握手 2 个 RTT，TLS 1.3 优化到 1-RTT，重连可以 0-RTT。

```
ClientHello (随机数 + 支持的密码套件 + key share)
                ──→
                ←── ServerHello + 证书 + 密钥
ChangeCipherSpec
                ──→
                ←── 加密数据
```

**TLS 用途**：
1. **加密** —— 防偷听
2. **完整性** —— 防篡改
3. **身份验证** —— 防伪造（CA 签发证书）

**Let's Encrypt** 提供免费证书，3 个月有效期，工具自动续：Caddy 内置自动证书；Nginx 配 certbot。

## CORS（跨域）

浏览器同源策略：协议+域名+端口完全一致才算同源。跨域请求会触发 CORS 预检。

```
预检（OPTIONS）：
Origin: https://app.example.com
Access-Control-Request-Method: POST
Access-Control-Request-Headers: Authorization, Content-Type
                ──→
                ←── Access-Control-Allow-Origin: https://app.example.com
                    Access-Control-Allow-Methods: GET, POST
                    Access-Control-Allow-Headers: Authorization, Content-Type
                    Access-Control-Max-Age: 3600

实际请求（POST）：
Origin: https://app.example.com
                ──→
                ←── 数据 + Access-Control-Allow-Origin: ...
```

**坑**：`Access-Control-Allow-Origin: *` 不能和 `Access-Control-Allow-Credentials: true` 一起用。带 cookie 必须显式指定 origin。

## WebSocket vs SSE vs Polling

| 方案 | 通信方向 | 适合 |
|---|---|---|
| 轮询（polling）| 客户端拉 | 兼容性最好，最浪费 |
| 长轮询（long-polling）| 客户端拉 | 比短轮询省，仍重 |
| **SSE**（Server-Sent Events）| 服务器推 | 单向推送，HTTP 标准，断线自动重连 |
| **WebSocket** | 双向 | 实时双向（聊天、协作编辑、游戏）|

**Code Pilot 用 SSE 流式输出**：LLM 响应是单向的（服务器推 token 给客户端），SSE 比 WebSocket 简单，HTTP/2 上效率不输。

## DNS：URL → IP

```
浏览器
  ↓ 1. 检查浏览器 DNS 缓存
  ↓ 2. 检查 OS DNS 缓存（hosts 文件）
  ↓ 3. 问递归 DNS（运营商 / 8.8.8.8 / 1.1.1.1）
        ↓ 4. 递归 DNS 问根 DNS
        ↓ 5. 根 DNS 返回 .com 顶级域 DNS
        ↓ 6. .com DNS 返回 example.com 权威 DNS
        ↓ 7. 权威 DNS 返回 IP
  ↓ 8. 浏览器拿到 IP
```

**DNS 类型**：
- A —— 域名 → IPv4
- AAAA —— 域名 → IPv6
- CNAME —— 域名 → 域名（别名）
- MX —— 邮件服务器
- TXT —— 任意文本（SPF / DKIM / 域名验证）

## 调试网络问题

| 问题 | 工具 |
|---|---|
| 域名解析慢 | `dig example.com` / `nslookup` |
| 看 HTTP 详情 | `curl -v` / `curl -w "@curl-format.txt"` |
| 抓包 | Wireshark / tcpdump |
| 网络丢包 | `mtr example.com`（traceroute + ping）|
| 速度测试 | `speedtest-cli` |
| TCP 状态 | `ss -tnlp` / `netstat -tnlp` |
| TLS 验证 | `openssl s_client -connect example.com:443` |

## 常见坑

1. **以为 HTTPS 慢** —— TLS 1.3 + HTTP/2 后基本无感，反而能让浏览器开 HTTP/2 并发，更快
2. **POST 数据写在 URL** —— 应该写在 body，URL 长度有限且会被日志记录
3. **GET 写敏感数据** —— URL 会被代理 / CDN / log 记下，密码、token 永远不能放 URL
4. **没设 Content-Type** —— 服务器不知道怎么解析 body
5. **跨域带 cookie 没配 SameSite** —— 现代浏览器默认 Lax，需要显式 None + Secure
6. **5xx 不打 trace** —— 出错没日志等于没出错过

## 学习建议

1. 用 Wireshark 抓一次 HTTPS 请求，对照 TLS 握手图理解每一帧
2. 自己用 socket 写一个 HTTP 服务器（100 行 Python 够了）
3. 部署一个网站（用 Caddy 自动 HTTPS）
4. 用 `curl --http3 -v` 看一次 HTTP/3 流程
