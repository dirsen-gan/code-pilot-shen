@echo off
chcp 65001 >nul

if not exist .venv\Scripts\python.exe (
    echo [ERROR] 未找到 .venv，请先双击 install.bat 安装依赖
    pause
    exit /b 1
)

echo ===============================================
echo   Code Pilot Backend 正在启动...
echo.
echo   启动完成后，浏览器打开:  http://localhost:8000
echo   接口文档:                 http://localhost:8000/docs
echo.
echo   按 Ctrl+C 可停止服务
echo ===============================================
echo.

.venv\Scripts\uvicorn app.main:app --host 0.0.0.0 --port 8000
