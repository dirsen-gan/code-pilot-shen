# Nginx 核心：反向代理与负载均衡

## 常用配置

```nginx
server {
    listen 80;
    server_name example.com;

    # 静态文件
    location / {
        root /var/www/html;
        try_files $uri $uri/ /index.html;
    }

    # API 反向代理
    location /api/ {
        proxy_pass http://localhost:8000/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## 负载均衡

```nginx
upstream backend {
    least_conn;  # 最少连接算法
    server 10.0.0.1:8000 weight=5;
    server 10.0.0.2:8000 weight=3;
    server 10.0.0.3:8000 backup;  # 备份
}
```

## HTTPS 配置

```nginx
server {
    listen 443 ssl http2;
    ssl_certificate     /etc/ssl/cert.pem;
    ssl_certificate_key /etc/ssl/key.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
}
```

## 常用优化
- `gzip on` 压缩响应
- `client_max_body_size` 限制上传大小
- `limit_req_zone` 限制请求频率
- `proxy_cache` 缓存后端响应
