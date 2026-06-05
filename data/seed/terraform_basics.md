# Terraform 核心：基础设施即代码

## IaC 理念

用声明式配置文件定义服务器、网络、数据库等基础设施，实现版本控制和可复现部署。

```hcl
# AWS EC2 示例
resource "aws_instance" "web" {
  ami           = "ami-0c55b159cbfafe1f0"
  instance_type = "t3.micro"
  tags = { Name = "web-server" }
}
```

## Terraform 工作流

```bash
terraform init      # 初始化 providers
terraform plan      # 预览变更
terraform apply     # 执行
terraform destroy   # 销毁
```

## State 管理

- State 记录真实资源和配置的映射关系
- 存储在 S3 等远程后端（不要存本地）
- 多人协作需要 State Locking（DynamoDB）

## 核心概念

| 概念 | 说明 |
|------|------|
| Provider | 云平台适配器（AWS/Azure/GCP） |
| Resource | 要管理的单个基础设施对象 |
| Data Source | 读取已有资源信息 |
| Variable | 输入参数 |
| Output | 输出值给外部使用 |
| Module | 可复用的 Terraform 配置单元 |
