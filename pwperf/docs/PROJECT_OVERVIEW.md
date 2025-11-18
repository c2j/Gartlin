# Pwperf 项目概览

## 📁 项目结构

```
pwperf/
├── 📄 README.md                    # 完整项目文档
├── 📄 QUICKSTART.md                # 快速开始指南
├── 📄 requirements.txt             # Python 依赖列表
├── 📄 pyproject.toml              # 项目配置文件
├── 📄 Makefile                    # 常用命令快捷方式
├── 📄 .gitignore                  # Git 忽略文件
├── 🔧 install.sh                  # 自动安装脚本
├── 📁 pwperf/                     # 核心代码目录
│   ├── 📄 __init__.py
│   ├── 🔧 cli.py                  # 命令行接口
│   ├── 🔧 runner.py               # 测试执行引擎
│   ├── 🔧 collector.py            # 性能指标采集器
│   ├── 🔧 stats.py                # 统计计算模块
│   ├── 🔧 reporter.py             # 报告生成器
│   └── 📁 templates/
│       └── 📄 report.html         # HTML 报告模板
├── 📁 examples/                   # 示例脚本
│   ├── 📄 quick_test.py           # 快速测试脚本
│   └── 📄 basic_example.py        # 完整示例脚本
└── 📁 tests/                      # 测试文件（待补充）
```

## 🎯 核心模块详解

### 1. CLI 模块 (cli.py)

**功能**: 命令行入口，提供友好的用户界面

**主要特性**:
- 使用 Click 库实现美观的命令行界面
- 完整的参数验证和错误处理
- 彩色输出和进度提示
- 支持多格式输出 (HTML/JSON/PDF)

**使用示例**:
```bash
pwperf run -u 10 -d 60 --url https://example.com --verbose
```

### 2. 测试执行引擎 (runner.py)

**功能**: 协调整个测试流程，支持多 VU 并发

**核心类**:
- `VUWorker`: 单个虚拟用户工作器
  - 负责单个浏览器的生命周期管理
  - 执行预热 → 采样循环 → 冷却流程
  - 错误处理和自动恢复

- `PerformanceRunner`: 测试执行器
  - 并发管理多个 VUWorker
  - 协调全局测试流程
  - 合并和统计所有结果

**技术实现**:
- 使用 `asyncio` 实现异步并发
- 每个 VU 独立的 Browser Context
- 支持 Context 池化（未来版本）

### 3. 性能指标采集器 (collector.py)

**功能**: 使用浏览器 Performance API 采集性能数据

**采集指标**:
1. **Navigation Timing**: DOMContentLoaded, Load
2. **Paint Timing**: FCP (首次内容绘制), FP (首次绘制)
3. **Largest Contentful Paint (LCP)**: 通过 PerformanceObserver 监听
4. **Time To Interactive (TTI)**: 简化算法 (DOMContentLoaded + 1000ms)
5. **Memory**: JS Heap Size (仅 Chromium)

**技术特点**:
- 所有采集在浏览器端执行（page.evaluate）
- 支持异步监听 LCP 指标
- 自动错误处理和样本过滤

### 4. 统计计算模块 (stats.py)

**功能**: 对采集的样本进行统计分析

**统计指标**:
- 基础统计: 数量、均值、中位数、标准差、最值
- 百分位: P50, P90, P95, P99
- 置信区间: 95% 置信区间
- 成功率: 有效样本 / 总样本

**技术实现**:
- 使用 Pandas 进行高性能数据处理
- 矢量化计算，提高性能
- 自动化阈值检查

**阈值设置**:
- 成功率 < 95% → 告警
- TTI P90 > 5000ms → 告警
- FCP P90 > 3000ms → 告警
- LCP P90 > 4000ms → 告警

### 5. 报告生成器 (reporter.py)

**功能**: 生成多种格式的测试报告

**支持的格式**:

#### HTML 报告
- 使用 Jinja2 模板引擎
- Bootstrap 5 响应式 UI
- Plotly 交互式图表
- 包含完整统计信息和趋势图

#### JSON 报告
- 结构化数据格式
- 适合 CI 集成和二次处理
- 包含所有原始数据

#### PDF 报告
- 基于 HTML 转换
- 适合打印和归档
- 保持与 HTML 相同样式

**图表特点**:
- 使用 Plotly 生成交互式图表
- 自动数据抽样（最多 500 点）
- 6 个子图展示不同指标趋势

### 6. HTML 模板 (templates/report.html)

**设计特色**:
- 现代化响应式设计
- Bootstrap 5 UI 框架
- 渐变色头部和卡片式布局
- 颜色编码的性能指标（绿色/黄色/红色）
- 完整的数据可视化

## 🚀 工作流程

