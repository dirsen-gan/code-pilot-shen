# CI/CD 核心：持续集成与持续交付

## CI/CD 流水线

```
代码提交 → 构建 → 单元测试 → 集成测试 → 部署 Staging → 部署生产
```

## GitHub Actions

```yaml
name: CI
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"
      - run: pip install -r requirements.txt
      - run: pytest --cov=app tests/

  deploy:
    needs: test
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    steps:
      - name: Deploy via SSH
        uses: appleboy/ssh-action@v1
        with:
          host: ${{ secrets.HOST }}
          username: root
          key: ${{ secrets.SSH_KEY }}
          script: |
            cd /opt/app && git pull && docker compose up -d --build
```

## 常用工具

| 类别 | 工具 |
|------|------|
| 代码托管 | GitHub, GitLab, Gitee |
| CI/CD | GitHub Actions, Jenkins, GitLab CI |
| 镜像仓库 | Docker Hub, Harbor |
| 部署 | ArgoCD, Flux (GitOps) |

## 最佳实践
- 每次提交都触发 CI
- 测试失败阻断合并
- 敏感信息用 Secret，不提交代码仓库
- 部署前在 Staging 验证
- 支持一键回滚
