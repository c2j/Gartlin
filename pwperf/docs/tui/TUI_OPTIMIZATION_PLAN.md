# pwperf Python TUI 优化计划

## 📋 概述

参考 pwperf-js (TypeScript 版本) 的 TUI 优化，对 pwperf (Python 版本) 的 TUI 进行改进。

**优化日期**: 2025-11-12  
**参考版本**: pwperf-js V2.0 TUI 优化

---

## 🔍 当前状态分析

### pwperf (Python) TUI 现状

**布局结构** (5 个区域):
```
┌─────────────────────────────────────────────────────────┐
│ 1. Progress Bar (进度条)                                │
├──────────────────────┬──────────────────────────────────┤
│ 2. Stats Panel       │ 3. Status Panel                  │
│    (统计面板)        │    (状态码/错误分布)             │
├──────────────────────┼──────────────────────────────────┤
│ 4. Timeseries        │ 5. Histogram                     │
│    (时间序列)        │    (响应时间直方图)              │
└──────────────────────┴──────────────────────────────────┘
```

**主要面板**:
1. **Progress Bar**: 进度条（固定次数/持续时长/无限模式）
2. **Stats Panel**: 时间窗口统计（Requests, Success, Errors, Response Time, RPS, FCP, LCP, TTI）
3. **Status Panel**: 状态码分布 + 错误分布
4. **Timeseries**: 时间序列条形图（32 个桶）
5. **Histogram**: 响应时间直方图（6 个桶）

**技术栈**:
- Rich (>=13.0.0) - TUI 框架
- Threading - 独立渲染线程
- queue.Queue - 线程安全的结果队列

---

### pwperf-js (TypeScript) TUI 现状

**布局结构** (6 个面板):
```
┌─────────────────────────────────────────────────────────┐
│ 1. Header (测试信息)                                     │
├─────────────────────────────────────────────────────────┤
│ 2. Real-time Statistics (Last 10s)                      │
│    (实时统计表格 - 7 个指标)                             │
├──────────────────────┬──────────────────────────────────┤
│ 3. Response Time     │ 4. Requests/sec Time Series      │
│    Distribution      │    (RPS 时间序列)                │
│    (X: Time Range,   │                                  │
│     Y: Request Count)│                                  │
├──────────────────────┴──────────────────────────────────┤
│ 5. Total Requests Statistics                            │
│    (总体统计 - Min/Max/Avg for all metrics)             │
├─────────────────────────────────────────────────────────┤
│ 6. Footer (键盘快捷键)                                   │
└─────────────────────────────────────────────────────────┘
```

**关键优化**:
1. ✅ **坐标轴说明**: Response Time Distribution 添加了 `(X: Time Range, Y: Request Count)`
2. ✅ **Total Statistics**: 替换 "Recent Requests"，显示总体统计（Min/Max/Avg）
3. ✅ **清晰的布局**: 6 个面板，层次分明
4. ✅ **Footer**: 显示键盘快捷键

---

## 🎯 优化目标

### 优化 1: 添加坐标轴说明到 Response Time Histogram

**问题**: 用户不清楚直方图的 X 轴和 Y 轴代表什么

**解决方案**: 在标题中添加坐标轴说明

**修改文件**: `pwperf/pwperf/tui/renderer.py`

**修改位置**: `_build_histogram_panel()` 方法

**修改前**:
```python
return Panel(table, title="Response Time Histogram", border_style="blue")
```

**修改后**:
```python
return Panel(
    table, 
    title="Response Time Histogram (X: Time Range, Y: Request Count)", 
    border_style="blue"
)
```

---

### 优化 2: 添加 Total Statistics 面板

**问题**: 
- 当前只显示时间窗口统计（最近 10s）
- 缺少总体统计信息（整个测试期间的 Min/Max/Avg）

**解决方案**: 添加一个新的面板显示总体统计

**修改文件**: 
- `pwperf/pwperf/tui/renderer.py`
- `pwperf/pwperf/tui/aggregator.py`

**新增方法**:
1. `TUIAggregator.get_total_stats()` - 计算总体统计
2. `TUIRenderer._build_total_stats_panel()` - 构建总体统计面板

**新面板内容**:
```
┌─ Total Requests Statistics ─────────────────────────────┐
│ Metric              Min      Max      Avg               │
│ Response Time       120ms    850ms    320ms             │
│ Server Response     45ms     230ms    95ms              │
│ DOM Content Loaded  180ms    920ms    410ms             │
│ Load                250ms    1200ms   580ms             │
│ FCP                 200ms    980ms    450ms             │
│ LCP                 280ms    1350ms   620ms             │
│ TTI                 350ms    1580ms   780ms             │
└─────────────────────────────────────────────────────────┘
```

---

### 优化 3: 改进布局组织

**问题**: 
- 当前布局较为简单，信息密度不够
- 缺少 Header 和 Footer

