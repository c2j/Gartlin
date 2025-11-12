# Pwperf V1.0 设计文档索引

## 📋 文档概述

本目录包含 Pwperf V1.0 版本的完整设计文档，用于指导下一阶段的迭代开发。

**版本**: V1.0  
**日期**: 2025-11-12  
**状态**: 已完成  

---

## 📚 文档列表

### 1. [系统概述](./01_系统概述.md)
**内容**:
- 项目简介和核心定位
- 与其他工具的对比
- 适用场景和限制
- 系统架构图
- 核心模块说明
- 核心功能概览
- 技术栈
- 部署方式
- 性能和限制
- 下一阶段规划

**适合读者**: 所有人，特别是新加入的开发者

---

### 2. [核心模块详解](./02_核心模块详解.md)
**内容**:
- CLI 命令行模块 (cli.py)
  - 参数解析和验证
  - TTY 环境检测
  - 退出码定义
- 测试执行引擎 (runner.py)
  - PerformanceRunner 设计
  - VUWorker 架构
  - 结果收集机制
  - 超时检测和错误处理
- 性能指标采集器 (collector.py)
  - Performance API 调用
  - 指标数据源
- 统计计算器 (stats.py)
  - 统计值计算
  - 阈值检查
- 报告生成器 (reporter.py)
  - HTML/JSON 报告生成
  - Plotly 图表
- 数据模型 (tui/models.py)
  - RequestResult
  - TestConfig

**适合读者**: 核心开发者，需要深入了解模块实现的人

---

### 3. [性能指标体系](./03_性能指标体系.md)
**内容**:
- 9 个核心性能指标详解
  - response_time (端到端响应时间)
  - finish_time (资源加载完成时间) ⭐ 新增
  - server_response_time (TTFB)
  - network_time (网络请求时间)
  - domContentLoaded (DOM 解析完成)
  - load (Load 事件)
  - fcp (首次内容绘制)
  - lcp (最大内容绘制)
  - tti (可交互时间)
- 指标时间线图
- 统计值说明 (P50/P90/P95/P99)
- 与 Chrome DevTools 的对应关系
- 性能优化建议和诊断流程

**适合读者**: 所有人，特别是需要理解性能指标的人

---

## 🎯 V1.0 核心成果

### 1. 完整的性能测试工具
- ✅ 基于 Playwright 的真实浏览器测试
- ✅ 支持 1-50 个 VU 并发
- ✅ 采集 9 个核心性能指标
- ✅ 生成 HTML/JSON 报告

### 2. 实时监控界面
- ✅ TUI 终端实时显示（16 FPS）
- ✅ 实时进度、统计、直方图、时间序列图
- ✅ 自动时间尺度调整
- ✅ 优雅退出和错误处理

### 3. 完善的指标体系
- ✅ 9 个核心指标，覆盖完整时间线
- ✅ 新增 `finish_time` 指标，对应 Chrome DevTools Finish
- ✅ 完整的统计值计算 (P50/P90/P95/P99)
- ✅ 阈值检查和告警

### 4. 高质量代码
- ✅ 完整的单元测试覆盖
- ✅ 详细的日志记录
- ✅ 完善的错误处理
- ✅ 清晰的代码结构

---

## 📊 关键技术决策

### 1. 为什么选择 Playwright？
- ✅ 真实浏览器环境，采集真实的 Performance API 数据
- ✅ 支持多浏览器（Chromium/Firefox/WebKit）
- ✅ 强大的自动化能力
- ✅ 活跃的社区和持续更新

### 2. 为什么使用 Rich 库？
- ✅ 现代化的终端 UI 组件
- ✅ 16 FPS 实时刷新
- ✅ 丰富的样式和布局
- ✅ 良好的跨平台兼容性

### 3. 为什么新增 finish_time 指标？
- ✅ 对应 Chrome DevTools Network 面板的 Finish 时间
- ✅ 不包括 networkidle 等待，更准确反映资源加载时间
- ✅ 方便与 Chrome DevTools 对比验证
- ✅ 更适合诊断资源加载性能

### 4. 为什么使用 queue.Queue 而不是 asyncio.Queue？
- ✅ TUI Renderer 运行在独立线程，需要线程安全的队列
- ✅ VUWorker 在异步上下文中，可以使用 queue.Queue.put()
- ✅ 避免了跨线程的异步队列问题

