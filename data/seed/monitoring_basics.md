# 可观测性三支柱：Metrics / Traces / Logs

## 三支柱

```
Metrics: 数值指标（CPU%, QPS, 错误率）
Traces:  请求全链路追踪（哪个环节慢）
Logs:    离散事件记录（错误栈、业务日志）
```

## 常用工具栈

| 层级 | 工具 |
|------|------|
| Metrics 采集 | Prometheus + Node Exporter |
| Metrics 展示 | Grafana |
| Logs 采集 | Loki / ELK (Elasticsearch + Logstash + Kibana) |
| Tracing | Jaeger / Zipkin / OpenTelemetry |
| 告警 | AlertManager / Grafana Alerting |

## Prometheus + Grafana

```yaml
# prometheus.yml
scrape_configs:
  - job_name: 'app'
    static_configs:
      - targets: ['localhost:8000']
```

## 关键监控指标 (RED/USE)

| 方法 | 指标 | 适用 |
|------|------|------|
| RED | Rate, Errors, Duration | 面向服务 |
| USE | Utilization, Saturation, Errors | 面向资源 |

## SLI / SLO / SLA

- **SLI**：服务质量指标（如 99.9% 请求 < 300ms）
- **SLO**：SLI 的目标值
- **SLA**：违反 SLO 的后果（通常涉及赔偿）
