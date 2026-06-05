# 密码学核心：从理论到工程实践

## 对称加密

同一密钥加解密。适合大量数据。

```python
# AES-GCM (推荐：加密+认证一体化)
from cryptography.fernet import Fernet
key = Fernet.generate_key()
f = Fernet(key)
encrypted = f.encrypt(b"secret data")
```

| 算法 | 秘钥长度 | 现状 |
|------|---------|------|
| AES-256-GCM | 256 bit | 推荐 |
| ChaCha20-Poly1305 | 256 bit | 移动端推荐 |
| DES/3DES | 56/168 bit | 已弃用 |
| RC4 | 可变 | 已破解 |

## 非对称加密

公钥加密，私钥解密。适合密钥交换和签名。

- **RSA**：2048/4096 bit，PKCS#1 v2.2
- **ECDSA**：256 bit，等同 RSA 3072 bit 安全性
- **Ed25519**：现代推荐，快且安全

## 哈希函数

| 算法 | 输出 | 现状 |
|------|------|------|
| SHA-256 | 256 bit | 推荐 |
| SHA-3 | 可变 | 新标准 |
| SHA-1 | 160 bit | 已破解 |
| MD5 | 128 bit | 绝不用于安全 |

## JWT 结构

```
Header.Payload.Signature
eyJhbG... .eyJzdW... .SflKxw...
```

- 不要存敏感信息在 Payload（Base64 解码即见）
- 秘钥至少 32 字节
- 设置合理过期时间（通常 15 分钟 Access + 7 天 Refresh）
- 退出登录需服务端黑名单或缩短有效期
