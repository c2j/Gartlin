#!/bin/bash

# TUI 对齐测试脚本
# 测试 Python TUI 与 JS TUI 的对齐效果

set -e

echo "=========================================="
echo "pwperf Python TUI 对齐测试"
echo "=========================================="
echo ""

# 检查是否在 pwperf 目录
if [ ! -f "setup.py" ]; then
    echo "❌ 错误: 请在 pwperf 目录下运行此脚本"
    exit 1
fi

# 测试 1: 基本 TUI 测试（10 秒）
echo "📊 测试 1: 基本 TUI 测试（10 秒）"
echo "----------------------------------------"
python -m pwperf.cli \
    --url https://example.com \
    --vusers 3 \
    --duration 10 \
    --sampling-interval 2 \
    --fps 16

echo ""
echo "✅ 测试 1 完成"
echo ""

# 测试 2: 多虚拟用户（5 个用户，15 秒）
echo "📊 测试 2: 多虚拟用户（5 个用户，15 秒）"
echo "----------------------------------------"
python -m pwperf.cli \
    --url https://example.com \
    --vusers 5 \
    --duration 15 \
    --sampling-interval 2 \
    --fps 16

echo ""
echo "✅ 测试 2 完成"
echo ""

# 测试 3: 使用 demo_tui.py
echo "📊 测试 3: 使用 demo_tui.py（30 秒模拟测试）"
echo "----------------------------------------"
python examples/demo_tui.py

echo ""
echo "✅ 测试 3 完成"
echo ""

echo "=========================================="
echo "✅ 所有测试完成！"
echo "=========================================="
echo ""
echo "📋 验证清单："
echo "  ✅ Header 显示 URL、VUsers、Duration、Elapsed、Remaining、Progress"
echo "  ✅ Real-time Statistics 显示 P50/P90/P95/Mean/Min/Max（7 列）"
echo "  ✅ TTFB/FCP/LCP/TTI 显示完整统计（不再是 N/A）"
echo "  ✅ Histogram 使用 8 个动态桶"
echo "  ✅ Time Series 显示 Last 60s"
echo "  ✅ Total Statistics 显示 Total/Success/Failed/Min/Max/Avg（7 列）"
echo "  ✅ Footer 显示 q/p/r/s 快捷键"
echo "  ✅ 键盘交互：p 暂停、r 恢复、s 保存快照、q 退出"
echo ""
echo "💡 提示："
echo "  - 测试期间可以按 'p' 暂停，按 'r' 恢复"
echo "  - 按 's' 保存当前快照到 JSON 文件"
echo "  - 按 'q' 退出测试"
echo ""

