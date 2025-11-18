# pwperf TUI 详细对比分析

## 📋 概述

详细对比 pwperf-js (TypeScript) 和 pwperf (Python) 的 TUI 实现，找出所有细节差异。

**分析日期**: 2025-11-12  
**目标**: 让 Python 版本在布局、组件、数据展示、交互等方面完全向 JS 版本看齐

---

## 🎨 布局对比

### pwperf-js (TypeScript) - 6 面板布局

```
Grid: 12 rows × 12 cols
┌─────────────────────────────────────────────────────────┐
│ 1. Header (Row 0, 1 row, 12 cols)                       │
│    - 测试信息: URL, VUsers, Duration, Elapsed, Remaining│
│    - 进度百分比                                          │
├─────────────────────────────────────────────────────────┤
│ 2. Real-time Statistics (Row 1-3, 3 rows, 12 cols)     │
│    - 表格: Metric | P50 | P90 | P95 | Mean | Min | Max │
│    - 5 个指标: Response Time, TTFB, FCP, LCP, TTI       │
├──────────────────────┬──────────────────────────────────┤
│ 3. Histogram         │ 4. Time Series                   │
│    (Row 4-7, 4 rows, │    (Row 4-7, 4 rows,             │
│     6 cols)          │     6 cols)                      │
│    - 8 个动态桶      │    - Last 60s                    │
│    - 自动计算范围    │    - req/s                       │
├──────────────────────┴──────────────────────────────────┤
│ 5. Total Requests Statistics (Row 8-10, 3 rows, 12 cols)│
│    - 表格: Metric | Total | Success | Failed | Min |   │
│             Max | Avg                                   │
│    - 6 个指标: Total Requests, Response Time, TTFB,     │
│                FCP, LCP, Finish Time                    │
├─────────────────────────────────────────────────────────┤
│ 6. Footer (Row 11, 1 row, 12 cols)                      │
│    - 快捷键: q(quit), p(pause), r(resume), s(snapshot)  │
└─────────────────────────────────────────────────────────┘
```

### pwperf (Python) - 当前布局

```
Rich Layout
┌─────────────────────────────────────────────────────────┐
│ 1. Header (size=3)                                       │
│    - 进度信息: Progress/Duration/Elapsed                 │
│    - Success/Errors 统计                                 │
├─────────────────────────────────────────────────────────┤
│ 2. Real-time Statistics (size=10)                       │
│    - 表格: Metric | Value                                │
│    - 指标: Window, Requests, Success, Errors, Fastest,  │
│            Slowest, Average, Median, P90, P95, P99,     │
│            RPS, Data, FCP, LCP, TTI                     │
├──────────────────────┬──────────────────────────────────┤
│ 3. Histogram         │ 4. Timeseries                    │
│    (size=12, ratio=1)│    (size=12, ratio=1)            │
│    - 6 个固定桶      │    - 32 个桶                     │
│    - 固定范围        │    - 简单条形图                  │
├──────────────────────┴──────────────────────────────────┤
│ 5. Total Requests Statistics (size=10)                  │
│    - 表格: Metric | Min | Max | Avg                     │
│    - 7 个指标: Response Time, Server Response,          │
│                DOM Content Loaded, Load, FCP, LCP, TTI  │
├─────────────────────────────────────────────────────────┤
│ 6. Footer (size=3)                                       │
│    - 快捷键: q/Ctrl+C, +/-, a                           │
└─────────────────────────────────────────────────────────┘
```

---

## 📊 组件详细对比

### 1. Header 面板

| 特性 | pwperf-js | pwperf (Python) | 差异 |
|------|-----------|-----------------|------|
| **显示内容** | URL, VUsers, Duration, Elapsed, Remaining, Progress% | Progress/Duration/Elapsed, Success, Errors | ❌ 缺少 URL, VUsers, Remaining |
| **格式** | 单行，紧凑 | 单行，紧凑 | ✅ 相似 |
| **样式** | 蓝色背景，白色文字，粗体 | Cyan 边框，Cyan 文字 | ⚠️ 不同 |
| **标题** | "Pwperf Performance Test - {URL}" | "📊 Pwperf Performance Test" | ❌ 缺少 URL |

**需要改进**:
1. ✅ 添加 URL 显示
2. ✅ 添加 VUsers 显示
3. ✅ 添加 Remaining 时间
4. ✅ 添加 Progress 百分比
5. ⚠️ 考虑改为蓝色背景（Rich 不支持背景色，保持边框）

---

### 2. Real-time Statistics 表格

