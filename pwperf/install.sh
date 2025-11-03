#!/bin/bash
# Pwperf 安装脚本

set -e  # 出错即退出

echo "=========================================="
echo "🚀 Pwperf 安装脚本"
echo "=========================================="
echo ""

# 检查 Python 版本
echo "🔍 检查 Python 版本..."
python_version=$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
required_version="3.9"

if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" = "$required_version" ]; then
    echo "✅ Python 版本检查通过: $python_version"
else
    echo "❌ 错误: 需要 Python 3.9 或更高版本，当前版本: $python_version"
    exit 1
fi

# 创建虚拟环境
echo ""
echo "📦 创建虚拟环境..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✅ 虚拟环境创建完成"
else
    echo "ℹ️  虚拟环境已存在"
fi

# 激活虚拟环境
echo ""
echo "🔄 激活虚拟环境..."
source venv/bin/activate
echo "✅ 虚拟环境已激活"

# 升级 pip
echo ""
echo "⬆️  升级 pip..."
pip install --upgrade pip
echo "✅ pip 升级完成"

# 安装依赖
echo ""
echo "📚 安装 Python 依赖..."
pip install -r requirements.txt
echo "✅ 依赖安装完成"

# 安装 Playwright 浏览器
echo ""
echo "🌐 安装 Playwright 浏览器..."
playwright install chromium
echo "✅ 浏览器安装完成"

# 构建项目
echo ""
echo "🔨 构建项目..."
pip install -e .
echo "✅ 项目构建完成"

echo ""
echo "=========================================="
echo "✅ 安装完成！"
echo "=========================================="
echo ""
echo "使用方法:"
echo ""
echo "1. 激活虚拟环境:"
echo "   source venv/bin/activate"
echo ""
echo "2. 运行测试:"
echo "   pwperf run -u 10 -d 60 --url https://example.com"
echo ""
echo "3. 运行快速测试:"
echo "   python examples/quick_test.py"
echo ""
echo "4. 运行示例:"
echo "   python examples/basic_example.py"
echo ""
echo "=========================================="