---

## 🔍 已解决的关键问题

### 1. TUI 指标不更新问题
**问题**: TUI 界面显示但指标不更新

**根因**:
- 使用了 asyncio.Queue 而不是 queue.Queue
- JavaScript Date.now() 与 Python time.time() 时间不同步
- 时间窗口过滤导致数据被过滤掉

**解决方案**:
- 改用 queue.Queue
- 使用最大时间戳作为参考
- 调整默认时间窗口为 10 秒

### 2. response_time 与 Chrome DevTools 不一致问题
**问题**: pwperf 的 response_time 比 Chrome DevTools Finish 时间多约 500ms

**根因**:
- Playwright 的 networkidle 策略等待至少 500ms
- response_time 包括了这个等待时间

**解决方案**:
- 新增 finish_time 指标，对应 Chrome DevTools Finish
- 保留 response_time 作为端到端时间
- 在文档中明确说明两者的区别

### 3. 时间序列图不清晰问题
**问题**: 用户看到"几个小方块"，不知道含义

**解决方案**:
- 添加说明信息：`Max: 6 req/s | 32 data points`
- 使用 Unicode 字符显示条形图
- 添加时间窗口信息

---

## 📈 性能数据

### 测试环境
- **URL**: http://localhost:8002/A2/1/1
- **VU 数量**: 1-2
- **测试时长**: 30-60 秒
- **页面特征**: 46 个请求，20.4 kB 传输

### 实测数据

| 指标 | 最小值 | 最大值 | 平均值 | P90 |
|------|--------|--------|--------|-----|
| **response_time** | 545 ms | 548 ms | 546 ms | - |
| **finish_time** | 27 ms | 30 ms | 29 ms | - |
| **server_response_time** | 20 ms | 22 ms | 21 ms | - |
| **network_time** | 21 ms | 24 ms | 23 ms | - |
| **domContentLoaded** | 35 ms | 38 ms | 37 ms | - |
| **load** | 35 ms | 38 ms | 37 ms | - |

**关键发现**:
- ✅ response_time - finish_time ≈ 517ms (networkidle 等待)
- ✅ finish_time 与 Chrome DevTools Finish 一致
- ✅ server_response_time 很快（20-22ms），说明服务端性能良好

---

## 🚀 下一阶段规划 (V2.0)

### P1 功能（高优先级）

1. **登录态测试**
   - 支持 Cookie/Token 注入
   - 支持登录流程自动化
   - 支持会话保持

2. **自定义测试脚本**
   - 支持点击、滚动等用户行为
   - 支持多步骤测试场景
   - 支持自定义 JavaScript 执行

3. **多浏览器支持**
   - 支持 Firefox
   - 支持 WebKit (Safari)
   - 支持移动端模拟

4. **Web Console 增强**
   - 实时 WebSocket 推送
   - 测试历史记录
   - 测试对比功能
   - 测试管理（启动/停止/删除）

### P2 功能（中优先级）

1. **基准对比和趋势分析**
   - 支持多次测试对比
   - 支持趋势图表
   - 支持性能回归检测

2. **性能预算**
   - 支持自定义阈值
   - 支持预算告警
   - 支持 CI 集成

3. **更多报告格式**
   - PDF 报告
   - Markdown 报告
   - 邮件报告

### P3 功能（低优先级）

1. **分布式调度**
   - 支持多节点部署
   - 支持负载均衡
   - 支持结果聚合

2. **Core Web Vitals 官方预算**
   - 支持 Google 官方阈值
   - 支持 Lighthouse 集成

---

## 📝 文档维护

### 更新记录

| 日期 | 版本 | 更新内容 | 作者 |
|------|------|----------|------|
| 2025-11-12 | V1.0 | 初始版本，包含系统概述、核心模块、性能指标 | Gartlin Team |

### 贡献指南

如需更新文档，请遵循以下规范：

1. **文档格式**: 使用 Markdown 格式
2. **命名规范**: `XX_文档名称.md`
3. **版本控制**: 在文档头部标注版本和日期
4. **索引更新**: 更新本 README.md 的文档列表

---

## 📧 联系方式

- **项目主页**: https://github.com/gartlin/pwperf
- **问题反馈**: https://github.com/gartlin/pwperf/issues
- **邮箱**: team@gartlin.dev

---

**让性能测试变得简单！** 🎉

