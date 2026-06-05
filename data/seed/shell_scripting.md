# Shell 脚本核心：自动化的基石

## Bash 基础

```bash
#!/bin/bash
set -euo pipefail  # 严格模式：遇错退出

# 变量
NAME="Alice"
echo "Hello $NAME"
echo "Script: ${0}"
echo "Args: $@"

# 条件判断
if [[ -f "config.txt" ]]; then
    echo "config exists"
elif [[ -d "src/" ]]; then
    echo "src dir exists"
fi
```

## 常用模式

```bash
# 遍历文件
for file in *.txt; do
    echo "Processing $file"
done

# while 循环读文件
while IFS= read -r line; do
    echo "$line"
done < input.txt

# 函数
function deploy() {
    local env=$1
    echo "Deploying to $env"
    docker compose -f "docker-compose.$env.yml" up -d
}
```

## 文本处理三板斧

| 命令 | 用途 |
|------|------|
| `grep` | 搜索 |
| `sed` | 替换 |
| `awk` | 列处理 |

```bash
# 查找包含 ERROR 的行
grep "ERROR" app.log | wc -l

# 替换第 3 个字段
awk '$3 > 100 {print $1, $3}' data.txt

# 批量重命名
for f in *.jpeg; do mv "$f" "${f%.jpeg}.jpg"; done
```

## 安全注意
- 始终引用变量 `"$var"` 防止空格分词
- 不要 `rm -rf $DIR/`，加保护 `[[ -n "$DIR" ]]`
- 用 shellcheck 检查脚本
- 敏感信息用环境变量不要硬编码
