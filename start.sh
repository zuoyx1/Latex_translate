#!/bin/bash

# 数学公式识别与翻译工具 - Linux/Mac启动脚本

echo "================================================"
echo "  数学公式识别与翻译工具"
echo "================================================"
echo ""

# 检查Python是否安装
if ! command -v python3 &> /dev/null; then
    echo "❌ 错误: 未找到Python3"
    echo "请先安装Python 3.8或更高版本"
    exit 1
fi

echo "✓ Python版本: $(python3 --version)"
echo ""

# 检查是否存在虚拟环境
if [ ! -d "venv" ]; then
    echo "📦 创建虚拟环境..."
    python3 -m venv venv
    echo "✓ 虚拟环境创建完成"
fi

# 激活虚拟环境
echo "🔧 激活虚拟环境..."
source venv/bin/activate

# 检查是否需要安装依赖
if [ ! -f "venv/.dependencies_installed" ]; then
    echo "📥 安装依赖包..."
    pip install --upgrade pip
    pip install -r requirements.txt
    touch venv/.dependencies_installed
    echo "✓ 依赖安装完成"
else
    echo "✓ 依赖已安装"
fi

# 检查.env文件
if [ ! -f ".env" ]; then
    echo ""
    echo "⚠️  警告: 未找到 .env 配置文件"
    echo "请参考 config_example.txt 创建 .env 文件并配置API密钥"
    echo ""
    read -p "按回车键继续..."
fi

echo ""
echo "🚀 启动Flask服务..."
echo "================================================"
echo ""

# 启动Flask应用
python app.py

# 脚本结束时提示
echo ""
echo "================================================"
echo "服务已停止"
echo "================================================"

