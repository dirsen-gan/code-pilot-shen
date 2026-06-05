# 并发模式：从线程到 async

## 并发 vs 并行

- **并发（Concurrency）**：多个任务交替执行，**结构上同时**（即使只有 1 个 CPU）
- **并行（Parallelism）**：多个任务真的**同一时刻执行**（多核）

并发是设计问题（怎么组织代码），并行是执行问题（用几个 CPU）。

```
         t=0  t=1  t=2  t=3
并发：    A    B    A    B    （单 CPU 切换）
并行：    A    B    C    D    （4 个 CPU 同时）
              A    B    C
              ...
```

## 三大并发模型

### 1. 线程（Thread）

操作系统级，每个线程有独立栈但共享堆内存。

```python
from threading import Thread, Lock
import time

counter = 0
lock = Lock()

def worker():
    global counter
    for _ in range(100000):
        with lock:        # 没锁就会数据竞争
            counter += 1

threads = [Thread(target=worker) for _ in range(4)]
for t in threads: t.start()
for t in threads: t.join()
print(counter)  # 期望 400000，没锁会少
```

**坑**：
- **GIL**（Python 全局解释器锁）：CPU 密集任务多线程没用，IO 密集任务可以
- **死锁**：两个线程互等对方的锁
- **数据竞争**：共享变量没保护
- **创建成本**：每线程 1-8MB 栈，开 1000 个就 GB 级别

### 2. 进程（Process）

操作系统级，**完全独立内存**。崩溃不影响其他进程。

```python
from multiprocessing import Pool

def cpu_bound(n):
    return sum(i*i for i in range(n))

if __name__ == "__main__":
    with Pool(4) as p:
        results = p.map(cpu_bound, [10**6] * 4)
```

**Python 多核计算必须用 multiprocessing**（绕过 GIL）。
**坑**：进程间通信（IPC）比线程贵，传数据要序列化（pickle）。

### 3. 协程（Coroutine / async）

用户态轻量调度，单线程就能跑成千上万并发。

```python
import asyncio
import httpx

async def fetch(url):
    async with httpx.AsyncClient() as client:
        r = await client.get(url)
        return r.text

async def main():
    urls = ["https://example.com/a", "https://example.com/b", "https://example.com/c"]
    results = await asyncio.gather(*(fetch(u) for u in urls))
    print(results)

asyncio.run(main())
```

**何时用 async**：
- IO 密集（HTTP / DB / 文件）✅
- CPU 密集 ❌（仍占用单线程，要用进程池）
- 需要超高并发（10K+ 连接）✅
- 简单 CRUD ❌（同步代码更易读，性能也够）

**chosen by**：FastAPI / Starlette / aiohttp / Tornado / Node.js / Go goroutine 都是协程模型。

## 锁的种类

| 锁 | 描述 | 用途 |
|---|---|---|
| Mutex / Lock | 同时只能 1 个持有 | 共享变量保护 |
| RLock | 同一线程可重入 | 递归调用持锁函数 |
| RWLock | 多读 / 单写 | 读多写少（缓存）|
| Semaphore | 同时最多 N 个持有 | 资源池限流 |
| Condition | 等待条件 + 通知 | 生产者-消费者 |
| Spin Lock | 忙等不让出 CPU | 持锁极短场景（内核）|

**Python 实战**：`threading.Lock` 99% 够用，少数场景用 `RLock`。

## 经典并发模式

### 1. 生产者-消费者

```python
import queue
import threading

q = queue.Queue(maxsize=100)

def producer():
    for i in range(1000):
        q.put(i)

def consumer():
    while True:
        item = q.get()
        if item is None: break
        process(item)
        q.task_done()

t1 = threading.Thread(target=producer)
t2 = threading.Thread(target=consumer)
t1.start(); t2.start()
t1.join()
q.put(None)  # 毒丸通知 consumer 退出
t2.join()
```

`queue.Queue` 是线程安全的，自带阻塞。

### 2. Worker Pool（线程池）

```python
from concurrent.futures import ThreadPoolExecutor, as_completed

with ThreadPoolExecutor(max_workers=10) as pool:
    futures = [pool.submit(fetch, url) for url in urls]
    for future in as_completed(futures):
        try:
            print(future.result())
        except Exception as e:
            print(f"failed: {e}")
```

不要自己手写线程，永远用 `ThreadPoolExecutor` / `ProcessPoolExecutor`。

### 3. Fan-out / Fan-in（async）

```python
async def fetch_all(urls):
    # Fan-out：同时启动 N 个任务
    tasks = [asyncio.create_task(fetch(u)) for u in urls]
    # Fan-in：等所有完成
    results = await asyncio.gather(*tasks, return_exceptions=True)
    return results
```

