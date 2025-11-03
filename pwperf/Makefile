.PHONY: install test clean build lint

# 安装依赖
install:
	@echo "📦 安装依赖..."
	pip install -r requirements.txt
	@echo "✅ 依赖安装完成"

# 安装 Playwright 浏览器
install-browsers:
	@echo "🌐 安装 Playwright 浏览器..."
	playwright install chromium
	@echo "✅ 浏览器安装完成"

# 运行快速测试
test:
	@echo "🧪 运行快速测试..."
	python examples/quick_test.py

# 运行示例测试
example:
	@echo "📝 运行示例测试..."
	python examples/basic_example.py

# 构建项目
build:
	@echo "🔨 构建项目..."
	pip install -e .
	@echo "✅ 构建完成"

# 代码格式化
fmt:
	@echo "✨ 格式化代码..."
	black pwperf tests examples
	isort pwperf tests examples
	@echo "✅ 格式化完成"

# 运行 lint
lint:
	@echo "🔍 代码检查..."
	flake8 pwperf tests examples
	@echo "✅ 检查完成"

# 运行测试套件
pytest:
	@echo "🧪 运行测试套件..."
	pytest tests/ -v
	@echo "✅ 测试完成"

# 清理
clean:
	@echo "🧹 清理临时文件..."
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf .pytest_cache
	rm -f report.html
	rm -f metrics.json
	@echo "✅ 清理完成"

# 显示帮助
help:
	@echo "Pwperf - Makefile 命令"
	@echo ""
	@echo "可用命令:"
	@echo "  install          - 安装依赖"
	@echo "  install-browsers - 安装 Playwright 浏览器"
	@echo "  build            - 构建项目"
	@echo "  test             - 运行快速测试"
	@echo "  example          - 运行示例测试"
	@echo "  fmt              - 格式化代码"
	@echo "  lint             - 代码检查"
	@echo "  pytest           - 运行测试套件"
	@echo "  clean            - 清理临时文件"
	@echo "  help             - 显示帮助信息"