| 特性 | pwperf-js | pwperf (Python) | 差异 |
|------|-----------|-----------------|------|
| **列** | Metric, P50, P90, P95, Mean, Min, Max | Metric, Value | ❌ 缺少 P50/P90/P95/Mean/Min/Max 列 |
| **行** | 5 个指标（Response Time, TTFB, FCP, LCP, TTI） | 15+ 个指标（混合显示） | ❌ 太多指标，不够聚焦 |
| **数据格式** | 毫秒，2 位小数 | 秒，3 位小数 | ⚠️ 不同 |
| **时间窗口** | Last 10s | Last 10s (可调) | ✅ 相似 |
| **标题** | "📊 Real-time Statistics (Last 10s)" | "📈 Real-time Statistics (Last 10s)" | ✅ 相似 |

**需要改进**:
1. ✅ 改为 7 列表格：Metric | P50 | P90 | P95 | Mean | Min | Max
2. ✅ 只显示 5 个核心指标：Response Time, TTFB, FCP, LCP, TTI
3. ✅ 数据格式改为毫秒，2 位小数
4. ✅ 移除 Window, Requests, Success, Errors, RPS, Data 等（移到其他面板）

---

### 3. Response Time Histogram

| 特性 | pwperf-js | pwperf (Python) | 差异 |
|------|-----------|-----------------|------|
| **桶数量** | 8 个 | 6 个 | ❌ 桶太少 |
| **桶范围** | 动态计算（基于 min/max） | 固定范围（<50, 50-100, 100-200, 200-500, 500-1000, >1000） | ❌ 不够灵活 |
| **标签格式** | "120-150ms" | "<50ms", "50-100ms" | ⚠️ 不同 |
| **显示内容** | 标题, 桶, 数量 | 表格: Range, Bar, Count, % | ✅ Python 更详细 |
| **坐标轴说明** | ✅ 有 | ✅ 有 | ✅ 相同 |

**需要改进**:
1. ✅ 改为 8 个桶
2. ✅ 动态计算桶范围（基于实际数据的 min/max）
3. ✅ 标签格式改为 "120-150ms"

---

### 4. Time Series 图表

| 特性 | pwperf-js | pwperf (Python) | 差异 |
|------|-----------|-----------------|------|
| **类型** | Line chart (折线图) | Bar chart (条形图) | ⚠️ 不同 |
| **时间窗口** | Last 60s | 可调（默认 10s） | ❌ 窗口太短 |
| **数据点** | 60 个（每秒 1 个） | 32 个 | ⚠️ 不同 |
| **Y 轴** | req/s | req/s | ✅ 相同 |
| **标题** | "📉 Requests per Second (Last 60s)" | "Requests / past 10s" | ❌ 不够清晰 |
| **图例** | ✅ 有 | ❌ 无 | ❌ 缺少 |

**需要改进**:
1. ✅ 改为 Last 60s
2. ✅ 改为 60 个数据点（每秒 1 个）
3. ✅ 标题改为 "📉 Requests per Second (Last 60s)"
4. ⚠️ Rich 不支持折线图，保持条形图但改进样式

---

### 5. Total Requests Statistics 表格

| 特性 | pwperf-js | pwperf (Python) | 差异 |
|------|-----------|-----------------|------|
| **列** | Metric, Total, Success, Failed, Min, Max, Avg | Metric, Min, Max, Avg | ❌ 缺少 Total/Success/Failed 列 |
| **行** | 6 个指标（Total Requests, Response Time, TTFB, FCP, LCP, Finish Time） | 7 个指标（Response Time, Server Response, DOM Content Loaded, Load, FCP, LCP, TTI） | ⚠️ 不同 |
| **第一行** | Total Requests (总数/成功/失败) | 无 | ❌ 缺少总体统计 |
| **数据格式** | 毫秒，1 位小数 | 毫秒，0 位小数 | ⚠️ 不同 |
| **标题** | "📊 Total Requests Statistics" | "📊 Total Requests Statistics (Min/Max/Avg for all metrics)" | ⚠️ 标题太长 |

**需要改进**:
1. ✅ 改为 7 列表格：Metric | Total | Success | Failed | Min | Max | Avg
2. ✅ 第一行显示 Total Requests（总数/成功/失败）
3. ✅ 数据格式改为 1 位小数
4. ✅ 标题改为 "📊 Total Requests Statistics"
5. ✅ 调整指标顺序，与 JS 版本一致

---

### 6. Footer 面板

| 特性 | pwperf-js | pwperf (Python) | 差异 |
|------|-----------|-----------------|------|
| **快捷键** | q(quit), p(pause), r(resume), s(snapshot) | q/Ctrl+C(quit), +/-(zoom), a(toggle) | ❌ 不同 |
| **格式** | "💡 Press 'q' to quit \| 'p' to pause \| ..." | "q/Ctrl+C: Quit  \|  +/-: Zoom timescale  \|  ..." | ⚠️ 不同 |
| **样式** | 蓝色背景，白色文字 | Dim 边框 | ⚠️ 不同 |
| **功能** | pause/resume/snapshot | zoom/toggle | ❌ 功能不同 |

