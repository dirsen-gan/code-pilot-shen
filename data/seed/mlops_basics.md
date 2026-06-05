# MLOps 核心：ML 的工程化

## MLOps 成熟度

| Level | 特征 |
|-------|------|
| 0 | 手动流程，无自动化 |
| 1 | CI/CD 自动化部署，CT 未自动化 |
| 2 | CI/CD/CT 全自动（最先进） |

## 核心组件

```
数据 → 特征工程 → 训练 → 评估 → 注册 → 部署 → 监控
                  ↑                           |
                  └───────────────────────────┘
```

## 常用工具栈

| 环节 | 工具 |
|------|------|
| 实验跟踪 | MLflow, Weights & Biases |
| 数据版本 | DVC, LakeFS |
| 特征存储 | Feast, Tecton |
| 流水线 | Kubeflow, Airflow |
| 模型注册 | MLflow Model Registry |
| 模型服务 | BentoML, Triton, vLLM |
| 监控 | Evidently AI, WhyLabs |

## 关键实践
- 实验跟踪记录所有超参数和指标
- 模型版本化，确保可复现
- A/B 测试验证新模型
- 数据/模型漂移监控
- 模型回滚预案
