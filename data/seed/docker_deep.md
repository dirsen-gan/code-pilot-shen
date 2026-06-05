# Docker 深入：容器化实战

## Dockerfile 最佳实践

```dockerfile
# 多阶段构建 —— 构建环境和运行环境分离
FROM python:3.11 AS builder
COPY requirements.txt .
RUN pip install --user -r requirements.txt

FROM python:3.11-slim
COPY --from=builder /root/.local /root/.local
COPY app/ /app/
CMD ["python", "/app/main.py"]
```

## Docker Compose

```yaml
services:
  app:
    build: .
    ports: ["8000:8000"]
    depends_on:
      db:
        condition: service_healthy
    environment:
      - DATABASE_URL=postgresql://db:5432/app

  db:
    image: postgres:16-alpine
    healthcheck:
      test: ["CMD", "pg_isready"]
      interval: 5s
    volumes:
      - pgdata:/var/lib/postgresql/data
volumes:
  pgdata:
```

## 常用命令

| 命令 | 作用 |
|------|------|
| `docker logs -f` | 实时日志 |
| `docker exec -it` | 进入容器 |
| `docker inspect` | 查看详情 |
| `docker system prune` | 清理无用资源 |
| `docker stats` | 容器资源监控 |
