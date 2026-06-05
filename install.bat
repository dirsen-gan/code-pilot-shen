@echo off
chcp 65001 >nul
setlocal

echo ===============================================
echo   Code Pilot Backend - 安装依赖 (Windows)
echo ===============================================
echo.

where python >nul 2>nul
if errorlevel 1 (
    echo [ERROR] 未检测到 Python，请先安装 Python 3.11 或更高版本
    echo 下载: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [1/3] 创建 Python 虚拟环境 .venv ...
python -m venv .venv
if errorlevel 1 (
    echo [ERROR] 创建虚拟环境失败，可能 Python 版本过低（需 3.11+）
    pause
    exit /b 1
)

echo [2/3] 升级 pip ...
.venv\Scripts\python -m pip install --upgrade pip -i https://pypi.tuna.tsinghua.edu.cn/simple

echo [3/3] 安装依赖（从清华镜像源加速） ...
.venv\Scripts\pip install -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements.txt
if errorlevel 1 (
    echo [ERROR] pip 安装失败，请检查网络
    pause
    exit /b 1
)

echo.
echo ===============================================
echo   安装完成！下一步: 双击 run.bat 启动服务
echo ===============================================
pause