**需要改进**:
1. ✅ 改为 "💡 Press 'q' to quit | 'p' to pause | 'r' to resume | 's' to save snapshot"
2. ✅ 移除 +/- 和 a 快捷键（或移到其他地方）
3. ⚠️ Rich 不支持背景色，保持边框样式

---

## 🔧 功能对比

### 键盘交互

| 功能 | pwperf-js | pwperf (Python) | 差异 |
|------|-----------|-----------------|------|
| **退出** | q, Ctrl+C | ❌ 无（依赖外部） | ❌ 缺少 |
| **暂停** | p | ❌ 无 | ❌ 缺少 |
| **恢复** | r | ❌ 无 | ❌ 缺少 |
| **保存快照** | s | ❌ 无 | ❌ 缺少 |
| **缩放时间尺度** | ❌ 无 | +/- | ⚠️ 不同 |
| **切换自动/手动** | ❌ 无 | a | ⚠️ 不同 |

**需要改进**:
1. ✅ 添加 p(pause) 功能
2. ✅ 添加 r(resume) 功能
3. ✅ 添加 s(save snapshot) 功能
4. ⚠️ 保留 +/- 和 a 功能（Python 特有）

---

### 数据更新

| 特性 | pwperf-js | pwperf (Python) | 差异 |
|------|-----------|-----------------|------|
| **更新频率** | 16 FPS (60ms) | 16 FPS | ✅ 相同 |
| **数据源** | Event-driven (runner.on) | Queue-based | ⚠️ 不同 |
| **暂停功能** | ✅ 支持 | ❌ 不支持 | ❌ 缺少 |

---

## 📈 数据格式对比

### 时间单位

| 指标 | pwperf-js | pwperf (Python) | 差异 |
|------|-----------|-----------------|------|
| **Response Time** | 毫秒 (ms) | 秒 (s) | ❌ 不同 |
| **TTFB** | 毫秒 (ms) | 秒 (s) | ❌ 不同 |
| **FCP/LCP/TTI** | 毫秒 (ms) | 秒 (s) | ❌ 不同 |
| **小数位数** | 1-2 位 | 0-3 位 | ⚠️ 不同 |

**需要改进**:
1. ✅ 统一使用毫秒 (ms)
2. ✅ Real-time Statistics: 2 位小数
3. ✅ Total Statistics: 1 位小数

---

## 🎯 优化优先级

### P0 (必须) - 核心功能对齐

1. ✅ **Header**: 添加 URL, VUsers, Remaining, Progress%
2. ✅ **Real-time Statistics**: 改为 7 列表格（P50/P90/P95/Mean/Min/Max）
3. ✅ **Total Statistics**: 改为 7 列表格（Total/Success/Failed/Min/Max/Avg）
4. ✅ **数据格式**: 统一使用毫秒 (ms)
5. ✅ **Histogram**: 改为 8 个动态桶

### P1 (重要) - 用户体验提升

6. ✅ **Time Series**: 改为 Last 60s，60 个数据点
7. ✅ **Footer**: 改为 JS 版本的快捷键说明
8. ✅ **键盘交互**: 添加 p/r/s 功能

### P2 (可选) - 细节优化

9. ⚠️ **样式**: 尽可能接近 JS 版本（Rich 限制）
10. ⚠️ **图表类型**: 考虑使用更高级的图表库

---

## 📝 实施计划

### Phase 1: Header 优化 (15 分钟)
- 添加 URL, VUsers, Remaining, Progress%
- 调整格式和样式

### Phase 2: Real-time Statistics 优化 (30 分钟)
- 改为 7 列表格
- 只显示 5 个核心指标
- 数据格式改为毫秒，2 位小数

### Phase 3: Histogram 优化 (20 分钟)
- 改为 8 个动态桶
- 动态计算范围

### Phase 4: Time Series 优化 (20 分钟)
- 改为 Last 60s
- 60 个数据点

### Phase 5: Total Statistics 优化 (30 分钟)
- 改为 7 列表格
- 添加 Total/Success/Failed 列
- 第一行显示总体统计

### Phase 6: Footer 和键盘交互 (30 分钟)
- 更新 Footer 文本
- 添加 p/r/s 功能

### Phase 7: 测试和文档 (15 分钟)
- 测试所有功能
- 更新文档

**总计**: ~2.5 小时

---

**维护者**: Chen Jianjun (c2j)  
**项目**: Gartlin/pwperf  
**版本**: V1.0  
**分析日期**: 2025-11-12

