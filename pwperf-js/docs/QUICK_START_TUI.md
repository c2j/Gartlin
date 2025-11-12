# 🚀 TUI 快速开始指南

## 5 分钟上手 TUI 实时监控

### 步骤 1: 构建项目

```bash
cd pwperf-js
npm install
npm run build
```

### 步骤 2: 运行 TUI 测试

**最简单的方式**:
```bash
node dist/cli/index.js run --url https://example.com --tui
```

**推荐配置**:
```bash
node dist/cli/index.js run \
  --url https://example.com \
  --vusers 3 \
  --duration 30 \
  --interval 2 \
  --tui
```

**使用测试脚本**:
```bash
./test-tui.sh
```

### 步骤 3: 使用 TUI

启动后，你会看到一个实时更新的终端界面：

```
┌─────────────────────────────────────────────────────────────────┐
│ Pwperf Performance Test - https://example.com                  │
│ VUs: 3 | Duration: 30s | Elapsed: 15s | Remaining: 15s         │
└─────────────────────────────────────────────────────────────────┘
┌─────────────────────────────────────────────────────────────────┐
│ 📊 Real-time Statistics (Last 10s)                             │
│ Metric          P50    P90    P95    Mean   Min    Max         │
│ Response Time   554    2282   2316   1174   539    2350        │
│ TTFB           20.5   22.3   23.1   21.2   19.8   24.0         │
│ FCP            450    520    540    480    420    560           │
│ LCP            1200   1450   1520   1280   1100   1600         │
│ TTI            2400   2800   2900   2500   2200   3000         │
└─────────────────────────────────────────────────────────────────┘
```

### 步骤 4: 使用键盘快捷键

| 按键 | 功能 |
|------|------|
| `q` | 退出测试 |
| `Ctrl+C` | 退出测试 |
| `p` | 暂停显示（测试继续） |
| `r` | 恢复显示 |
| `s` | 保存快照到 JSON 文件 |

### 步骤 5: 查看快照

按 `s` 保存快照后，会生成一个 JSON 文件：

```bash
# 文件名示例
pwperf-snapshot-2025-11-12T14-30-45.json

# 查看内容
cat pwperf-snapshot-*.json | jq .
```

## 🎯 常见场景

### 场景 1: 快速性能检查
```bash
# 1 个用户，30 秒测试
node dist/cli/index.js run --url https://myapp.com --duration 30 --tui
```

### 场景 2: 负载测试
```bash
# 10 个用户，5 分钟测试
node dist/cli/index.js run \
  --url https://myapp.com \
  --vusers 10 \
  --duration 300 \
  --tui
```

### 场景 3: 移动端测试
```bash
# 模拟移动设备
node dist/cli/index.js run \
  --url https://myapp.com \
  --viewport 375x667 \
  --user-agent "Mozilla/5.0 (iPhone; CPU iPhone OS 14_0 like Mac OS X)" \
  --tui
```

### 场景 4: Firefox 测试
```bash
# 使用 Firefox 浏览器
node dist/cli/index.js run \
  --url https://myapp.com \
  --browser firefox \
  --tui
```

## 📊 理解 TUI 界面

### 1. Header 面板
显示测试的基本信息：
- **URL**: 测试目标
- **VUs**: 虚拟用户数
- **Duration**: 总测试时长
- **Elapsed**: 已运行时间
- **Remaining**: 剩余时间
- **Progress**: 进度百分比

### 2. Statistics 表格
显示最近 10 秒的统计数据：
- **Response Time**: 总响应时间
- **TTFB**: 首字节时间（服务器响应时间）
- **FCP**: 首次内容绘制
- **LCP**: 最大内容绘制
- **TTI**: 可交互时间

每个指标显示：
- **P50**: 中位数（50% 的请求低于此值）
- **P90**: 90% 的请求低于此值
- **P95**: 95% 的请求低于此值
- **Mean**: 平均值
- **Min**: 最小值
- **Max**: 最大值

### 3. Response Time Distribution
直方图显示响应时间的分布情况，帮助识别性能模式。

### 4. Time Series Chart
折线图显示最近 60 秒的请求速率（每秒请求数）。

### 5. Recent Requests
显示最近 5 个请求的详细信息，包括：
- 时间戳
- Worker ID
- HTTP 状态码
- 各项性能指标

### 6. Footer
显示可用的键盘快捷键。

## 💡 最佳实践

1. **使用合适的终端**: 推荐使用 iTerm2 (macOS)、Windows Terminal 或 Hyper
2. **调整终端大小**: 至少 80x24 字符，越大越好
3. **监控关键指标**: 重点关注 P95 和 P99，而不是平均值
4. **保存重要快照**: 发现问题时按 `s` 保存数据
5. **暂停查看细节**: 按 `p` 暂停显示，仔细查看数据

## 🐛 故障排除

### 问题: TUI 不显示
**解决方案**:
1. 确保在交互式终端中运行（不是管道或重定向）
2. 检查终端支持 Unicode: `echo $LANG`
3. 尝试不同的终端模拟器

### 问题: 图表显示异常
**解决方案**:
1. 增大终端窗口
2. 使用支持 Unicode 的字体
3. 检查终端颜色支持

### 问题: 数据不更新
**解决方案**:
1. 检查是否按了 `p`（暂停）
2. 按 `r` 恢复更新
3. 检查测试是否已完成

## 📚 更多资源

- **详细文档**: [TUI_GUIDE.md](./TUI_GUIDE.md)
- **设计文档**: [../docs/design_v2/03_TUI与Web_Console设计.md](../docs/design_v2/03_TUI与Web_Console设计.md)
- **示例代码**: [examples/tui-test.js](./examples/tui-test.js)
- **主文档**: [README.md](./README.md)

## 🎉 开始测试！

现在你已经准备好使用 TUI 进行性能测试了！

```bash
# 开始你的第一个 TUI 测试
node dist/cli/index.js run --url https://example.com --tui
```

**祝测试愉快！** 🚀

