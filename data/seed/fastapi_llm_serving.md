# FastAPI 构建 LLM 服务接口：流式响应、请求校验与错误处理

## 为什么 FastAPI 适合 LLM 服务

LLM 接口的三个特征：**高 IO 并发**（API 调用是网络等待）、**长响应时延**（流式输出几十秒）、**结构化请求/响应**（带 schema 的 prompt 参数）。FastAPI 全异步 + Pydantic + 自动 OpenAPI 文档，刚好对上。

对比：
- Flask 默认同步，扛不住 LLM 接口的高并发等待
- Django 太重，启动慢，REST 写起来啰嗦
- FastAPI 启动 < 1s，单 Uvicorn worker 可同时挂几百个慢请求

## 异步路由起步

```python
from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, Field

app = FastAPI(title="LLM Service", version="1.0")

class ChatRequest(BaseModel):
    messages: list[dict] = Field(..., min_length=1)
    temperature: float = Field(0.7, ge=0.0, le=2.0)
    max_tokens: int = Field(1024, ge=1, le=8192)

class ChatResponse(BaseModel):
    content: str
    usage: dict  # {prompt_tokens, completion_tokens, total_tokens}

@app.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    try:
        result = await call_llm(req.messages, req.temperature, req.max_tokens)
        return ChatResponse(content=result.text, usage=result.usage)
    except TimeoutError:
        raise HTTPException(504, "LLM upstream timeout")
    except Exception as e:
        raise HTTPException(502, f"LLM error: {type(e).__name__}: {e}")
```

Pydantic 的 `Field(...)` 校验在请求进路由前就拦掉错误，温度参数 -1 / 5000 这种直接 422 不会进 LLM 浪费 token。

## SSE 流式响应（核心）

LLM 输出几十秒，用户看着空白会以为卡死。SSE（Server-Sent Events）让前端逐字渲染：

```python
from sse_starlette.sse import EventSourceResponse

@app.post("/chat/stream")
async def chat_stream(req: ChatRequest):
    async def event_gen():
        try:
            async for chunk in stream_llm(req.messages):
                yield {"event": "delta", "data": chunk}
            yield {"event": "done", "data": "[DONE]"}
        except Exception as e:
            yield {"event": "error", "data": str(e)}

    return EventSourceResponse(event_gen())
```

前端用 `EventSource` 或 `fetch` + `ReadableStream` 解析。**关键点**：

1. `data` 内容里有换行时，SSE 会拆成多行 `data:` 字段。前端要按 `\n\n` 切 event，event 内多行 `data:` 用 `\n` 重组
2. 最后一定要发 `[DONE]` 哨兵，否则前端的 EventSource 会一直挂着
3. 前端必须支持 `AbortController`，用户切页面 / 重新提问时立即取消上一个流，否则 DOM 会被两路 chunk 叠写

## 依赖注入：JWT 鉴权

```python
from fastapi import Header
import jwt

async def verify_jwt(authorization: str | None = Header(default=None)) -> dict:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401, "Missing or malformed Authorization")
    token = authorization[7:]
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=["HS256"])
    except jwt.ExpiredSignatureError:
        raise HTTPException(401, "Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(401, "Invalid token")
    return payload  # {user_id, exp, ...}

@app.post("/chat")
async def chat(req: ChatRequest, user: dict = Depends(verify_jwt)):
    # user["user_id"] 已可信
    ...
```

`Depends` 同一个函数在多端点复用，依赖结果自动缓存到请求生命周期内。

## Token 计费追踪

每个 LLM 调用要记录 prompt_tokens / completion_tokens 落库，否则月底对账靠猜：

```python
from contextvars import ContextVar

current_user: ContextVar[str] = ContextVar("current_user", default="anonymous")

async def billed_llm_call(messages, temperature):
    resp = await llm.chat(messages, temperature=temperature)
    await billing_db.insert({
        "user_id": current_user.get(),
        "prompt_tokens": resp.usage.prompt_tokens,
        "completion_tokens": resp.usage.completion_tokens,
        "model": resp.model,
        "ts": datetime.utcnow(),
    })
    return resp
```

ContextVar 是 asyncio 友好的"线程局部"替代品，跨 await 边界保留状态。

## CORS 配置

前端跨域是新人最常踩的坑：

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "https://yourdomain.com"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

**生产环境绝对不要 `allow_origins=["*"]`**，会被浏览器拒绝带 cookie 的请求，并且 CSRF 防护失效。

## 错误处理统一化

```python
from fastapi.responses import JSONResponse
import traceback

@app.exception_handler(Exception)
async def universal_exception_handler(request, exc: Exception):
    logger.exception("Unhandled error on %s", request.url.path)
    return JSONResponse(
        status_code=500,
        content={
            "error_type": type(exc).__name__,
            "message": str(exc),
            "trace_tail": traceback.format_exc().splitlines()[-5:],
            "request_id": request.headers.get("X-Request-Id"),
        },
    )
```

把 trace 尾部 5 行带回去，开发阶段调试快 10 倍。生产环境要换成只暴露 request_id，详细 trace 落日志。

## 限流（rate limiting）

LLM 接口贵，必须限流。最简单是用 `slowapi`（基于 Redis 滑窗）：

```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.post("/chat")
@limiter.limit("10/minute")
async def chat(request: Request, req: ChatRequest):
    ...
```

按 user_id 限流比按 IP 更准确，把 `key_func` 换成从 JWT 取 user_id。

## 常见坑

- **同步阻塞函数写在 async def 里**：比如直接 `time.sleep(5)` 或者同步 SDK 调用，会阻塞整个 event loop。要么用 `asyncio.to_thread()`，要么 `fastapi.concurrency.run_in_threadpool()`
- **流式响应忘了 flush**：某些反代（Nginx）默认会 buffer SSE 流。要在 Nginx 配置加 `proxy_buffering off`
- **Pydantic v1 vs v2 混用**：FastAPI 0.100+ 要求 Pydantic v2，老代码 `Config` 类要改成 `model_config`
- **uvicorn worker 数算错**：`--workers N` 和 `--reload` 互斥，开发用 reload，生产用 workers=CPU*2+1
- **没设全局超时**：单个请求挂死会拖垮 worker。在 uvicorn 启动加 `--timeout-keep-alive 5 --timeout-graceful-shutdown 30`