Code Pilot 同时调用多个 Agent 时常用这个模式。

### 4. 限流 Semaphore

```python
sem = asyncio.Semaphore(10)  # 最多 10 个并发

async def limited_fetch(url):
    async with sem:
        return await fetch(url)

await asyncio.gather(*(limited_fetch(u) for u in urls))
```

防止瞬间打 1000 个请求把对方打挂。

### 5. Future / Promise

```python
# Python concurrent.futures
future = pool.submit(slow_func)
# 干别的事...
result = future.result(timeout=5)  # 阻塞等结果

# JS Promise
const p = fetch("/api");
p.then(r => r.json()).then(data => console.log(data));
```

异步操作的占位符。

### 6. Pipeline（流水线）

```python
async def stage1(in_q, out_q):
    while True:
        item = await in_q.get()
        if item is None: await out_q.put(None); break
        result = transform1(item)
        await out_q.put(result)

# stage1 → stage2 → stage3，每段独立 worker
```

适合：图像处理 / 视频转码 / ETL。

## Channel 模式（Go-style）

Go 的 goroutine + channel 把并发变得简单：

```go
ch := make(chan int, 10)
go func() { ch <- 42 }()    // goroutine 写
v := <-ch                    // 主协程读
```

Python 用 `asyncio.Queue` 模拟：

```python
ch = asyncio.Queue()

async def sender():
    await ch.put(42)

async def receiver():
    v = await ch.get()
    print(v)
```

**核心思想：用通信代替共享内存**。共享变量加锁很难写对，channel 让数据所有权清晰转移。

## 异步编程的几个深坑

### 1. 阻塞调用毒死整个 loop

```python
async def bad():
    time.sleep(5)        # ❌ 阻塞整个 event loop 5 秒
    requests.get(url)    # ❌ 同上

async def good():
    await asyncio.sleep(5)        # ✅ 让出控制权
    async with httpx.AsyncClient() as c:
        await c.get(url)          # ✅ 用 async 客户端
```

`asyncio` 框架里调用 sync IO 函数 = 灾难。所有库要换 async 版（aiohttp / httpx async / asyncpg / aiomysql）。

### 2. 忘记 await

```python
async def fetch_user(id):
    return {...}

async def main():
    user = fetch_user(1)         # ❌ 拿到的是 coroutine 对象，不是结果
    # ✅ user = await fetch_user(1)
```

很多 IDE 会有警告，但偶尔漏掉。

### 3. 任务泄漏

```python
async def main():
    asyncio.create_task(some_task())  # ❌ 没保留引用，可能被 GC
    # ✅ task = asyncio.create_task(some_task()); ... await task
```

### 4. CPU 密集任务卡死 loop

```python
async def bad():
    result = heavy_compute(10**8)   # ❌ 算 5 秒，阻塞全部其他任务

async def good():
    loop = asyncio.get_event_loop()
    result = await loop.run_in_executor(None, heavy_compute, 10**8)  # ✅ 扔进线程池
```

## 何时用什么

```
任务类型？
  ├─ IO 密集，少量 ──→ 同步代码（最简单）
  ├─ IO 密集，海量并发 ──→ async / 协程
  ├─ CPU 密集，单机 ──→ multiprocessing
  ├─ CPU 密集，多机 ──→ Spark / Dask / Ray
  └─ IO + CPU 混合 ──→ async + ThreadPoolExecutor / ProcessPoolExecutor
```

## 调试并发问题

| 问题 | 工具 |
|---|---|
| 死锁 | py-spy dump / faulthandler.register |
| 性能瓶颈 | py-spy top / cProfile |
| 异步任务追踪 | aiomonitor / asyncio.all_tasks() |
| 数据竞争 | 加日志 + 单元测试 + 加锁覆盖 |

**记住一个 quote**：
> "There are only two hard things in Computer Science: cache invalidation, naming things, and off-by-one errors."
> 改良版："和并发：cache invalidation、命名、off-by-one、并发。"

## Code Pilot 的并发选择

我们后端用 **FastAPI + asyncio**：
- 所有 API 端点 `async def`
- 所有 IO（DB / HTTP / SSE）用 async 库（aiosqlite / httpx / sse-starlette）
- LLM 调用是高延迟 IO，async 让单进程支撑 1000+ 并发

**没用 multiprocessing**：因为没 CPU 密集任务（推理在外部服务）。
**没用线程**：因为 async 已经够，加线程只会增加复杂度。

并发的最高境界：**让代码看起来像同步的，但跑起来是并发的。** asyncio 和 Go 都在朝这个方向。
