# LLM 服务部署与可观测性：Docker、Nginx、Prometheus 全套

## 部署架构总览

生产 LLM 服务的最小拓扑：

```
用户 ──HTTPS──> Nginx (反代 + TLS) ──HTTP──> Uvicorn (FastAPI app) ──> LLM API / 本地模型
                    │                              │
                    └─> 静态前端 (dist)             ├─> Redis (缓存/限流)
                                                    └─> MySQL (用户/会话/计费)

Prometheus 抓取 /metrics ──> Grafana 看板
Loki 收集应用日志 ────────> Grafana 看板
```

## 多阶段 Dockerfile

为什么多阶段：基础镜像（含 build-essential、torch wheel）几个 G，最终运行时不需要这些。

```dockerfile
# ===== Stage 1: builder =====
FROM python:3.11-slim AS builder

ENV PIP_NO_CACHE_DIR=1 PIP_DISABLE_PIP_VERSION_CHECK=1
WORKDIR /build

# 用 uv 装包，比 pip 快 10x
RUN pip install uv
COPY requirements.txt .
RUN uv pip install --system --target /deps -r requirements.txt

# ===== Stage 2: runtime =====
FROM python:3.11-slim

# 运行时不需要 root
RUN useradd -m -u 1000 app
USER app
WORKDIR /app

COPY --from=builder /deps /usr/local/lib/python3.11/site-packages
COPY --chown=app:app . .

ENV PYTHONUNBUFFERED=1
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s --retries=3 \
    CMD python -c "import httpx; httpx.get('http://localhost:8000/api/health').raise_for_status()"

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", \
     "--workers", "4", "--timeout-keep-alive", "5"]
```

镜像大小：单阶段 1.8GB → 多阶段 380MB。

## docker-compose.yml 编排

```yaml
version: "3.9"
services:
  api:
    build: .
    image: code-pilot:0.1.0
    env_file: .env
    ports: ["127.0.0.1:8000:8000"]   # 只对本机暴露，外网走 Nginx
    depends_on: [redis, mysql]
    restart: unless-stopped
    deploy:
      resources:
        limits: { memory: 2G, cpus: "2.0" }

  redis:
    image: redis:7-alpine
    volumes: ["redis_data:/data"]
    restart: unless-stopped

  mysql:
    image: mysql:8.0
    environment:
      MYSQL_ROOT_PASSWORD: ${MYSQL_ROOT_PASSWORD}
      MYSQL_DATABASE: code_pilot
    volumes: ["mysql_data:/var/lib/mysql"]
    restart: unless-stopped

  prometheus:
    image: prom/prometheus:latest
    volumes: ["./ops/prometheus.yml:/etc/prometheus/prometheus.yml:ro"]
    ports: ["127.0.0.1:9090:9090"]

  grafana:
    image: grafana/grafana:latest
    ports: ["127.0.0.1:3000:3000"]
    volumes: ["grafana_data:/var/lib/grafana"]

volumes: { redis_data:, mysql_data:, grafana_data: }
```

## Nginx 反代 + HTTPS

```nginx
server {
    listen 443 ssl http2;
    server_name yourdomain.com;

    ssl_certificate     /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;

    location /api/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;

        # SSE 关键配置：禁用缓冲，否则前端要等到流结束才能渲染
        proxy_buffering off;
        proxy_cache off;
        proxy_read_timeout 600s;        # LLM 长响应不要被中断
    }

    location / {
        root /var/www/dist;
        try_files $uri $uri/ /index.html;
    }
}

server {
    listen 80;
    server_name yourdomain.com;
    return 301 https://$host$request_uri;
}
```

`proxy_buffering off` 是 SSE 必须项，忘了写前端会一直显示空白直到流结束。

## Prometheus 指标埋点

LLM 服务必看的 4 个指标：**P95 延迟、QPS、失败率、token 吞吐**。

