# AWS 核心服务速查

## 计算

| 服务 | 说明 |
|------|------|
| EC2 | 虚拟机 |
| Lambda | 无服务器函数 |
| ECS / EKS | 容器编排 |
| Fargate | Serverless 容器 |

## 存储

| 服务 | 说明 |
|------|------|
| S3 | 对象存储（无限容量） |
| EBS | 块存储（挂载 EC2） |
| EFS | 共享文件系统 |
| Glacier | 归档存储（秒级检索） |

## 数据库

| 服务 | 说明 |
|------|------|
| RDS | 托管关系型（MySQL/PG/Aurora） |
| DynamoDB | 全托管 NoSQL |
| ElastiCache | 托管 Redis/Memcached |

## 网络

| 服务 | 说明 |
|------|------|
| VPC | 虚拟私有网络 |
| CloudFront | CDN |
| Route 53 | DNS |
| ELB / ALB | 负载均衡 |

## 安全
- IAM：身份与权限管理
- Security Groups：虚拟防火墙（实例级）
- WAF：Web 应用防火墙
- KMS：密钥管理
