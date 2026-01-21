@echo off
chcp 65001 >nul
title 数学公式识别与翻译工具

echo ================================================
echo   数学公式识别与翻译工具
echo ================================================
echo.

:: 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 错误: 未找到Python
    echo 请先安装Python 3.8或更高版本
    echo 下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)

for /f "tokens=*" %%i in ('python --version') do set PYTHON_VERSION=%%i
echo ✓ %PYTHON_VERSION%
echo.

:: 检查是否存在虚拟环境
if not exist "venv\" (
    echo 📦 创建虚拟环境...
    python -m venv venv
    echo ✓ 虚拟环境创建完成
)

:: 激活虚拟环境
echo 🔧 激活虚拟环境...
call venv\Scripts\activate.bat

:: 检查是否需要安装依赖
if not exist "venv\.dependencies_installed" (
    echo 📥 安装依赖包...
    python -m pip install --upgrade pip
    pip install -r requirements.txt
    echo. > venv\.dependencies_installed
    echo ✓ 依赖安装完成
) else (
    echo ✓ 依赖已安装
)

:: 检查.env文件
if not exist ".env" (
    echo.
    echo ⚠️  警告: 未找到 .env 配置文件
    echo 请参考 config_example.txt 创建 .env 文件并配置API密钥
    echo.
    pause
)

echo.
echo 🚀 启动Flask服务...
echo ================================================
echo.

:: 启动Flask应用
python app.py

:: 脚本结束时提示
echo.
echo ================================================
echo 服务已停止
echo ================================================
pause

