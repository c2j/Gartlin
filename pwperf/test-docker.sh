#!/bin/bash
# Docker 快速测试脚本

set -e

echo "======================================"
echo "Pwperf Docker 测试脚本"
echo "======================================"
echo ""

# 1. 清理
echo "1. 清理旧容器和镜像..."
docker compose down --remove-orphans || true
docker rmi pwperf:latest 2>/dev/null || true

# 2. 构建
echo ""
echo "2. 构建 Docker 镜像（预计 5-10 分钟）..."
docker compose build

# 3. 运行帮助命令测试
echo ""
echo "3. 测试镜像是否工作..."
docker compose run --rm pwperf --help

echo ""
echo "======================================"
echo "✅ Docker 测试完成！"
echo "======================================"
echo ""
echo "现在可以使用以下命令运行测试："
echo ""
echo "# 运行默认测试"
echo "docker compose run --rm pwperf"
echo ""
echo "# 运行快速测试"
echo "docker compose run --rm pwperf-quick"
echo ""
echo "# 运行压测"
echo "docker compose run --rm pwperf-stress"
echo ""
echo "# 自定义测试"
echo "docker compose run --rm pwperf -u 10 -d 300 --url https://example.com"
echo ""
