# Kubernetes 核心概念

## 核心组件

```
Master: API Server → etcd ← Controller Manager ← Scheduler
Worker: kubelet → kube-proxy → Container Runtime
```

## 核心对象

| 对象 | 作用 |
|------|------|
| Pod | 最小部署单元（1+ 容器共享网络） |
| Deployment | 管理 Pod 副本，滚动更新 |
| Service | 稳定网络入口 + 负载均衡 |
| ConfigMap/Secret | 配置管理 |
| Ingress | HTTP 路由 |
| StatefulSet | 有状态应用 |
| Job/CronJob | 一次性/定时任务 |

## 声明式配置

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: app
spec:
  replicas: 3
  selector:
    matchLabels:
      app: backend
  template:
    metadata:
      labels:
        app: backend
    spec:
      containers:
        - name: app
          image: app:v1.0.0
          ports:
            - containerPort: 8000
          readinessProbe:
            httpGet:
              path: /health
              port: 8000
```

## K8s vs Docker Compose

| 维度 | Docker Compose | K8s |
|------|---------------|-----|
| 规模 | 单机 | 集群 |
| 服务发现 | DNS | 内置 |
| 滚动更新 | 无 | 原生支持 |
| 自愈 | 需 restart 策略 | 自动重启 |
| 复杂度 | 低 | 高 |
