#!/usr/bin/env bash
set -e

if [ ! -x .venv/bin/uvicorn ]; then
    echo "[ERROR] 未找到 .venv，请先执行: ./install.sh"
    exit 1
fi

cat <<'BANNER'
===============================================
  Code Pilot Backend 正在启动...

  启动完成后，浏览器打开:  http://localhost:8000
  接口文档:                 http://localhost:8000/docs

  按 Ctrl+C 可停止服务
===============================================
BANNER

./.venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000