**解决方案**: 参考 pwperf-js 的 6 面板布局

**新布局**:
```
┌─────────────────────────────────────────────────────────┐
│ 1. Header (测试信息: URL, VUsers, Duration, Elapsed)    │
├─────────────────────────────────────────────────────────┤
│ 2. Real-time Statistics (Last 10s)                      │
│    (时间窗口统计表格)                                    │
├──────────────────────┬──────────────────────────────────┤
│ 3. Response Time     │ 4. Requests/sec Time Series      │
│    Histogram         │    (时间序列图)                  │
│    (X: Time Range,   │                                  │
│     Y: Request Count)│                                  │
├──────────────────────┴──────────────────────────────────┤
│ 5. Total Requests Statistics                            │
│    (总体统计 - Min/Max/Avg)                             │
├─────────────────────────────────────────────────────────┤
│ 6. Footer (q: quit, p: pause, r: resume, +/-: zoom)     │
└─────────────────────────────────────────────────────────┘
```

**修改**:
1. 将 Progress Bar 改为 Header（显示更多测试信息）
2. 将 Stats Panel 改为 Real-time Statistics（更清晰的标题）
3. 移除 Status Panel（状态码/错误分布），简化布局
4. 添加 Total Statistics Panel
5. 添加 Footer（显示键盘快捷键）

---

## 📝 实施计划

### Phase 1: 优化 1 - 添加坐标轴说明

**工作量**: 5 分钟

**步骤**:
1. 修改 `_build_histogram_panel()` 方法
2. 更新标题文本

---

### Phase 2: 优化 2 - 添加 Total Statistics

**工作量**: 30 分钟

**步骤**:
1. 在 `TUIAggregator` 中添加 `get_total_stats()` 方法
2. 在 `TUIRenderer` 中添加 `_build_total_stats_panel()` 方法
3. 更新布局以包含新面板

**数据结构**:
```python
@dataclass
class TotalStats:
    """总体统计"""
    response_time_min: float
    response_time_max: float
    response_time_avg: float
    server_response_min: float
    server_response_max: float
    server_response_avg: float
    dom_content_loaded_min: float
    dom_content_loaded_max: float
    dom_content_loaded_avg: float
    load_min: float
    load_max: float
    load_avg: float
    fcp_min: float
    fcp_max: float
    fcp_avg: float
    lcp_min: float
    lcp_max: float
    lcp_avg: float
    tti_min: float
    tti_max: float
    tti_avg: float
```

---

### Phase 3: 优化 3 - 改进布局

**工作量**: 45 分钟

**步骤**:
1. 添加 `_build_header()` 方法
2. 添加 `_build_footer()` 方法
3. 重构 `_build_layout()` 方法
4. 移除 Status Panel
5. 调整面板大小和位置

---

## 📊 对比总结

| 特性 | pwperf (Python) 当前 | pwperf-js (TypeScript) | pwperf (Python) 优化后 |
|------|---------------------|----------------------|----------------------|
| **布局面板数** | 5 个 | 6 个 | 6 个 |
| **Header** | ❌ 只有进度条 | ✅ 完整测试信息 | ✅ 完整测试信息 |
| **实时统计** | ✅ 时间窗口统计 | ✅ Last 10s 统计 | ✅ Last 10s 统计 |
| **直方图坐标轴** | ❌ 无说明 | ✅ 有说明 | ✅ 有说明 |
| **总体统计** | ❌ 无 | ✅ Min/Max/Avg | ✅ Min/Max/Avg |
| **Footer** | ❌ 无 | ✅ 键盘快捷键 | ✅ 键盘快捷键 |
| **状态码分布** | ✅ 有 | ❌ 无 | ❌ 移除（简化） |

---

## 🎯 预期效果

### 优化前

- ✅ 基本的 TUI 功能
- ✅ 时间窗口统计
- ✅ 状态码和错误分布
- ❌ 缺少总体统计
- ❌ 直方图含义不明确
- ❌ 缺少 Header 和 Footer

### 优化后

- ✅ 完整的 6 面板布局
- ✅ 清晰的 Header（测试信息）
- ✅ 实时统计（Last 10s）
- ✅ 总体统计（Min/Max/Avg）
- ✅ 直方图坐标轴说明
- ✅ Footer（键盘快捷键）
- ✅ 更清晰、更专业的界面

---

## 📚 参考文档

- [pwperf-js TUI Guide](../../pwperf-js/docs/TUI_GUIDE.md)
- [pwperf-js TUI Changelog](../../pwperf-js/docs/CHANGELOG_TUI.md)
- [pwperf TUI Design](./TUI_DESIGN.md)
- [pwperf TUI Implementation Plan](./TUI_IMPLEMENTATION_PLAN.md)

---

**维护者**: Chen Jianjun (c2j)  
**项目**: Gartlin/pwperf  
**版本**: V1.0

