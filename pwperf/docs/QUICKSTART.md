# 🚀 Pwperf 快速开始指南

本文档将帮助您在 5 分钟内完成 Pwperf 的安装和第一次测试。

## 第一步：安装

### 选项 1：自动安装（推荐）

```bash
./install.sh
```

### 选项 2：手动安装

```bash
# 1. 创建虚拟环境
python3 -m venv venv
source venv/bin/activate  # Linux/macOS
# 或 venv\Scripts\activate  # Windows

# 2. 安装依赖
pip install -r requirements.txt

# 3. 安装浏览器
playwright install chromium

# 4. 构建项目
pip install -e .
```

## 第二步：验证安装

```bash
# 方法 1：使用 CLI
pwperf run -u 5 -d 30 --url https://example.com

# 方法 2：使用 Python 脚本
python examples/quick_test.py
```

如果看到测试结果输出，说明安装成功！✅

## 第三步：运行实际测试

```bash
# 测试您的网站
pwperf run -u 10 -d 60 --url https://your-website.com
```

这将会：
- 启动 10 个并发虚拟用户
- 每个用户测试 60 秒
- 每 2 秒采样一次性能指标
- 生成 `report.html` 报告文件

## 第四步：查看报告

测试完成后，会生成以下文件：
- `report.html` - HTML 格式的可视化报告
- `metrics.json` - JSON 格式的结构化数据（如果使用 `--output=json`）

在浏览器中打开 `report.html` 即可查看详细的性能分析报告。

## 📊 常见测试场景

### 场景 1：快速性能检查

```bash
# 5 个用户，持续 1 分钟
pwperf run -u 5 -d 60 --url https://example.com
```

### 场景 2：压力测试

```bash
# 20 个用户，持续 5 分钟
pwperf run -u 20 -d 300 --url https://example.com
```

### 场景 3：详细分析

```bash
# 启用详细日志
pwperf run -u 10 -d 120 --url https://example.com --verbose
```

### 场景 4：CI 集成

```bash
# 生成 JSON 格式报告
pwperf run -u 10 -d 60 --url https://example.com --output=json -o metrics.json
# 退出码：0=成功，2=阈值告警，1=系统错误
```

## ⚙️ 性能调优

### 推荐配置

| 测试规模 | VU 数量 | 时长 | 机器配置 |
|----------|---------|------|----------|
| 快速测试 | 5 | 30-60 秒 | 4C8G |
| 标准测试 | 10-20 | 2-5 分钟 | 8C16G |
| 压力测试 | 30-50 | 5-10 分钟 | 16C32G |

### 采样间隔

- **快速测试**: 2 秒（默认）
- **详细分析**: 1 秒
- **低频监控**: 5-10 秒

## 🆘 常见问题

### Q: 提示 "浏览器未安装" 错误

A: 运行 `playwright install chromium` 安装浏览器

### Q: 测试过程中出现大量错误

A: 检查：
1. URL 是否可访问
2. 网络连接是否稳定
3. 页面是否有 JavaScript 错误

### Q: 内存使用过高

A: 减少 VU 数量或增加采样间隔

### Q: 测试时间过长

A: 缩短 `--duration` 或减少 `--vusers`

## 📚 进一步学习

- 阅读 [README.md](README.md) 了解完整功能
- 查看 [examples/](examples/) 目录中的示例脚本
- 访问项目主页: https://github.com/gartlin/pwperf

## 🤝 获取帮助

- 问题反馈: https://github.com/gartlin/pwperf/issues
- 邮箱联系: team@gartlin.dev

---

**祝您使用愉快！** 🎉
