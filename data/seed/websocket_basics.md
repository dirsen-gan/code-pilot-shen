# WebSocket 核心：实时双向通信

## 为什么需要 WebSocket
- HTTP 是请求-响应模式，服务端无法主动推送
- WebSocket 是持久化全双工连接
- 适合聊天、实时通知、协作编辑、游戏、行情推送

## 握手过程

```
客户端 → 服务端 (HTTP Upgrade):
GET /chat HTTP/1.1
Upgrade: websocket
Connection: Upgrade

服务端 → 客户端 (101 Switching Protocols):
HTTP/1.1 101 Switching Protocols
Upgrade: websocket
Connection: Upgrade
```

## 前端 WebSocket API

```javascript
const ws = new WebSocket("wss://example.com/ws");

ws.onopen = () => ws.send(JSON.stringify({ type: "subscribe" }));
ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log(data);
};
ws.onclose = (event) => console.log("Closed:", event.code, event.reason);
ws.onerror = (error) => console.error(error);
```

## 重要机制
- **心跳 (Ping/Pong)**：检测连接存活，30s 间隔常见
- **自动重连**：指数退避重试 `delay = min(30s, 1s * 2^n)`
- **消息确认 (ACK)**：关键消息需要回复确认
- **心跳检测代码**：

```javascript
ws.on("close", () => {
  setTimeout(() => reconnect(), backoff());
});
```

## 替代方案对比

| 技术 | 方向 | 适合 |
|------|------|------|
| WebSocket | 双向 | 聊天/游戏 |
| SSE | 服务端→客户端 | 实时通知 |
| 长轮询 | 模拟推送 | 兼容老环境 |
| WebRTC | P2P | 音视频 |
