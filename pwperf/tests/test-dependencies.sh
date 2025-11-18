#!/bin/bash

# 测试 pwperf 依赖安装脚本

set -e

echo "🔍 检查 pwperf 依赖..."
echo ""

# 检查 Python 版本
echo "1️⃣ 检查 Python 版本..."
python3 --version
echo ""

# 检查是否在虚拟环境中
if [[ -z "$VIRTUAL_ENV" ]]; then
    echo "⚠️  警告: 未检测到虚拟环境"
    echo "   建议创建虚拟环境："
    echo "   python3 -m venv venv"
    echo "   source venv/bin/activate"
    echo ""
fi

# 安装依赖
echo "2️⃣ 安装依赖..."
pip install -r requirements.txt
echo ""

# 验证关键依赖
echo "3️⃣ 验证关键依赖..."

echo "   检查 playwright..."
python3 -c "import playwright; print(f'   ✅ playwright {playwright.__version__}')"

echo "   检查 rich..."
python3 -c "import rich; print(f'   ✅ rich {rich.__version__}')"

echo "   检查 click..."
python3 -c "import click; print(f'   ✅ click {click.__version__}')"

echo "   检查 pandas..."
python3 -c "import pandas; print(f'   ✅ pandas {pandas.__version__}')"

echo "   检查 numpy..."
python3 -c "import numpy; print(f'   ✅ numpy {numpy.__version__}')"

echo ""

# 验证 TUI 模块
echo "4️⃣ 验证 TUI 模块..."
python3 -c "
from pwperf.tui.renderer import TUIRenderer
from pwperf.tui.aggregator import TUIAggregator
from pwperf.tui.models import RequestResult, ErrorResult, WindowStats, TotalStats
print('   ✅ TUI 模块导入成功')
"

echo ""

# 验证键盘交互依赖（仅 Unix/Linux/macOS）
echo "5️⃣ 验证键盘交互依赖..."
if [[ "$OSTYPE" == "darwin"* ]] || [[ "$OSTYPE" == "linux-gnu"* ]]; then
    python3 -c "
import sys
import select
import termios
import tty
print('   ✅ 键盘交互依赖可用 (termios, select)')
"
else
    echo "   ⚠️  Windows 平台暂不支持键盘交互"
fi

echo ""
echo "✅ 所有依赖检查完成！"
echo ""
echo "📋 下一步："
echo "   1. 安装 Playwright 浏览器: playwright install chromium"
echo "   2. 运行测试: python -m pwperf.cli --url https://example.com --vusers 3 --duration 10"
echo ""

