# Linux 核心：服务器必备技能

## 文件系统

```
/ (根)
├── /etc   配置
├── /var   可变数据（日志）
├── /tmp   临时文件
├── /opt   第三方软件
├── /home  用户目录
└── /usr   用户程序
```

## 常用命令

```bash
# 进程
ps aux | grep nginx
top / htop
kill -9 PID

# 磁盘
df -h          # 磁盘空间
du -sh *       # 目录大小
lsblk          # 块设备

# 网络
ss -tlnp       # 监听端口
netstat -i     # 网卡统计
curl -v https://example.com

# 权限
chmod 755 script.sh
chown user:group file
```

## shell 快捷键

| 快捷键 | 作用 |
|--------|------|
| Ctrl+R | 搜索历史命令 |
| Ctrl+A/E | 行首/行尾 |
| Ctrl+U/K | 删除光标前/后 |
| Ctrl+L | 清屏 |
| !! | 重复上一条命令 |
| !$ | 上一条命令的最后一个参数 |
