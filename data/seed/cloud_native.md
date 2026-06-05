# 云原生 12-Factor App

## 12 要素

| # | 要素 | 说明 |
|---|------|------|
| 1 | Codebase | 一份代码，多份部署 |
| 2 | Dependencies | 显式声明依赖 |
| 3 | Config | 环境变量存储配置 |
| 4 | Backing Services | 附加资源视为服务 |
| 5 | Build/Release/Run | 严格分离构建和运行 |
| 6 | Processes | 无状态进程 |
| 7 | Port Binding | 通过端口暴露服务 |
| 8 | Concurrency | 进程模型扩展 |
| 9 | Disposability | 快速启动优雅关闭 |
| 10 | Dev/Prod Parity | 环境尽可能一致 |
| 11 | Logs | 日志作为事件流 |
| 12 | Admin Processes | 管理任务一次性运行 |

## 云原生技术栈

```
容器化 (Docker) → 编排 (K8s) → 服务网格 (Istio)
→ 可观测 (Prometheus/Grafana/Jaeger)
→ CI/CD (ArgoCD) → GitOps
```

## 核心原则
- 不可变基础设施：不修改运行中容器，而是重建
- 声明式 API：描述期望状态，系统自动调和
- 服务自愈：健康检查 + 自动重启 + 自动扩容
