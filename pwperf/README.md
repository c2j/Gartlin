# Pwperf - Playwright 前端性能测试工具

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

基于 Playwright 的轻量级前端性能采样工具，支持多 VU 并发测试，提供详细的性能指标统计和可视化报告。

## ✨ 特性

- 🚀 **基于真实浏览器**: 使用 Playwright 提供真实的浏览器测试环境
- 👥 **多 VU 并发**: 支持 1-50 个虚拟用户同时测试
- 📊 **丰富的性能指标**: 采集 FCP、LCP、TTI、DOMContentLoaded、Load、JSHeap
- 📈 **可视化报告**: 生成 HTML 报告，包含交互式图表
- 📄 **多格式输出**: 支持 HTML、JSON、PDF 格式
- ✅ **阈值告警**: 自动检测性能是否达标，支持 CI 集成
- 🎯 **简单易用**: 简单的命令行接口，一键运行

## 📦 安装

### 环境要求

- Python 3.9 或更高版本
- macOS、Linux 或 Windows

### 安装步骤

1. **克隆项目**
```bash
git clone https://github.com/gartlin/pwperf.git
cd pwperf
```

2. **创建虚拟环境**（推荐）
```bash
python -m venv venv
source venv/bin/activate  # Linux/macOS
# 或
venv\Scripts\activate  # Windows
```

3. **安装依赖**
```bash
pip install -r requirements.txt
```

4. **安装浏览器**
```bash
playwright install chromium
```

## 🚀 快速开始

### 基础用法

```bash
# 简单测试：10 个用户运行 60 秒
pwperf run -u 10 -d 60 --url https://example.com

# 指定输出文件
pwperf run -u 20 -d 120 --url https://example.com -o performance_report.html

# 生成 JSON 格式报告
pwperf run -u 5 -d 60 --url https://example.com --output=json -o metrics.json
```

### 参数说明

| 参数 | 短参数 | 描述 | 默认值 |
|------|--------|------|--------|
| `--vusers` | `-u` | 虚拟用户数（1-50） | 1 |
| `--duration` | `-d` | 测试时长（秒，30-3600） | 必填 |
| `--url` | - | 测试页面 URL | 必填 |
| `--sampling-interval` | `-i` | 采样间隔（秒，1-60） | 2 |
| `--headless` | - | 无头模式运行 | true |
| `--output` | - | 输出格式（html/json/pdf） | html |
| `--output-file` | `-o` | 输出文件路径 | 自动生成 |
| `--trace` | - | 启用 trace 模式 | false |
| `--verbose` | `-v` | 详细日志输出 | false |

### 完整示例

```bash
# 生产环境推荐配置
pwperf run \
  --vusers 20 \
  --duration 300 \
  --url https://your-app.com \
  --sampling-interval 2 \
  --output=html \
  --output-file=report.html \
  --verbose
```

## 📊 性能指标

### 采集的指标

1. **Response Time (端到端响应时间)**: 从页面刷新开始到网络空闲的完整时间，包含所有资源加载（XHR、JS、CSS、图片等）
2. **FCP (First Contentful Paint)**: 首次内容绘制
3. **LCP (Largest Contentful Paint)**: 最大内容绘制
4. **TTI (Time To Interactive)**: 可交互时间（简化算法）
5. **DOMContentLoaded**: DOM 内容加载完成
6. **Load**: 页面完全加载
7. **JSHeap**: JavaScript 堆内存使用（仅 Chromium）

### 统计值

每个指标都会计算以下统计值：

- **均值 (Mean)**: 所有样本的平均值
- **中位数 (Median)**: 中位数
- **P50/P90/P95/P99**: 百分位数
- **最小值/最大值**: 范围
- **95% 置信区间**: 置信区间

### 阈值告警

当以下情况发生时，会触发告警：

