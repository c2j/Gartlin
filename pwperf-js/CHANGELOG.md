# Changelog

All notable changes to pwperf-js will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased]

### Added

#### 资源明细数据收集功能 (2025-11-12)

- **核心功能**:
  - ✅ 收集页面加载过程中所有资源的详细时间信息
  - ✅ 支持 CSS、JavaScript、图片、XHR、Fetch 等所有资源类型
  - ✅ 详细的时间分解：DNS、TCP、SSL、等待、下载时间
  - ✅ 完整的大小信息：传输大小、编码大小、解码大小
  - ✅ 缓存检测和压缩率计算

- **CLI 选项**:
  - `--export-resources`: 启用资源明细收集
  - `--resource-sampling-rate <number>`: 设置采样率（默认 1）
  - `--resource-types <types>`: 过滤资源类型（逗号分隔）

- **导出格式**:
  - JSON 格式：完整的结构化数据
  - CSV 格式：页面级指标 + 资源级明细（两个文件）

- **新增文件**:
  - `src/reporters/resource-exporter.ts`: 资源数据导出器
  - `src/types/metrics.ts`: 新增 `DetailedResourceTiming` 和 `ResourceSummary` 类型
  - `docs/RESOURCE_DETAILS_FEASIBILITY.md`: 可行性分析文档
  - `docs/RESOURCE_DETAILS_EXAMPLE.md`: 数据示例文档
  - `docs/RESOURCE_DETAILS_USAGE.md`: 使用指南

- **修改文件**:
  - `src/core/collector.ts`: 新增 `collectDetailedResourceTiming()` 方法
  - `src/core/worker.ts`: 集成资源收集逻辑
  - `src/types/config.ts`: 新增配置选项
  - `src/types/result.ts`: 扩展结果类型
  - `src/cli/index.ts`: 新增 CLI 选项
  - `src/cli/commands/run.ts`: 集成导出逻辑

- **使用示例**:
  ```bash
  # 基本用法
  pwperf run --url https://example.com --export-resources
  
  # 使用采样率
  pwperf run --url https://example.com \
    --export-resources \
    --resource-sampling-rate 5
  
  # 过滤资源类型
  pwperf run --url https://example.com \
    --export-resources \
    --resource-types "script,css"
  ```

#### TUI 界面优化 (2025-11-12)

- **Response Time Distribution**:
  - ✅ 添加坐标轴说明：`(X: Time Range, Y: Request Count)`
  - ✅ 用户可以清楚了解图表含义

- **Total Requests Statistics**:
  - ✅ 替换原有的 "Recent Requests (Last 5)"
  - ✅ 显示总体统计信息（Min/Max/Avg）
  - ✅ 包含 7 个关键指标：Response Time、Server Response、DOM Content Loaded、Load、FCP、LCP、TTI
  - ✅ 避免与 "Real-time Statistics (Last 10s)" 功能重复

- **修改文件**:
  - `src/tui/renderer.ts`: 更新图表标签和统计表格
  - `docs/TUI_GUIDE.md`: 更新文档
  - `docs/CHANGELOG_TUI.md`: 记录变更

#### TUI 界面实现 (2025-11-11)

- **完整的 TUI 界面**:
  - ✅ 6 个面板布局：Header、Statistics、Histogram、Time Series、Recent Requests、Footer
  - ✅ 实时数据更新和图表渲染
  - ✅ 键盘快捷键：q/Ctrl+C 退出、p 暂停、r 恢复、s 保存快照
  - ✅ 退出后显示完整的测试摘要

- **Bug 修复**:
  - ✅ 修复 Logger 输出破坏 TUI 显示的问题
  - ✅ 修复 TUI 退出后缺少 Summary 的问题

- **新增文件**:
  - `src/tui/renderer.ts`: TUI 渲染器
  - `docs/TUI_GUIDE.md`: TUI 使用指南
  - `docs/CHANGELOG_TUI.md`: TUI 变更日志

---

## [2.0.0] - 2025-11-10

### Added

- **核心引擎**:
  - ✅ 基于 Playwright 的性能测试引擎
  - ✅ 多虚拟用户并发测试
  - ✅ 实时指标收集
  - ✅ 统计分析（均值、中位数、P95、P99）

- **CLI 工具**:
  - ✅ `pwperf run` 命令
  - ✅ 丰富的命令行选项
  - ✅ 彩色输出和进度显示

- **性能指标**:
  - ✅ Response Time（响应时间）
  - ✅ Server Response Time（TTFB）
  - ✅ DOM Content Loaded
  - ✅ Load Time
  - ✅ First Contentful Paint (FCP)
  - ✅ Largest Contentful Paint (LCP)
  - ✅ Time to Interactive (TTI)
  - ✅ Cumulative Layout Shift (CLS)

- **浏览器支持**:
  - ✅ Chromium
  - ✅ Firefox
  - ✅ WebKit

---

## 版本说明

### V2.0 vs V1.0

**pwperf-js (V2.0)** 是 **pwperf (V1.0)** 的 TypeScript 重写版本：

- **V1.0 (Python)**: 成熟稳定，功能完整，包含 Web Console
- **V2.0 (TypeScript)**: 
  - ✅ 核心引擎完成
  - ✅ TUI 界面完成
  - ✅ 资源明细收集完成
  - ⏳ Web Console 待实现

---

**维护者**: Chen Jianjun (c2j)  
**项目**: Gartlin/pwperf-js  
**许可证**: MIT

