#!/usr/bin/env bash
set -e

echo "==============================================="
echo "  Code Pilot Backend - 安装依赖 (macOS/Linux)"
echo "==============================================="
echo ""

if ! command -v python3 >/dev/null 2>&1; then
    echo "[ERROR] 未检测到 python3，请先安装 Python 3.11+"
    exit 1
fi

PY_VER=$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
echo "检测到 Python ${PY_VER}"

if ! python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)'; then
    echo "[ERROR] Python 版本过低，需 3.11+"
    exit 1
fi

echo "[1/3] 创建 Python 虚拟环境 .venv ..."
python3 -m venv .venv

echo "[2/3] 升级 pip ..."
./.venv/bin/python -m pip install --upgrade pip -i https://pypi.tuna.tsinghua.edu.cn/simple

echo "[3/3] 安装依赖（从清华镜像源加速） ..."
./.venv/bin/pip install -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements.txt

echo ""
echo "==============================================="
echo "  安装完成！下一步: ./run.sh 启动服务"
echo "==============================================="