- 成功率 < 95%
- 端到端响应时间 P90 > 8000ms
- TTI P90 > 5000ms
- FCP P90 > 3000ms
- LCP P90 > 4000ms

告警会导致退出码为 2，方便 CI 集成。

## 📈 报告示例

### HTML 报告

生成的 HTML 报告包含：

1. **测试配置信息**: URL、用户数、时长等
2. **测试结果总览**: 成功率、有效样本数等
3. **性能指标详细统计**: 所有指标的百分位数
4. **交互式趋势图**: 使用 Plotly 生成的动态图表
5. **错误样本明细**: 所有失败样本的详细信息

### JSON 报告

JSON 格式包含完整的结构化数据，方便二次处理和 CI 集成：

```json
{
  "summary": {
    "total_samples": 1500,
    "success_rate": 0.98,
    "test_duration": 300000
  },
  "metrics": {
    "fcp": {
      "p50": 1200.5,
      "p90": 2500.3,
      "p95": 3100.8
    }
  }
}
```

## 🛠️ 开发

### 项目结构

```
pwperf/
├── pwperf/
│   ├── __init__.py
│   ├── cli.py              # 命令行入口
│   ├── runner.py           # 测试执行引擎
│   ├── collector.py        # 性能指标采集
│   ├── stats.py            # 统计计算
│   ├── reporter.py         # 报告生成
│   └── templates/
│       └── report.html     # HTML 报告模板
├── tests/                  # 测试文件
├── requirements.txt
├── pyproject.toml
└── README.md
```

### 运行测试

```bash
pytest tests/
```

### 核心模块

- **runner.py**: 测试执行引擎，支持多 VU 并发
- **collector.py**: 使用 Performance API 采集性能指标
- **stats.py**: 使用 pandas 进行统计分析
- **reporter.py**: 生成 HTML/JSON/PDF 报告

## 🔧 CI 集成

### GitHub Actions 示例

```yaml
name: Performance Test

on: [push, pull_request]

jobs:
  performance:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
        with:
          python-version: '3.11'

      - name: Install dependencies
        run: |
          pip install -r requirements.txt
          playwright install chromium

      - name: Run performance test
        run: |
          pwperf run -u 10 -d 60 --url https://your-app.com
        continue-on-error: true

      - name: Upload report
        uses: actions/upload-artifact@v2
        with:
          name: performance-report
          path: report.html
```

### Jenkins Pipeline 示例

```groovy
pipeline {
    agent any

    stages {
        stage('Performance Test') {
            steps {
                sh 'pip install -r requirements.txt'
                sh 'playwright install chromium'

                script {
                    def result = sh(
                        script: 'pwperf run -u 20 -d 300 --url https://your-app.com',
                        returnStatus: true
                    )

                    if (result != 0) {
                        error('Performance test failed')
                    }
                }
            }
        }
    }
}
```

## ⚠️ 注意事项

1. **系统资源**: 建议 8C16G 内存的机器可以稳定运行 20-30 VU
2. **网络**: 确保测试环境的网络稳定
3. **浏览器依赖**: 首次运行会自动下载浏览器，请耐心等待
4. **采样间隔**: 建议不要设置过小的采样间隔（至少 1 秒）
5. **测试时长**: 建议至少 30 秒以获得有意义的统计数据

## 🔄 P1 路线图

- [ ] 支持登录态测试（Cookie/Token）
- [ ] 支持 Firefox/WebKit 浏览器
- [ ] 分布式调度（多节点）
- [ ] 实时 Web 控制台
- [ ] 自定义测试脚本（点击、滚动等）
- [ ] 基准对比和趋势分析
- [ ] Core Web Vitals 官方预算检查

## 📝 许可证

MIT License - 详见 [LICENSE](LICENSE) 文件

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📧 联系方式

- 作者: Gartlin Team
- 邮箱: team@gartlin.dev
- 主页: https://github.com/gartlin/pwperf

---

**让性能测试变得简单！** 🎉