```
1. 用户执行 CLI 命令
   ↓
2. 参数验证和配置设置
   ↓
3. 启动多个 VUWorker
   ↓
4. 每个 VUWorker 执行:
   - 启动浏览器
   - 预热阶段 (访问一次页面)
   - 采样循环 (刷新 → 采集 → 等待)
   - 冷却阶段 (等待 5 秒)
   ↓
5. 收集所有样本数据
   ↓
6. 统计分析 (计算各种百分位数)
   ↓
7. 阈值检查 (生成告警)
   ↓
8. 生成报告 (HTML/JSON/PDF)
   ↓
9. 输出结果和退出码
```

## 📊 性能指标详解

### 1. Response Time (端到端响应时间) ⭐
- **定义**: 从页面刷新开始到网络空闲（networkidle）的完整时间
- **测量范围**: 包含所有资源加载（HTML、JS、CSS、图片、XHR 等）
- **重要性**: **最能体现用户真实感知的页面加载时间**
- **期望值**: < 5000ms (P90 < 8000ms)
- **说明**: 这是在 Playwright 层面测量的端到端时间，比浏览器内部的 Performance API 更接近真实用户体验

### 2. FCP (First Contentful Paint)
- **定义**: 首次绘制任何文本、图像等内容的时刻
- **重要性**: 用户感知页面加载速度的关键指标
- **期望值**: < 1800ms

### 3. LCP (Largest Contentful Paint)
- **定义**: 最大内容元素完成渲染的时间
- **重要性**: Core Web Vitals 核心指标之一
- **期望值**: < 2500ms

### 4. TTI (Time To Interactive)
- **定义**: 页面完全可交互的时间
- **简化算法**: DOMContentLoaded + 1000ms
- **期望值**: < 5000ms

### 5. DOMContentLoaded
- **定义**: DOM 树构建完成，无需等待样式表、图像等
- **重要性**: 页面结构准备就绪的时间点

### 6. Load
- **定义**: 页面完全加载（包含所有资源）
- **重要性**: 页面加载完成的标志

### 7. JSHeap
- **定义**: JavaScript 堆内存使用量
- **单位**: 字节
- **用途**: 检测内存泄漏

## 💡 技术亮点

### 1. 高性能并发
- 异步 I/O 模型 (asyncio)
- 合理的多进程 + 异步混合
- Context 复用机制

### 2. 内存优化
- 流式数据处理
- 自动数据抽样（图表）
- 及时释放浏览器资源

### 3. 错误恢复
- 单个样本失败不影响全局
- 连续 3 次错误自动退出 VU
- 详细的错误日志和追踪

### 4. 易用性
- 一键安装脚本
- 美观的 CLI 界面
- 详细的文档和示例

### 5. 扩展性
- 模块化架构
- 插件式报告生成
- 预留分布式接口

## 🎓 最佳实践

### 测试配置建议

| 场景 | VU | 时长 | 间隔 | 备注 |
|------|----|-----|------|------|
| 功能验证 | 1-5 | 30-60s | 2s | 快速验证工具可用性 |
| 性能基线 | 5-10 | 2-5min | 2s | 建立性能基准线 |
| 压力测试 | 20-30 | 5-10min | 1-2s | 测试系统承载能力 |
| 监控测试 | 1-3 | 10-30min | 5-10s | 持续性能监控 |

### CI 集成建议

```bash
# 在 CI 中使用
pwperf run \
  --vusers 10 \
  --duration 120 \
  --url https://staging.example.com \
  --output=json \
  --output-file=metrics.json

# 检查退出码
if [ $? -eq 2 ]; then
  echo "Performance test failed!"
  exit 1
fi
```

### 报告解读

1. **先看成功率**: 确保 > 98%
2. **再看 P90 值**: 比平均值更能反映真实体验
3. **关注趋势图**: 识别性能波动
4. **检查告警**: 及时发现性能退化

## 🔮 未来规划

### P1 功能
- [ ] 登录态支持（Cookie/Token）
- [ ] 自定义用户行为脚本
- [ ] 多浏览器支持（Firefox/WebKit）
- [ ] 分布式调度

### P2 功能
- [ ] Web 实时控制台
- [ ] 基线对比和趋势分析
- [ ] 性能预算检查
- [ ] 集成监控平台

### P3 功能
- [ ] AI 性能诊断
- [ ] 性能优化建议
- [ ] SaaS 云服务

## 📚 相关资源

- [Web Vitals 官方文档](https://web.dev/vitals/)
- [Navigation Timing 规范](https://www.w3.org/TR/navigation-timing/)
- [Playwright 官方文档](https://playwright.dev/python/)
- [Core Web Vitals](https://web.dev/vitals/#core-web-vitals)

---

**让性能测试变得简单而强大！** 🚀