```python
from prometheus_client import Counter, Histogram, make_asgi_app

LLM_REQUESTS = Counter(
    "llm_requests_total",
    "Total LLM requests",
    ["agent", "provider", "status"],
)
LLM_LATENCY = Histogram(
    "llm_request_seconds",
    "LLM request latency",
    ["agent", "provider"],
    buckets=[0.5, 1.0, 2.0, 5.0, 10.0, 20.0, 60.0],
)
LLM_TOKENS = Counter(
    "llm_tokens_total",
    "LLM token usage",
    ["agent", "provider", "kind"],  # kind = prompt | completion
)

# 暴露 /metrics 端点给 Prometheus 抓
app.mount("/metrics", make_asgi_app())

# 业务代码里埋点
async def call_with_metrics(agent_name, provider, fn, *args):
    start = time.monotonic()
    try:
        resp = await fn(*args)
        LLM_REQUESTS.labels(agent_name, provider, "ok").inc()
        LLM_TOKENS.labels(agent_name, provider, "prompt").inc(resp.usage.prompt_tokens)
        LLM_TOKENS.labels(agent_name, provider, "completion").inc(resp.usage.completion_tokens)
        return resp
    except Exception:
        LLM_REQUESTS.labels(agent_name, provider, "error").inc()
        raise
    finally:
        LLM_LATENCY.labels(agent_name, provider).observe(time.monotonic() - start)
```

## prometheus.yml 抓取配置

```yaml
global:
  scrape_interval: 15s

scrape_configs:
  - job_name: code-pilot
    static_configs:
      - targets: ["api:8000"]
    metrics_path: /metrics
```

## Grafana 看板核心 4 张图

1. **P95/P99 延迟趋势**：`histogram_quantile(0.95, sum(rate(llm_request_seconds_bucket[5m])) by (le, agent))`
2. **QPS 按 Agent 拆分**：`sum(rate(llm_requests_total[1m])) by (agent)`
3. **错误率**：`sum(rate(llm_requests_total{status="error"}[5m])) / sum(rate(llm_requests_total[5m]))`
4. **Token 消耗速率**：`sum(rate(llm_tokens_total[1m])) by (agent, kind)` — 用来估算每分钟烧多少钱

告警规则（Alertmanager）：
- P95 延迟 > 30s 持续 5min → 警告
- 错误率 > 5% 持续 2min → 严重
- 单分钟 token 消耗 > 100k → 异常（可能被刷接口）

## A/B 灰度

切换 LLM provider 或 prompt 模板时，不要直接全量替换：

```python
import hashlib

def pick_variant(user_id: str, canary_pct: int = 10) -> str:
    """按 user_id 一致性哈希，固定比例分到 canary"""
    h = int(hashlib.md5(user_id.encode()).hexdigest(), 16)
    return "canary" if (h % 100) < canary_pct else "stable"

@app.post("/chat")
async def chat(req: ChatRequest, user=Depends(verify_jwt)):
    variant = pick_variant(user["user_id"], canary_pct=10)
    if variant == "canary":
        result = await call_llm_with_new_prompt(req.messages)
    else:
        result = await call_llm_with_old_prompt(req.messages)
    LLM_REQUESTS.labels("chat", "qwen", variant).inc()
    return result
```

按 user_id 哈希保证同一用户每次落到同一分组（不会一会儿新一会儿老感到精神错乱），同时让 Prometheus 指标按 variant 维度对比新老效果。

## 日志策略

- 应用日志统一 JSON 格式，方便 Loki/ELK 解析
- 关键字段：`request_id`、`user_id`、`agent`、`provider`、`prompt_tokens`、`completion_tokens`、`latency_ms`、`status`
- 完整 prompt **不要落日志**（隐私 + 体积）；错误时只记录 prompt 的 SHA256 + 头 100 字符

## 常见坑

- **没设镜像版本 tag，用 `latest`**：回滚时找不到上一个版本。CI 一定要打版本号 + git sha
- **Nginx 没开 `proxy_buffering off`**：SSE 全部 buffer 到流结束才下发，前端体验崩
- **Prometheus 抓取间隔太密**：15s 是经验值，5s 会让指标基数爆炸
- **Grafana 看板写死 datasource 名**：换环境就崩，用变量化的 datasource
- **告警阈值拍脑袋**：先观察一周，按历史 P99 的 1.5 倍设阈值，否则要么狼来了要么漏报
- **健康检查端点做太重**：`/health` 不要查 DB / Redis，否则单依赖挂掉整个服务被认定不健康；分 `/health` (liveness) 和 `/ready` (readiness)
