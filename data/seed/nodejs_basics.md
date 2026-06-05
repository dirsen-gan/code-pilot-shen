# Node.js 核心：JS 在服务端的运行环境

## Node.js 架构
- V8 引擎 + libuv 事件循环
- 单线程 + 异步非阻塞 I/O
- Event Loop 六阶段：timers → I/O callbacks → idle/prepare → poll → check → close

## 事件循环

```javascript
console.log('1');

setTimeout(() => console.log('2'), 0);

Promise.resolve().then(() => console.log('3'));

process.nextTick(() => console.log('4'));

console.log('5');
// 输出顺序: 1 5 4 3 2
// nextTick > microtask > macrotask
```

## 常用内置模块

| 模块 | 用途 |
|------|------|
| `fs/promises` | 文件操作 |
| `path` | 路径处理 |
| `http` / `https` | HTTP 服务 |
| `crypto` | 加密 |
| `stream` | 流处理 |
| `child_process` | 子进程 |
| `cluster` | 多进程 |
| `worker_threads` | 多线程 |
| `buffer` | 二进制处理 |
| `events` | Event Emitter |

## Express 快速开发

```javascript
const express = require('express');
const app = express();
app.get('/api/users', async (req, res) => {
  const users = await db.query('SELECT * FROM users');
  res.json(users);
});
app.listen(3000);
```

## 性能要点
- 避免阻塞事件循环（CPU 密集用 worker_threads）
- Stream 处理大文件而非一次性加载
- cluster 利用多核
- 内存泄漏排查：`--inspect` + Chrome DevTools
