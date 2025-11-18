#!/bin/bash

# pwperf Python TUI 优化测试脚本
# 测试优化后的 TUI 功能

set -e

echo "=========================================="
echo "pwperf Python TUI 优化测试"
echo "=========================================="
echo ""

# 检查 pwperf 是否安装
if ! command -v pwperf &> /dev/null; then
    echo "❌ pwperf 未安装，请先安装："
    echo "   cd pwperf && pip install -e ."
    exit 1
fi

echo "✅ pwperf 已安装"
echo ""

# 测试 1: 基本 TUI 测试（10 个请求）
echo "=========================================="
echo "测试 1: 基本 TUI 测试（10 个请求）"
echo "=========================================="
echo ""
echo "运行命令: pwperf run --url https://example.com --requests 10 --tui"
echo ""

pwperf run --url https://example.com --requests 10 --tui

echo ""
echo "✅ 测试 1 完成"
echo ""

# 测试 2: 持续时长模式（10 秒）
echo "=========================================="
echo "测试 2: 持续时长模式（10 秒）"
echo "=========================================="
echo ""
echo "运行命令: pwperf run --url https://example.com --duration 10 --tui"
echo ""

pwperf run --url https://example.com --duration 10 --tui

echo ""
echo "✅ 测试 2 完成"
echo ""

# 测试 3: 多虚拟用户（5 个用户，20 个请求）
echo "=========================================="
echo "测试 3: 多虚拟用户（5 个用户，20 个请求）"
echo "=========================================="
echo ""
echo "运行命令: pwperf run --url https://example.com --vusers 5 --requests 20 --tui"
echo ""

pwperf run --url https://example.com --vusers 5 --requests 20 --tui

echo ""
echo "✅ 测试 3 完成"
echo ""

# 总结
echo "=========================================="
echo "✅ 所有测试完成！"
echo "=========================================="
echo ""
echo "优化内容："
echo "  1. ✅ Response Time Histogram 添加了坐标轴说明"
echo "  2. ✅ 添加了 Total Requests Statistics 面板"
echo "  3. ✅ 改进了布局（6 面板布局）"
echo "  4. ✅ 添加了 Header 和 Footer"
echo ""
echo "请检查 TUI 界面是否符合预期："
echo "  - Header 显示测试信息（进度、成功、错误）"
echo "  - Real-time Statistics 显示最近 10s 的统计"
echo "  - Response Time Histogram 有坐标轴说明"
echo "  - Total Requests Statistics 显示 Min/Max/Avg"
echo "  - Footer 显示键盘快捷键"
echo ""

